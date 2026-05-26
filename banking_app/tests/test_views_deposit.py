from decimal import Decimal

from django.urls import reverse

from accounts.models import BusinessTransactionRequest, Transaction


def test_deposit_success_updates_balance_and_creates_transaction(client, bank_account):
    client.force_login(bank_account.owner)
    response = client.post(
        reverse("accounts:deposit", kwargs={"account_number": bank_account.account_number}),
        {"amount": "25.00"},
        follow=True,
    )
    bank_account.refresh_from_db()
    assert response.status_code == 200
    assert bank_account.balance == Decimal("125.00")
    assert Transaction.objects.filter(
        bank_account=bank_account,
        transaction_type=Transaction.DEPOSIT,
        amount=Decimal("25.00"),
    ).exists()


def test_deposit_invalid_amount_rejected(client, bank_account):
    client.force_login(bank_account.owner)
    starting_balance = bank_account.balance
    starting_count = Transaction.objects.filter(bank_account=bank_account).count()
    response = client.post(
        reverse("accounts:deposit", kwargs={"account_number": bank_account.account_number}),
        {"amount": "-2"},
    )
    bank_account.refresh_from_db()
    assert response.status_code == 200
    assert bank_account.balance == starting_balance
    assert Transaction.objects.filter(bank_account=bank_account).count() == starting_count


def test_deposit_route_reverse(bank_account):
    assert (
        reverse("accounts:deposit", kwargs={"account_number": bank_account.account_number})
        == f"/accounts/{bank_account.account_number}/deposit/"
    )


def test_deposit_requires_login(client, bank_account):
    response = client.get(reverse("accounts:deposit", kwargs={"account_number": bank_account.account_number}))
    assert response.status_code == 302
    assert "/accounts/login/" in response.url


def test_business_deposit_creates_request_not_transaction(client, business_account):
    client.force_login(business_account.owner)
    response = client.post(
        reverse("accounts:deposit", kwargs={"account_number": business_account.account_number}),
        {"amount": "30.00"},
        follow=True,
    )
    business_account.refresh_from_db()
    assert response.status_code == 200
    assert b"awaiting owner authorization" in response.content
    assert business_account.balance == Decimal("1000.00")
    assert BusinessTransactionRequest.objects.filter(
        bank_account=business_account,
        transaction_type=Transaction.DEPOSIT,
        status=BusinessTransactionRequest.PENDING,
    ).exists()
