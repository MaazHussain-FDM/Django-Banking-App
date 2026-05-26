from django.contrib import admin

from .models import BankAccount, BusinessTransactionRequest, Transaction


@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = (
        "account_number",
        "account_type",
        "owner",
        "holder_name",
        "holder_email",
        "uen",
        "business_login_username",
        "balance",
        "created_at",
    )
    search_fields = ("account_number", "holder_name", "holder_email", "uen", "owner__username")
    list_filter = ("account_type", "management_mode")


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("bank_account", "transaction_type", "amount", "resulting_balance", "created_at")
    list_filter = ("transaction_type",)
    search_fields = ("bank_account__account_number",)


@admin.register(BusinessTransactionRequest)
class BusinessTransactionRequestAdmin(admin.ModelAdmin):
    list_display = (
        "bank_account",
        "transaction_type",
        "amount",
        "requested_by_role",
        "requested_by_label",
        "status",
        "created_at",
        "decided_at",
    )
    list_filter = ("status", "transaction_type", "requested_by_role")
    search_fields = ("bank_account__account_number", "requested_by_label")
