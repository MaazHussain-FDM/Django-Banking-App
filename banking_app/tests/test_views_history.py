from django.urls import reverse

from accounts.models import Transaction


def test_history_lists_transactions_newest_first(client, bank_account):
    client.force_login(bank_account.owner)
    client.post(
        reverse("accounts:deposit", kwargs={"account_number": bank_account.account_number}),
        {"amount": "10.00"},
    )
    client.post(
        reverse("accounts:withdraw", kwargs={"account_number": bank_account.account_number}),
        {"amount": "5.00"},
    )
    response = client.get(
        reverse("accounts:transactions", kwargs={"account_number": bank_account.account_number})
    )
    assert response.status_code == 200
    txs = list(
        Transaction.objects.filter(bank_account=bank_account).values_list(
            "transaction_type", flat=True
        )
    )
    assert txs[0] == Transaction.WITHDRAWAL


def test_history_shows_empty_state(client, bank_account):
    client.force_login(bank_account.owner)
    response = client.get(
        reverse("accounts:transactions", kwargs={"account_number": bank_account.account_number})
    )
    assert response.status_code == 200
    assert b"No successful transactions are available yet." in response.content


def test_failed_operations_do_not_appear_in_history(client, bank_account):
    client.force_login(bank_account.owner)
    client.post(
        reverse("accounts:withdraw", kwargs={"account_number": bank_account.account_number}),
        {"amount": "200.00"},
    )
    assert Transaction.objects.filter(bank_account=bank_account).count() == 0


def test_history_route_reverse(bank_account):
    assert (
        reverse("accounts:transactions", kwargs={"account_number": bank_account.account_number})
        == f"/accounts/{bank_account.account_number}/transactions/"
    )


def test_dashboard_requires_login(client):
    response = client.get(reverse("accounts:dashboard"))
    assert response.status_code == 302
    assert "/accounts/login/" in response.url
