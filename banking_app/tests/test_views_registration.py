from django.urls import reverse

from accounts.models import BankAccount


def test_signup_creates_user_and_redirects(client):
    response = client.post(
        reverse("accounts:signup"),
        {
            "username": "sam",
            "email": "sam@example.com",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        },
        follow=True,
    )
    assert response.status_code == 200
    assert b"Account user created successfully" in response.content


def test_register_personal_account_requires_login(client):
    response = client.get(reverse("accounts:register"))
    assert response.status_code == 302
    assert "/accounts/login/" in response.url


def test_register_personal_account_success(client, user):
    client.force_login(user)
    response = client.post(
        reverse("accounts:register"),
        {
            "holder_name": "Sam",
            "holder_email": "sam-owner@example.com",
        },
        follow=True,
    )
    assert response.status_code == 200
    assert BankAccount.objects.filter(holder_email="sam-owner@example.com", owner=user).exists()
    assert b"Personal account created successfully" in response.content


def test_register_personal_account_rejects_duplicate_holder_identity(client, user):
    client.force_login(user)
    payload = {
        "holder_name": "Sam",
        "holder_email": "sam-owner@example.com",
    }
    first = client.post(reverse("accounts:register"), payload, follow=True)
    second = client.post(reverse("accounts:register"), payload, follow=True)
    assert first.status_code == 200
    assert second.status_code == 200
    assert BankAccount.objects.filter(
        holder_name="Sam",
        holder_email="sam-owner@example.com",
        account_type=BankAccount.PERSONAL,
    ).count() == 1
    assert b"Registration failed" in second.content


def test_create_business_account_generates_credentials(client, user):
    client.force_login(user)
    BankAccount.objects.create(
        owner=user,
        account_type=BankAccount.PERSONAL,
        holder_name="Owner Name",
        holder_email="owner@example.com",
    )
    response = client.post(
        reverse("accounts:create_business"),
        {
            "holder_name": "Owner Name",
            "holder_email": "owner@example.com",
            "business_name": "Acme Pte Ltd",
            "uen": "UEN-ABC-001",
            "management_mode": "SECRETARY",
            "secretary_name": "User B",
            "secretary_email": "userb@example.com",
        },
        follow=True,
    )
    assert response.status_code == 200
    assert b"Business Credentials Generated" in response.content
    assert b"Owner Authorization Key" in response.content
    assert b"Business name is only allowed for business accounts" not in response.content


def test_account_detail_denies_other_user(client, bank_account, db):
    from django.contrib.auth.models import User

    other_user = User.objects.create_user(
        username="otheruser", email="other@example.com", password="StrongPass123!"
    )
    client.force_login(other_user)
    response = client.get(
        reverse("accounts:account_detail", kwargs={"account_number": bank_account.account_number})
    )
    assert response.status_code == 404

