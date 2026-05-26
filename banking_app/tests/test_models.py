from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError

from accounts.models import BankAccount, Transaction
from accounts.services import withdraw_from_account


def test_account_number_is_auto_generated(user):
    account = BankAccount.objects.create(
        owner=user,
        account_type=BankAccount.PERSONAL,
        holder_name="Alex", holder_email="alex@example.com", balance=Decimal("0.00")
    )
    assert account.account_number.startswith("ACC-")
    assert len(account.account_number) == 12


def test_successful_transaction_record_contains_resulting_balance(bank_account):
    tx = Transaction.objects.create(
        bank_account=bank_account,
        transaction_type=Transaction.DEPOSIT,
        amount=Decimal("10.00"),
        resulting_balance=Decimal("110.00"),
    )
    assert tx.resulting_balance == Decimal("110.00")


def test_failed_overdraft_does_not_create_transaction(bank_account):
    starting_count = Transaction.objects.filter(bank_account=bank_account).count()
    result = withdraw_from_account(bank_account.account_number, Decimal("1000.00"))
    assert result.success is False
    assert Transaction.objects.filter(bank_account=bank_account).count() == starting_count


def test_balance_cannot_be_negative(user):
    with pytest.raises(ValidationError):
        BankAccount.objects.create(
            owner=user,
            account_type=BankAccount.PERSONAL,
            holder_name="Bad",
            holder_email="bad@example.com",
            balance=Decimal("-1.00"),
        )
