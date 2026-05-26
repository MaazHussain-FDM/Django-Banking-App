from decimal import Decimal, InvalidOperation

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import BankAccount, BusinessTransactionRequest, Transaction


def clean_positive_amount(raw_value) -> Decimal:
    if raw_value is None:
        raise forms.ValidationError("Enter an amount greater than 0 to continue.")

    value = str(raw_value).strip()
    if not value:
        raise forms.ValidationError("Enter an amount greater than 0 to continue.")

    try:
        amount = Decimal(value)
    except (InvalidOperation, ValueError):
        raise forms.ValidationError("Enter a valid number with up to 2 decimal places.")

    if amount <= Decimal("0.00"):
        raise forms.ValidationError("Amount must be greater than 0.")

    return amount


def normalize_optional_text(value, *, to_upper: bool = False, to_lower: bool = False) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    if to_upper:
        text = text.upper()
    if to_lower:
        text = text.lower()
    return text


class PersonalAccountCreateForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["holder_name"].widget.attrs.update({"placeholder": "e.g. Alex Tan"})
        self.fields["holder_email"].widget.attrs.update({"placeholder": "e.g. alex@example.com"})

    class Meta:
        model = BankAccount
        fields = ["holder_name", "holder_email"]

    def clean_holder_name(self):
        name = self.cleaned_data["holder_name"].strip()
        if not name:
            raise forms.ValidationError("Enter the account holder name.")
        return name

    def clean_holder_email(self):
        return self.cleaned_data["holder_email"].strip().lower()


class BusinessAccountCreateForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ensure model validation runs with business rules during form validation.
        self.instance.account_type = BankAccount.BUSINESS
        self.fields["holder_name"].widget.attrs.update({"placeholder": "Business owner display name"})
        self.fields["holder_email"].widget.attrs.update({"placeholder": "owner@company.com"})
        self.fields["business_name"].widget.attrs.update({"placeholder": "e.g. Nike"})
        self.fields["uen"].widget.attrs.update({"placeholder": "e.g. UEN123456A"})
        self.fields["secretary_name"].widget.attrs.update({"placeholder": "Optional for self-managed mode"})
        self.fields["secretary_email"].widget.attrs.update({"placeholder": "secretary@company.com"})

    class Meta:
        model = BankAccount
        fields = [
            "holder_name",
            "holder_email",
            "business_name",
            "uen",
            "management_mode",
            "secretary_name",
            "secretary_email",
        ]

    def clean_holder_name(self):
        name = self.cleaned_data["holder_name"].strip()
        if not name:
            raise forms.ValidationError("Enter the account holder name.")
        return name

    def clean_holder_email(self):
        return self.cleaned_data["holder_email"].strip().lower()

    def clean_business_name(self):
        value = normalize_optional_text(self.cleaned_data.get("business_name"))
        if not value:
            raise forms.ValidationError("Business name is required for business accounts.")
        return value

    def clean_uen(self):
        value = normalize_optional_text(self.cleaned_data.get("uen"), to_upper=True)
        if not value:
            raise forms.ValidationError("UEN is required for business accounts.")
        return value

    def clean_secretary_name(self):
        return normalize_optional_text(self.cleaned_data.get("secretary_name")) or ""

    def clean_secretary_email(self):
        return normalize_optional_text(self.cleaned_data.get("secretary_email"), to_lower=True) or ""

    def clean(self):
        cleaned_data = super().clean()
        management_mode = cleaned_data.get("management_mode")
        secretary_name = cleaned_data.get("secretary_name")
        secretary_email = cleaned_data.get("secretary_email")

        if management_mode == BankAccount.SECRETARY:
            if not secretary_name:
                self.add_error("secretary_name", "Secretary name is required for secretary-assisted mode.")
            if not secretary_email:
                self.add_error("secretary_email", "Secretary email is required for secretary-assisted mode.")
        else:
            cleaned_data["secretary_name"] = ""
            cleaned_data["secretary_email"] = ""

        return cleaned_data


class TransactionAmountForm(forms.Form):
    amount = forms.DecimalField(max_digits=12, decimal_places=2)

    def clean_amount(self) -> Decimal:
        return clean_positive_amount(self.cleaned_data.get("amount"))


class BusinessAccountLoginForm(forms.Form):
    ROLE_OWNER = "OWNER"
    ROLE_SECRETARY = "SECRETARY"
    ROLE_CHOICES = [
        (ROLE_OWNER, "Owner"),
        (ROLE_SECRETARY, "Secretary"),
    ]

    business_username = forms.CharField(max_length=64)
    password = forms.CharField(widget=forms.PasswordInput)
    access_role = forms.ChoiceField(choices=ROLE_CHOICES)

    authenticated_account: BankAccount | None = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["business_username"].widget.attrs.update({"placeholder": "e.g. biz-acc123456"})

    def clean_business_username(self):
        return self.cleaned_data["business_username"].strip().lower()

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get("business_username")
        password = cleaned_data.get("password")
        access_role = cleaned_data.get("access_role")

        if not username or not password or not access_role:
            return cleaned_data

        account = (
            BankAccount.objects.filter(
                account_type=BankAccount.BUSINESS,
                business_login_username=username,
            )
            .select_related("owner")
            .first()
        )
        if account is None or not account.check_business_password(password):
            raise forms.ValidationError("Business account login failed. Check username and password.")

        if access_role == self.ROLE_SECRETARY:
            if account.management_mode != BankAccount.SECRETARY:
                self.add_error("access_role", "This business account is not configured for secretary access.")

        self.authenticated_account = account
        return cleaned_data


class BusinessTransactionRequestForm(forms.Form):
    transaction_type = forms.ChoiceField(choices=Transaction.TRANSACTION_TYPE_CHOICES)
    amount = forms.DecimalField(max_digits=12, decimal_places=2)

    def clean_amount(self):
        return clean_positive_amount(self.cleaned_data.get("amount"))


class OwnerAuthorizationDecisionForm(forms.Form):
    DECISION_APPROVE = "APPROVE"
    DECISION_REJECT = "REJECT"
    DECISION_CHOICES = [
        (DECISION_APPROVE, "Approve"),
        (DECISION_REJECT, "Reject"),
    ]

    decision = forms.ChoiceField(choices=DECISION_CHOICES)
    authorization_key = forms.CharField(widget=forms.PasswordInput)
    note = forms.CharField(required=False, max_length=240)


class UserSignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class UserLoginForm(AuthenticationForm):
    username = forms.CharField(label="Username")

