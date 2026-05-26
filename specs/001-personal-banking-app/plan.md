# Implementation Plan: Personal Banking Workshop App

**Branch**: `[001-personal-banking-app]` | **Date**: 2026-05-25 | **Spec**: [specs/001-personal-banking-app/spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-personal-banking-app/spec.md`

## Summary

Build a beginner-friendly Django (Python 3.11+) web app using server-rendered templates and SQLite3 for local development. Deliver authenticated user handling, personal and business account registration, separate business credentials, owner-only business authorization key flow, pending business transaction requests, and successful-transaction-only ledger behavior. Enforce constitution rules and provide CI/test/quality/deployment guidance for MVP delivery.

## Technical Context

**Language/Version**: Python 3.11+  
**Primary Dependencies**: Django, Waitress, pytest, pytest-django, pytest-cov  
**Storage**: SQLite3 (local development)  
**Testing**: pytest + pytest-django + pytest-cov  
**Target Platform**: Windows local development/deployment; GitHub-hosted CI runners  
**Project Type**: Django server-rendered web application (no REST API, no JS frontend)  
**Performance Goals**: Workshop-scale responsiveness (< 500ms typical page interactions in local dev)  
**Constraints**: Positive-amount validation only; non-negative balance always; reject overdrafts; only successful transactions recorded; owner authorization required for business requests  
**Scale/Scope**: Single learner user flow with owned accounts (personal/business), secretary-accessed business portal, simple transaction list

## Constitution Check (Pre-Design)

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **Readability Gate**: PASS — plan uses simple Django views/forms/templates and clear module boundaries.
- **Stack Gate**: PASS — Python + Django + SQLite3 + Waitress only.
- **Money Rules Gate**: PASS — amount > 0 validation and overdraft rejection explicitly planned.
- **Ledger Gate**: PASS — successful deposits/withdrawals create persistent transaction records; failed operations do not.
- **Testing Gate**: PASS — mandatory tests are included in strategy.
- **Security Gate**: PASS — secrets via environment variables/GitHub Secrets only.
- **Traceability Gate**: PASS — requirement-to-implementation/test mapping included below.

## Project Structure

### Documentation (this feature)

```text
specs/001-personal-banking-app/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── contracts/
    └── ui-routes.md
```

### Source Code (repository root)

```text
banking_app/
├── manage.py
├── banking_project/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── waitress_run.py
├── accounts/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── services.py
│   ├── urls.py
│   ├── views.py
│   ├── migrations/
│   └── templates/accounts/
│       ├── register_account.html
│       ├── create_business_account.html
│       ├── business_credentials.html
│       ├── business_login.html
│       ├── business_dashboard.html
│       ├── business_request_transaction.html
│       ├── decide_business_request.html
│       ├── account_detail.html
│       ├── deposit.html
│       ├── withdraw.html
│       └── transaction_history.html
├── templates/
│   └── base.html
├── static/
│   └── css/
│       └── app.css
├── tests/
│   ├── test_models.py
│   ├── test_forms.py
│   ├── test_views_registration.py
│   ├── test_views_deposit.py
│   ├── test_views_withdraw.py
│   └── test_views_history.py
├── pytest.ini
├── requirements.txt
├── sonar-project.properties
└── .github/workflows/ci.yml
```

**Structure Decision**: Single Django project plus one `accounts` app keeps architecture simple and beginner-friendly while cleanly separating account/transaction domain logic.

## App Responsibilities

- **banking_project**: global settings, root URL routing, WSGI/app entry points, Waitress bootstrap.
- **accounts**: domain models (`BankAccount`, `Transaction`), forms, views, app URLs, business services, app templates.
- **static/css**: shared modern visual system (layout, navigation, form controls, alerts, table styling).
- **tests**: unit + integration-style Django view/form/model tests mapped to requirements and business rules.

## Views / Forms / URLs / Templates Mapping

| Flow | URL | View | Form | Template | Purpose |
|---|---|---|---|---|---|
| Register account | `/accounts/register/` | `AccountCreateView` | `BankAccountCreateForm` | `accounts/register_account.html` | Create account with generated account number |
| Account detail/balance | `/accounts/<account_number>/` | `AccountDetailView` | N/A | `accounts/account_detail.html` | Display holder details and balance |
| Deposit | `/accounts/<account_number>/deposit/` | `DepositView` | `TransactionAmountForm` | `accounts/deposit.html` | Validate amount > 0, apply deposit, show feedback |
| Withdraw | `/accounts/<account_number>/withdraw/` | `WithdrawView` | `TransactionAmountForm` | `accounts/withdraw.html` | Validate amount > 0 and balance sufficiency |
| Transaction history | `/accounts/<account_number>/transactions/` | `TransactionHistoryView` | N/A | `accounts/transaction_history.html` | List successful transactions newest-first |

## Validation Rules (MVP)

1. Amount must parse as numeric decimal.
2. Amount must be strictly greater than zero.
3. Withdrawal amount must be `<= current balance`.
4. Balance must never be negative after any operation.
5. Transaction records are created **only** for successful deposits/withdrawals.
6. Failed attempts return clear error feedback and do not change balance/history.

## Test Strategy

- **Model tests**: account number uniqueness, default/non-negative balance constraints, transaction resulting-balance integrity.
- **Form tests**: amount parsing, whitespace handling, zero/negative/malformed rejection.
- **View tests**:
  - registration success + validation failures,
  - deposit success/failure paths,
  - withdrawal success/overdraft/invalid paths,
  - transaction history includes successful operations only.
- **Rule-focused regression tests** for:
  - positive amounts only,
  - overdraft rejection,
  - successful-only transaction records,
  - non-negative balance invariant.

## Coverage Strategy

- Use `pytest --cov=accounts --cov=banking_project --cov-report=term-missing --cov-report=xml`.
- Enforce minimum threshold in CI (`--cov-fail-under=85` recommended for MVP while still strict enough for workshop quality).
- Keep at least one explicit test mapped to each critical FR and BR.

## SonarQube / SonarCloud Configuration Approach

- Add `sonar-project.properties` with project key/name, source/test paths, and coverage XML path (`coverage.xml`).
- CI runs tests first to generate `coverage.xml`, then runs Sonar scan with token from GitHub Secrets.
- Quality gate expected checks: code smells/issues, coverage baseline, duplication hotspots.
- Use SonarCloud for hosted simplicity unless self-hosted SonarQube is already available.

## GitHub Actions CI Outline

1. Trigger on push + pull_request.
2. Set up Python 3.11.
3. Install dependencies.
4. Run migrations checks (`python manage.py makemigrations --check`).
5. Run test suite with coverage.
6. Upload coverage artifact.
7. Run Sonar scan step (conditional when token exists).

## Windows Deployment Outline (Waitress)

1. Create/activate virtual environment on Windows.
2. Install dependencies (including Waitress).
3. Set environment variables (`DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, allowed hosts).
4. Run migrations.
5. Start server via `python -m waitress --listen=0.0.0.0:8000 banking_project.wsgi:application`.
6. Verify register/deposit/withdraw/history flows locally.

## Risks & Assumptions

### Risks
- Concurrent withdrawal race conditions could appear if multiple requests target same account quickly.
- Beginners may struggle with environment setup and secrets handling.
- Incomplete requirement-to-test mapping can weaken governance checks.

### Assumptions
- Authentication is required for dashboard and account operations.
- Single-currency behavior and single-account learner flow are acceptable.
- SQLite3 is sufficient for workshop load and local execution.
- Business workflows are in scope: separate business credentials, shared owner/secretary portal access, and owner-authorization-key decisions.

## Traceability (Requirements → Plan Components → Tests)

| Requirement / Rule | Planned Component(s) | Planned Tests |
|---|---|---|
| FR-001, FR-013 | `BankAccount` model, registration form/view | `test_views_registration.py`, `test_models.py` |
| FR-002 | account detail view/template | `test_views_registration.py` (post-create detail check) |
| FR-003, FR-004, BR-001 | deposit form/view/service validation | `test_forms.py`, `test_views_deposit.py` |
| FR-005, FR-006, FR-007, BR-002, BR-004 | withdraw view/service + overdraft guard | `test_forms.py`, `test_views_withdraw.py` |
| FR-008, FR-009, BR-003 | `Transaction` model + service ledger write on success only | `test_models.py`, `test_views_deposit.py`, `test_views_withdraw.py`, `test_views_history.py` |
| FR-010 | Django messages in all action views | all view test files assert expected messages |
| FR-011 | transaction history view/template | `test_views_history.py` |
| FR-014, FR-015, FR-016 | template-only routing + SQLite settings | integration checks in view tests; settings sanity test |
| FR-017, BR-005, TR-001, TR-002 | pytest suite with explicit rule coverage | full pytest matrix + coverage report |
| FR-020, FR-021 | duplicate account identity + business-required field validation | `test_views_registration.py`, `test_forms.py` |
| FR-022, FR-023 | business credential generation + role-based business login | `test_views_registration.py`, `test_business_portal.py` |
| FR-024, FR-025, FR-026 | business pending request lifecycle + owner decision gating + contributor visibility | `test_views_deposit.py`, `test_views_withdraw.py`, `test_business_portal.py`, `test_views_registration.py` |
| TR-003, TR-004, Constitution VII | env-based settings + CI secrets | configuration test + workflow secret usage checks |

## Constitution Check (Post-Design)

- **Readability Gate**: PASS — single app + simple Django constructs.
- **Stack Gate**: PASS — no REST/JS frontend or non-approved stack additions.
- **Money Rules Gate**: PASS — strict amount validation + overdraft rejection explicitly in forms/services/tests.
- **Ledger Gate**: PASS — transaction creation only in successful operation paths.
- **Testing Gate**: PASS — required business-rule tests and coverage strategy defined.
- **Security Gate**: PASS — environment variables/GitHub Secrets strategy included.
- **Traceability Gate**: PASS — explicit traceability matrix included.

## Complexity Tracking

No constitution violations requiring justification at planning stage.
