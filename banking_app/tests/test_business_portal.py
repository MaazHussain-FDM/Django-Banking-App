from django.urls import reverse

from accounts.models import BankAccount, BusinessTransactionRequest, Transaction


def test_business_portal_login_as_owner_with_business_credentials(client, business_account):
    response = client.post(
        reverse("accounts:business_login"),
        {
            "business_username": business_account.business_login_username,
            "password": "BizPass12345",
            "access_role": "OWNER",
        },
        follow=True,
    )
    assert response.status_code == 200
    assert b"Business account login successful" in response.content


def test_business_portal_secretary_can_initiate_request(client, business_account):
    login_response = client.post(
        reverse("accounts:business_login"),
        {
            "business_username": business_account.business_login_username,
            "password": "BizPass12345",
            "access_role": "SECRETARY",
        },
        follow=True,
    )
    assert login_response.status_code == 200
    assert b"Business account login successful" in login_response.content

    request_response = client.post(
        reverse("accounts:business_request_transaction"),
        {"transaction_type": Transaction.WITHDRAWAL, "amount": "50.00"},
        follow=True,
    )
    assert request_response.status_code == 200
    assert b"awaiting owner authorization" in request_response.content
    assert BusinessTransactionRequest.objects.filter(
        bank_account=business_account,
        requested_by_role=BusinessTransactionRequest.SECRETARY,
        transaction_type=Transaction.WITHDRAWAL,
    ).exists()


def test_business_portal_rejects_secretary_role_for_self_managed_account(client, user):
    account = BankAccount.objects.create(
        owner=user,
        account_type=BankAccount.BUSINESS,
        holder_name="Owner",
        holder_email="owner-self@example.com",
        business_name="Solo Biz",
        uen="UEN-SOLO-001",
        management_mode=BankAccount.SELF,
    )
    account.business_login_username = "biz-self-demo"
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

    response = client.post(
        reverse("accounts:business_login"),
        {
            "business_username": account.business_login_username,
            "password": "BizPass12345",
            "access_role": "SECRETARY",
        },
    )
    assert response.status_code == 200
    assert b"not configured for secretary access" in response.content
