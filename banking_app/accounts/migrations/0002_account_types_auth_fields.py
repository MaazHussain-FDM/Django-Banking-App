from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def assign_existing_accounts_owner(apps, schema_editor):
    User = apps.get_model("auth", "User")
    BankAccount = apps.get_model("accounts", "BankAccount")
    owner = User.objects.order_by("id").first()
    if owner is None:
        owner = User.objects.create_user(
            username="legacy-owner",
            email="legacy-owner@example.local",
            password="TempPass123!",
        )
    BankAccount.objects.filter(owner__isnull=True).update(owner=owner)


def normalize_duplicate_holder_identity(apps, schema_editor):
    BankAccount = apps.get_model("accounts", "BankAccount")
    seen = set()
    for account in BankAccount.objects.order_by("id"):
        key = (
            (account.holder_name or "").strip().lower(),
            (account.holder_email or "").strip().lower(),
            account.account_type,
        )
        if key in seen:
            account.holder_name = f"{account.holder_name} ({account.id})"
            account.save(update_fields=["holder_name"])
            continue
        seen.add(key)


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name="bankaccount",
            name="account_type",
            field=models.CharField(
                choices=[("PERSONAL", "Personal"), ("BUSINESS", "Business")],
                default="PERSONAL",
                max_length=12,
            ),
        ),
        migrations.AddField(
            model_name="bankaccount",
            name="business_name",
            field=models.CharField(blank=True, max_length=160),
        ),
        migrations.AddField(
            model_name="bankaccount",
            name="management_mode",
            field=models.CharField(
                choices=[("SELF", "Self-managed"), ("SECRETARY", "Secretary-assisted")],
                default="SELF",
                max_length=12,
            ),
        ),
        migrations.AddField(
            model_name="bankaccount",
            name="owner",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="bank_accounts",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.AddField(
            model_name="bankaccount",
            name="secretary_email",
            field=models.EmailField(blank=True, max_length=254),
        ),
        migrations.AddField(
            model_name="bankaccount",
            name="uen",
            field=models.CharField(blank=True, max_length=32, null=True, unique=True),
        ),
        migrations.RunPython(assign_existing_accounts_owner, migrations.RunPython.noop),
        migrations.RunPython(normalize_duplicate_holder_identity, migrations.RunPython.noop),
        migrations.AddConstraint(
            model_name="bankaccount",
            constraint=models.UniqueConstraint(
                fields=("holder_name", "holder_email", "account_type"),
                name="uniq_holder_identity_per_account_type",
            ),
        ),
        migrations.AlterField(
            model_name="bankaccount",
            name="owner",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="bank_accounts",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
    ]
