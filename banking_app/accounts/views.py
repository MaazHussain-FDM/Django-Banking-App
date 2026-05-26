from secrets import choice
from string import ascii_letters, digits

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import (
    BusinessAccountLoginForm,
    BusinessAccountCreateForm,
    BusinessTransactionRequestForm,
    OwnerAuthorizationDecisionForm,
    PersonalAccountCreateForm,
    TransactionAmountForm,
    UserLoginForm,
    UserSignUpForm,
)
from .models import BankAccount, BusinessTransactionRequest, Transaction
from .services import (
    create_business_transaction_request,
    decide_business_transaction_request,
    deposit_to_account,
    withdraw_from_account,
)


def random_secret(length: int, allowed: str) -> str:
    return "".join(choice(allowed) for _ in range(length))


def generate_business_username(account_number: str) -> str:
    return f"biz-{account_number.lower()}"


def get_business_session(request):
    account_id = request.session.get("business_account_id")
    role = request.session.get("business_access_role")
    label = request.session.get("business_access_label")
    if not account_id or not role:
        return None, None, None
    account = BankAccount.objects.filter(id=account_id, account_type=BankAccount.BUSINESS).first()
    if account is None:
        return None, None, None
    return account, role, label


def signup(request):
    if request.user.is_authenticated:
        return redirect("accounts:dashboard")

    if request.method == "POST":
        form = UserSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account user created successfully. You can now create a personal account.")
            return redirect("accounts:register")
        messages.error(request, "Sign-up failed. Correct the highlighted fields and try again.")
    else:
        form = UserSignUpForm()

    return render(request, "accounts/signup.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("accounts:dashboard")

    if request.method == "POST":
        form = UserLoginForm(request=request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, "You are logged in.")
            return redirect("accounts:dashboard")
        messages.error(request, "Login failed. Check your username and password.")
    else:
        form = UserLoginForm(request=request)

    return render(request, "accounts/login.html", {"form": form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("accounts:login")


@login_required
def dashboard(request):
    personal_accounts = BankAccount.objects.filter(
        owner=request.user,
        account_type=BankAccount.PERSONAL,
    ).order_by("-created_at")
    owned_business_accounts = BankAccount.objects.filter(
        owner=request.user,
        account_type=BankAccount.BUSINESS,
    ).order_by("-created_at")
    secretary_business_accounts = BankAccount.objects.filter(
        account_type=BankAccount.BUSINESS,
        secretary_email=request.user.email,
    ).exclude(owner=request.user)
    return render(
        request,
        "accounts/dashboard.html",
        {
            "personal_accounts": personal_accounts,
            "owned_business_accounts": owned_business_accounts,
            "secretary_business_accounts": secretary_business_accounts,
        },
    )


@login_required
def register_account(request):
    if request.method == "POST":
        form = PersonalAccountCreateForm(request.POST)
        if form.is_valid():
            account = form.save(commit=False)
            account.owner = request.user
            account.account_type = BankAccount.PERSONAL
            account.management_mode = BankAccount.SELF
            account.save()
            messages.success(
                request,
                f"Personal account created successfully. Account number: {account.account_number}",
            )
            return redirect("accounts:account_detail", account_number=account.account_number)
        messages.error(request, "Registration failed. Correct the highlighted fields and try again.")
    else:
        form = PersonalAccountCreateForm(
            initial={"holder_email": request.user.email, "holder_name": request.user.get_full_name()}
        )

    return render(request, "accounts/register_account.html", {"form": form})


@login_required
def create_business_account(request):
    has_personal_account = BankAccount.objects.filter(
        owner=request.user,
        account_type=BankAccount.PERSONAL,
    ).exists()
    if not has_personal_account:
        messages.error(
            request,
            "Create your personal account first before creating a business account.",
        )
        return redirect("accounts:register")

    if request.method == "POST":
        form = BusinessAccountCreateForm(
            request.POST,
            instance=BankAccount(account_type=BankAccount.BUSINESS, management_mode=BankAccount.SELF),
        )
        if form.is_valid():
            account = form.save(commit=False)
            account.owner = request.user
            account.account_type = BankAccount.BUSINESS
            account.save()

            username = generate_business_username(account.account_number)
            if BankAccount.objects.filter(business_login_username=username).exclude(id=account.id).exists():
                username = f"{username}-{random_secret(4, digits)}"
            business_password = random_secret(12, ascii_letters + digits)
            authorization_key = random_secret(8, digits)

            account.business_login_username = username
            account.set_business_password(business_password)
            account.set_owner_authorization_key(authorization_key)
            account.save(
                update_fields=[
                    "business_login_username",
                    "business_password_hash",
                    "owner_authorization_key_hash",
                    "updated_at",
                ]
            )

            request.session["new_business_credentials"] = {
                "account_number": account.account_number,
                "business_login_username": username,
                "business_password": business_password,
                "authorization_key": authorization_key,
            }
            return redirect("accounts:business_credentials", account_number=account.account_number)
        messages.error(request, "Business account creation failed. Fix the highlighted fields.")
    else:
        form = BusinessAccountCreateForm(
            initial={"holder_email": request.user.email, "holder_name": request.user.get_full_name()},
            instance=BankAccount(account_type=BankAccount.BUSINESS, management_mode=BankAccount.SELF),
        )

    return render(request, "accounts/create_business_account.html", {"form": form})


@login_required
def business_credentials(request, account_number: str):
    account = get_object_or_404(
        BankAccount,
        account_number=account_number,
        owner=request.user,
        account_type=BankAccount.BUSINESS,
    )
    credentials = request.session.pop("new_business_credentials", None)
    if credentials is None or credentials.get("account_number") != account.account_number:
        messages.info(request, "Business credentials are shown only right after account creation.")
        return redirect("accounts:account_detail", account_number=account.account_number)
    return render(
        request,
        "accounts/business_credentials.html",
        {"account": account, "credentials": credentials},
    )


@login_required
def account_detail(request, account_number: str):
    account = get_object_or_404(BankAccount, account_number=account_number, owner=request.user)
    pending_requests = account.business_transaction_requests.filter(status=BusinessTransactionRequest.PENDING)
    return render(
        request,
        "accounts/account_detail.html",
        {"account": account, "pending_requests": pending_requests},
    )


@login_required
def deposit(request, account_number: str):
    account = get_object_or_404(BankAccount, account_number=account_number, owner=request.user)
    if request.method == "POST":
        form = TransactionAmountForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data["amount"]
            if account.account_type == BankAccount.BUSINESS:
                created = create_business_transaction_request(
                    account.account_number,
                    BusinessTransactionRequest.OWNER,
                    request.user.username,
                    Transaction.DEPOSIT,
                    amount,
                )
                if created.success:
                    messages.info(request, created.message)
                else:
                    messages.error(request, created.message)
                return redirect("accounts:account_detail", account_number=account.account_number)

            result = deposit_to_account(account.account_number, amount)
            if result.success:
                messages.success(request, result.message)
                return redirect("accounts:account_detail", account_number=account.account_number)
            messages.error(request, result.message)
        else:
            messages.error(request, "Deposit failed. Enter a valid amount greater than 0.")
    else:
        form = TransactionAmountForm()

    return render(request, "accounts/deposit.html", {"account": account, "form": form})


@login_required
def withdraw(request, account_number: str):
    account = get_object_or_404(BankAccount, account_number=account_number, owner=request.user)
    if request.method == "POST":
        form = TransactionAmountForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data["amount"]
            if account.account_type == BankAccount.BUSINESS:
                created = create_business_transaction_request(
                    account.account_number,
                    BusinessTransactionRequest.OWNER,
                    request.user.username,
                    Transaction.WITHDRAWAL,
                    amount,
                )
                if created.success:
                    messages.info(request, created.message)
                else:
                    messages.error(request, created.message)
                return redirect("accounts:account_detail", account_number=account.account_number)

            result = withdraw_from_account(account.account_number, amount)
            if result.success:
                messages.success(request, result.message)
                return redirect("accounts:account_detail", account_number=account.account_number)
            messages.error(request, result.message)
        else:
            messages.error(request, "Withdrawal failed. Enter a valid amount greater than 0.")
    else:
        form = TransactionAmountForm()

    return render(request, "accounts/withdraw.html", {"account": account, "form": form})


@login_required
def transaction_history(request, account_number: str):
    account = get_object_or_404(BankAccount, account_number=account_number, owner=request.user)
    transactions = account.transactions.all()
    return render(
        request,
        "accounts/transaction_history.html",
        {"account": account, "transactions": transactions},
    )


@login_required
def decide_business_request(request, account_number: str, request_id: int):
    account = get_object_or_404(
        BankAccount,
        account_number=account_number,
        owner=request.user,
        account_type=BankAccount.BUSINESS,
    )
    txn_request = get_object_or_404(
        BusinessTransactionRequest,
        id=request_id,
        bank_account=account,
        status=BusinessTransactionRequest.PENDING,
    )

    if request.method == "POST":
        form = OwnerAuthorizationDecisionForm(request.POST)
        if form.is_valid():
            result = decide_business_transaction_request(
                account.account_number,
                txn_request.id,
                form.cleaned_data["authorization_key"],
                form.cleaned_data["decision"],
                decided_by_user=request.user,
                note=form.cleaned_data.get("note", ""),
            )
            if result.success:
                messages.success(request, result.message)
                return redirect("accounts:account_detail", account_number=account.account_number)
            messages.error(request, result.message)
        else:
            messages.error(request, "Decision failed. Fix the highlighted fields.")
    else:
        form = OwnerAuthorizationDecisionForm()

    return render(
        request,
        "accounts/decide_business_request.html",
        {"account": account, "txn_request": txn_request, "form": form},
    )


def business_login(request):
    if request.method == "POST":
        form = BusinessAccountLoginForm(request.POST)
        if form.is_valid():
            account = form.authenticated_account
            role = form.cleaned_data["access_role"]
            label = account.owner.username if role == BusinessAccountLoginForm.ROLE_OWNER else account.secretary_name
            request.session["business_account_id"] = account.id
            request.session["business_access_role"] = role
            request.session["business_access_label"] = label or role.title()
            messages.success(request, "Business account login successful.")
            return redirect("accounts:business_dashboard")
        messages.error(request, "Business login failed. Fix the highlighted fields.")
    else:
        form = BusinessAccountLoginForm()
    return render(request, "accounts/business_login.html", {"form": form})


def business_logout(request):
    request.session.pop("business_account_id", None)
    request.session.pop("business_access_role", None)
    request.session.pop("business_access_label", None)
    messages.info(request, "Business account session closed.")
    return redirect("accounts:business_login")


def business_dashboard(request):
    account, role, label = get_business_session(request)
    if account is None:
        messages.error(request, "Please sign in to a business account first.")
        return redirect("accounts:business_login")

    pending_requests = account.business_transaction_requests.filter(status=BusinessTransactionRequest.PENDING)
    recent_transactions = account.transactions.all()[:10]
    return render(
        request,
        "accounts/business_dashboard.html",
        {
            "account": account,
            "access_role": role,
            "access_label": label,
            "pending_requests": pending_requests,
            "recent_transactions": recent_transactions,
        },
    )


def business_request_transaction(request):
    account, role, label = get_business_session(request)
    if account is None:
        messages.error(request, "Please sign in to a business account first.")
        return redirect("accounts:business_login")

    if request.method == "POST":
        form = BusinessTransactionRequestForm(request.POST)
        if form.is_valid():
            created = create_business_transaction_request(
                account.account_number,
                BusinessTransactionRequest.OWNER if role == BusinessAccountLoginForm.ROLE_OWNER else BusinessTransactionRequest.SECRETARY,
                label or role.title(),
                form.cleaned_data["transaction_type"],
                form.cleaned_data["amount"],
            )
            if created.success:
                messages.info(request, created.message)
                return redirect("accounts:business_dashboard")
            messages.error(request, created.message)
        else:
            messages.error(request, "Request failed. Fix the highlighted fields.")
    else:
        form = BusinessTransactionRequestForm()

    return render(
        request,
        "accounts/business_request_transaction.html",
        {"account": account, "access_role": role, "form": form},
    )

