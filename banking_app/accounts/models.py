import uuid
from decimal import Decimal

from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class BankAccount(models.Model):
    PERSONAL = "PERSONAL"
    BUSINESS = "BUSINESS"
    ACCOUNT_TYPE_CHOICES = [
        (PERSONAL, "Personal"),
        (BUSINESS, "Business"),
    ]

    SELF = "SELF"
    SECRETARY = "SECRETARY"
    MANAGEMENT_MODE_CHOICES = [
        (SELF, "Self-managed"),
        (SECRETARY, "Secretary-assisted"),
    ]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bank_accounts",
    )
    account_number = models.CharField(max_length=12, unique=True)
    account_type = models.CharField(max_length=12, choices=ACCOUNT_TYPE_CHOICES, default=PERSONAL)
    holder_name = models.CharField(max_length=120)
    holder_email = models.EmailField()
    business_name = models.CharField(max_length=160, blank=True)
    uen = models.CharField(max_length=32, unique=True, null=True, blank=True)
    management_mode = models.CharField(
        max_length=12,
        choices=MANAGEMENT_MODE_CHOICES,
        default=SELF,
    )
    secretary_email = models.EmailField(blank=True)
    secretary_name = models.CharField(max_length=120, blank=True)
    business_login_username = models.CharField(max_length=64, unique=True, null=True, blank=True)
    business_password_hash = models.CharField(max_length=128, blank=True)
    owner_authorization_key_hash = models.CharField(max_length=128, blank=True)
    balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.account_number} - {self.holder_name}"

    @staticmethod
    def generate_account_number() -> str:
        return f"ACC-{uuid.uuid4().hex[:8].upper()}"

    def clean(self):
        holder_name = (self.holder_name or "").strip()
        holder_email = (self.holder_email or "").strip().lower()
        if not holder_name:
            raise ValidationError({"holder_name": "Account holder name is required."})
        if not holder_email:
            raise ValidationError({"holder_email": "Account holder email is required."})
        self.holder_name = holder_name
        self.holder_email = holder_email

        if self.balance < Decimal("0.00"):
            raise ValidationError({"balance": "Balance cannot be negative."})

        if self.account_type == self.BUSINESS:
            business_name = (self.business_name or "").strip()
            uen = (self.uen or "").strip()
            secretary_email = (self.secretary_email or "").strip()
            secretary_name = (self.secretary_name or "").strip()

            if not business_name:
                raise ValidationError({"business_name": "Business name is required for business accounts."})
            if not uen:
                raise ValidationError({"uen": "UEN is required for business accounts."})
            if self.management_mode == self.SECRETARY and not secretary_email:
                raise ValidationError(
                    {"secretary_email": "Secretary email is required when using secretary-assisted mode."}
                )
            if self.management_mode == self.SECRETARY and not secretary_name:
                raise ValidationError(
                    {"secretary_name": "Secretary name is required when using secretary-assisted mode."}
                )
            self.business_name = business_name
            self.uen = uen.upper()
            self.secretary_email = secretary_email.lower()
            self.secretary_name = secretary_name
        else:
            if self.business_name:
                raise ValidationError(
                    {"business_name": "To use Business Name, create the account from 'Create Business Account'."}
                )
            if self.uen:
                raise ValidationError({"uen": "UEN can only be set on a business account."})
            if self.secretary_email:
                raise ValidationError(
                    {"secretary_email": "Secretary details are available only for business accounts."}
                )
            if self.secretary_name:
                raise ValidationError(
                    {"secretary_name": "Secretary details are available only for business accounts."}
                )

    def save(self, *args, **kwargs):
        if not self.account_number:
            candidate = self.generate_account_number()
            while BankAccount.objects.filter(account_number=candidate).exists():
                candidate = self.generate_account_number()
            self.account_number = candidate

        self.full_clean()
        super().save(*args, **kwargs)

    def set_business_password(self, raw_password: str):
        self.business_password_hash = make_password(raw_password)

    def check_business_password(self, raw_password: str) -> bool:
        if not self.business_password_hash:
            return False
        return check_password(raw_password, self.business_password_hash)

    def set_owner_authorization_key(self, raw_key: str):
        self.owner_authorization_key_hash = make_password(raw_key)

    def check_owner_authorization_key(self, raw_key: str) -> bool:
        if not self.owner_authorization_key_hash:
            return False
        return check_password(raw_key, self.owner_authorization_key_hash)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["holder_name", "holder_email", "account_type"],
                name="uniq_holder_identity_per_account_type",
            )
        ]


class Transaction(models.Model):
    DEPOSIT = "DEPOSIT"
    WITHDRAWAL = "WITHDRAWAL"
    TRANSACTION_TYPE_CHOICES = [
        (DEPOSIT, "Deposit"),
        (WITHDRAWAL, "Withdrawal"),
    ]

    bank_account = models.ForeignKey(
        BankAccount,
        on_delete=models.CASCADE,
        related_name="transactions",
        db_index=True,
    )
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPE_CHOICES)
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    resulting_balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self) -> str:
        return (
            f"{self.bank_account.account_number} | {self.transaction_type} | {self.amount} | "
            f"{self.resulting_balance}"
        )


class PendingApproval(models.Model):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    EXPIRED = "EXPIRED"
    STATUS_CHOICES = [
        (PENDING, "Pending"),
        (APPROVED, "Approved"),
        (EXPIRED, "Expired"),
    ]

    bank_account = models.ForeignKey(
        BankAccount,
        on_delete=models.CASCADE,
        related_name="pending_approvals",
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="requested_approvals",
    )
    operation_type = models.CharField(max_length=20, choices=Transaction.TRANSACTION_TYPE_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    otp_code_hash = models.CharField(max_length=128)
    otp_expires_at = models.DateTimeField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self) -> str:
        return (
            f"{self.bank_account.account_number} | {self.operation_type} | {self.amount} | "
            f"{self.status}"
        )


class BusinessTransactionRequest(models.Model):
    OWNER = "OWNER"
    SECRETARY = "SECRETARY"
    REQUESTED_BY_CHOICES = [
        (OWNER, "Owner"),
        (SECRETARY, "Secretary"),
    ]

    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    STATUS_CHOICES = [
        (PENDING, "Pending"),
        (APPROVED, "Approved"),
        (REJECTED, "Rejected"),
    ]

    bank_account = models.ForeignKey(
        BankAccount,
        on_delete=models.CASCADE,
        related_name="business_transaction_requests",
    )
    requested_by_role = models.CharField(max_length=12, choices=REQUESTED_BY_CHOICES)
    requested_by_label = models.CharField(max_length=120)
    transaction_type = models.CharField(max_length=20, choices=Transaction.TRANSACTION_TYPE_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    decided_at = models.DateTimeField(null=True, blank=True)
    decided_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="decided_business_requests",
    )
    decision_note = models.CharField(max_length=240, blank=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self) -> str:
        return (
            f"{self.bank_account.account_number} | {self.transaction_type} | "
            f"{self.amount} | {self.status}"
        )
