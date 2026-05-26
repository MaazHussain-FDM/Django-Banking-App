from decimal import Decimal

import pytest
from django.contrib.auth.models import User

from accounts.models import BankAccount, Transaction


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="janedoe",
        email="jane@example.com",
        password="StrongPass123!",
    )


@pytest.fixture
def bank_account(db, user):
    return BankAccount.objects.create(
        owner=user,
        account_type=BankAccount.PERSONAL,
        holder_name="Jane Doe",
        holder_email="jane@example.com",
        balance=Decimal("100.00"),
    )


@pytest.fixture
def deposit_transaction(bank_account):
    return Transaction.objects.create(
        bank_account=bank_account,
        transaction_type=Transaction.DEPOSIT,
        amount=Decimal("20.00"),
        resulting_balance=Decimal("120.00"),
    )


@pytest.fixture
def business_account(db, user):
    account = BankAccount.objects.create(
        owner=user,
        account_type=BankAccount.BUSINESS,
        holder_name="Biz Owner",
        holder_email="biz@example.com",
        business_name="Acme Pte Ltd",
        uen="UEN123456A",
        management_mode=BankAccount.SECRETARY,
        secretary_name="User B",
        secretary_email="sec@example.com",
        balance=Decimal("1000.00"),
    )
    account.business_login_username = "biz-acc-demo"
    account.set_business_password("BizPass12345")
    account.set_owner_authorization_key("12345678")
    account.save(
        update_fields=[
            "business_login_username",
            "business_password_hash",
            "owner_authorization_key_hash",
            "updated_at",
        ]
    )
    return account
