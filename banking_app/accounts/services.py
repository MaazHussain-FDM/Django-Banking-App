from dataclasses import dataclass
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from .models import BankAccount, BusinessTransactionRequest, Transaction


@dataclass
class ServiceResult:
    success: bool
    message: str
    account: BankAccount
    transaction: Transaction | None = None


@dataclass
class BusinessRequestResult:
    success: bool
    message: str
    request: BusinessTransactionRequest | None = None


@transaction.atomic
def deposit_to_account(account_number: str, amount: Decimal) -> ServiceResult:
    account = BankAccount.objects.select_for_update().get(account_number=account_number)
    if amount <= Decimal("0.00"):
        return ServiceResult(
            success=False,
            message="Deposit failed. Enter an amount greater than 0.",
            account=account,
        )

    account.balance = account.balance + amount
    account.save(update_fields=["balance", "updated_at"])
    tx = Transaction.objects.create(
        bank_account=account,
        transaction_type=Transaction.DEPOSIT,
        amount=amount,
        resulting_balance=account.balance,
    )
    return ServiceResult(
        success=True,
        message=f"Deposit successful. New balance: {account.balance}.",
        account=account,
        transaction=tx,
    )


@transaction.atomic
def withdraw_from_account(account_number: str, amount: Decimal) -> ServiceResult:
    account = BankAccount.objects.select_for_update().get(account_number=account_number)
    if amount <= Decimal("0.00"):
        return ServiceResult(
            success=False,
            message="Withdrawal failed. Enter an amount greater than 0.",
            account=account,
        )

    if amount > account.balance:
        return ServiceResult(
            success=False,
            message=(
                "Withdrawal rejected due to insufficient funds. "
                "Enter an amount less than or equal to your current balance."
            ),
            account=account,
        )

    account.balance = account.balance - amount
    account.save(update_fields=["balance", "updated_at"])
    tx = Transaction.objects.create(
        bank_account=account,
        transaction_type=Transaction.WITHDRAWAL,
        amount=amount,
        resulting_balance=account.balance,
    )
    return ServiceResult(
        success=True,
        message=f"Withdrawal successful. New balance: {account.balance}.",
        account=account,
        transaction=tx,
    )


@transaction.atomic
def create_business_transaction_request(
    account_number: str,
    requested_by_role: str,
    requested_by_label: str,
    transaction_type: str,
    amount: Decimal,
) -> BusinessRequestResult:
    account = BankAccount.objects.select_for_update().get(account_number=account_number)
    if account.account_type != BankAccount.BUSINESS:
        return BusinessRequestResult(
            success=False,
            message="Only business accounts can create approval requests.",
            request=None,
        )

    if amount <= Decimal("0.00"):
        return BusinessRequestResult(
            success=False,
            message="Amount must be greater than 0.",
            request=None,
        )

    if transaction_type == Transaction.WITHDRAWAL and amount > account.balance:
        return BusinessRequestResult(
            success=False,
            message="Withdrawal request rejected: amount exceeds available balance.",
            request=None,
        )

    req = BusinessTransactionRequest.objects.create(
        bank_account=account,
        requested_by_role=requested_by_role,
        requested_by_label=requested_by_label,
        transaction_type=transaction_type,
        amount=amount,
    )
    return BusinessRequestResult(
        success=True,
        message="Transaction request submitted and is awaiting owner authorization.",
        request=req,
    )


@transaction.atomic
def decide_business_transaction_request(
    account_number: str,
    request_id: int,
    owner_authorization_key: str,
    decision: str,
    decided_by_user=None,
    note: str = "",
) -> ServiceResult:
    account = BankAccount.objects.select_for_update().get(account_number=account_number)
    request_obj = BusinessTransactionRequest.objects.select_for_update().get(
        id=request_id,
        bank_account=account,
        status=BusinessTransactionRequest.PENDING,
    )

    if not account.check_owner_authorization_key(owner_authorization_key):
        return ServiceResult(
            success=False,
            message="Authorization failed. Owner authorization key is invalid.",
            account=account,
        )

    if decision == "REJECT":
        request_obj.status = BusinessTransactionRequest.REJECTED
        request_obj.decided_at = timezone.now()
        request_obj.decided_by = decided_by_user
        request_obj.decision_note = note
        request_obj.save(update_fields=["status", "decided_at", "decided_by", "decision_note"])
        return ServiceResult(
            success=True,
            message="Transaction request rejected by owner.",
            account=account,
        )

    if request_obj.transaction_type == Transaction.DEPOSIT:
        execution_result = deposit_to_account(account.account_number, request_obj.amount)
    else:
        execution_result = withdraw_from_account(account.account_number, request_obj.amount)

    if not execution_result.success:
        return execution_result

    request_obj.status = BusinessTransactionRequest.APPROVED
    request_obj.decided_at = timezone.now()
    request_obj.decided_by = decided_by_user
    request_obj.decision_note = note
    request_obj.save(update_fields=["status", "decided_at", "decided_by", "decision_note"])
    return ServiceResult(
        success=True,
        message="Transaction request approved and executed.",
        account=execution_result.account,
        transaction=execution_result.transaction,
    )

