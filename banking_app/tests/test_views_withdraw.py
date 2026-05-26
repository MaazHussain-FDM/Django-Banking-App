from decimal import Decimal

from django.contrib.auth.models import User
from django.urls import reverse

from accounts.models import BusinessTransactionRequest, Transaction


def test_withdraw_success_updates_balance_and_creates_transaction(client, bank_account):
    client.force_login(bank_account.owner)
    response = client.post(
        reverse("accounts:withdraw", kwargs={"account_number": bank_account.account_number}),
        {"amount": "25.00"},
        follow=True,
    )
    bank_account.refresh_from_db()
    assert response.status_code == 200
    assert bank_account.balance == Decimal("75.00")
    assert Transaction.objects.filter(
        bank_account=bank_account,
        transaction_type=Transaction.WITHDRAWAL,
        amount=Decimal("25.00"),
    ).exists()


def test_withdraw_overdraft_rejected(client, bank_account):
    client.force_login(bank_account.owner)
    starting_balance = bank_account.balance
    response = client.post(
        reverse("accounts:withdraw", kwargs={"account_number": bank_account.account_number}),
        {"amount": "1000.00"},
    )
    bank_account.refresh_from_db()
    assert response.status_code == 200
    assert bank_account.balance == starting_balance
    assert b"insufficient funds" in response.content


def test_business_withdraw_creates_request_not_transaction(client, business_account):
    client.force_login(business_account.owner)
    response = client.post(
        reverse("accounts:withdraw", kwargs={"account_number": business_account.account_number}),
        {"amount": "60.00"},
        follow=True,
    )
    business_account.refresh_from_db()
    assert response.status_code == 200
    assert b"awaiting owner authorization" in response.content
    assert business_account.balance == Decimal("1000.00")
    assert BusinessTransactionRequest.objects.filter(
        bank_account=business_account,
        transaction_type=Transaction.WITHDRAWAL,
        status=BusinessTransactionRequest.PENDING,
    ).exists()


def test_owner_approves_business_request_with_authorization_key(client, business_account):
    client.force_login(business_account.owner)
    client.post(
        reverse("accounts:withdraw", kwargs={"account_number": business_account.account_number}),
        {"amount": "40.00"},
    )
    req = BusinessTransactionRequest.objects.get(bank_account=business_account, status=BusinessTransactionRequest.PENDING)
    approve_response = client.post(
        reverse(
            "accounts:decide_business_request",
            kwargs={"account_number": business_account.account_number, "request_id": req.id},
        ),
        {"decision": "APPROVE", "authorization_key": "12345678", "note": "Approved by owner"},
        follow=True,
    )
    business_account.refresh_from_db()
    req.refresh_from_db()
    assert approve_response.status_code == 200
    assert req.status == BusinessTransactionRequest.APPROVED
    assert business_account.balance == Decimal("960.00")


def test_owner_cannot_approve_with_wrong_authorization_key(client, business_account):
    client.force_login(business_account.owner)
    client.post(
        reverse("accounts:withdraw", kwargs={"account_number": business_account.account_number}),
        {"amount": "40.00"},
    )
    req = BusinessTransactionRequest.objects.get(bank_account=business_account, status=BusinessTransactionRequest.PENDING)
    response = client.post(
        reverse(
            "accounts:decide_business_request",
            kwargs={"account_number": business_account.account_number, "request_id": req.id},
        ),
        {"decision": "APPROVE", "authorization_key": "00000000", "note": ""},
    )
    req.refresh_from_db()
    business_account.refresh_from_db()
    assert response.status_code == 200
    assert req.status == BusinessTransactionRequest.PENDING
    assert business_account.balance == Decimal("1000.00")


def test_non_owner_cannot_decide_business_request(client, business_account):
    client.force_login(business_account.owner)
    client.post(
        reverse("accounts:withdraw", kwargs={"account_number": business_account.account_number}),
        {"amount": "40.00"},
    )
    req = BusinessTransactionRequest.objects.get(bank_account=business_account, status=BusinessTransactionRequest.PENDING)
    outsider = User.objects.create_user(
        username="outsider",
        email="outsider@example.com",
        password="StrongPass123!",
    )
    client.force_login(outsider)
    response = client.post(
        reverse(
            "accounts:decide_business_request",
            kwargs={"account_number": business_account.account_number, "request_id": req.id},
        ),
        {"decision": "REJECT", "authorization_key": "12345678", "note": "Not owner"},
    )
    req.refresh_from_db()
    assert response.status_code == 404
    assert req.status == BusinessTransactionRequest.PENDING

