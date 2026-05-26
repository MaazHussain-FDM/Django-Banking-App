from decimal import Decimal

import pytest

from accounts.forms import BusinessAccountCreateForm, TransactionAmountForm


@pytest.mark.parametrize(
    "amount",
    ["0", "-1", "abc", "", "   ", "1.2.3"],
)
def test_transaction_amount_form_rejects_invalid_amounts(amount):
    form = TransactionAmountForm(data={"amount": amount})
    assert not form.is_valid()


def test_transaction_amount_form_accepts_whitespace_surrounded_positive_amount():
    form = TransactionAmountForm(data={"amount": " 10.50 "})
    assert form.is_valid()
    assert form.cleaned_data["amount"] == Decimal("10.50")


def test_business_account_form_requires_uen():
    form = BusinessAccountCreateForm(
        data={
            "holder_name": "Owner",
            "holder_email": "owner@business.com",
            "business_name": "Biz Co",
            "uen": "",
            "management_mode": "SELF",
            "secretary_name": "",
            "secretary_email": "",
        }
    )
    assert not form.is_valid()
    assert "uen" in form.errors
