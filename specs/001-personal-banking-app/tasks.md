# Tasks: Personal Banking Workshop App

**Input**: Design documents from `/specs/001-personal-banking-app/`  
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/ui-routes.md`, `quickstart.md`

**Tests**: Test tasks are included and required because business rules (BR-001 to BR-005) are in scope.

**Organization**: Tasks are grouped by phase, then learner-friendly categories (setup, models, forms, views, templates, tests, coverage, SonarQube configuration, GitHub Actions, Windows deployment), and user stories (US1, US2, US3).

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Prepare project-wide tooling and configuration used by all stories.

### Setup

- [X] T001 Update Python and app dependencies in `banking_app/requirements.txt` for Django, Waitress, pytest, pytest-django, and pytest-cov.
- [X] T002 Configure pytest defaults and Django settings module in `banking_app/pytest.ini`.
- [X] T003 [P] Add non-secret environment variable template values in `banking_app/.env.example` (TR-003, TR-004).
- [X] T004 [P] Configure environment-based settings and SQLite3 defaults in `banking_app/banking_project/settings.py` (FR-016, TR-003, TR-004).

### Templates

- [X] T005 [P] Add global success/error message rendering in `banking_app/templates/base.html` (FR-010, BR-004).

### SonarQube Configuration

- [X] T006 [P] Create analysis config with source/test/coverage paths in `banking_app/sonar-project.properties`.

### GitHub Actions

- [X] T007 [P] Add CI workflow skeleton for install, test, coverage, and Sonar steps in `banking_app/.github/workflows/ci.yml`.

### Windows Deployment

- [X] T008 [P] Add beginner setup and run prerequisites section in `specs/001-personal-banking-app/quickstart.md`.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Build shared domain foundations that all stories rely on.  
**⚠️ Must complete before user-story implementation.**

### Models

- [X] T009 Implement `BankAccount` and `Transaction` models with required fields in `banking_app/accounts/models.py` (FR-001, FR-008, FR-009).
- [X] T010 Create initial schema migration for account and transaction models in `banking_app/accounts/migrations/0001_initial.py`.
- [X] T011 [P] Register `BankAccount` and `Transaction` in Django admin in `banking_app/accounts/admin.py`.

### Forms

- [X] T012 [P] Create reusable decimal amount validation helper in `banking_app/accounts/forms.py` (BR-001, FR-004, FR-006).

### Views / Services / Routing

- [X] T013 Implement atomic money-operation service functions in `banking_app/accounts/services.py` (BR-001, BR-002, BR-003).
- [X] T014 [P] Define accounts route names and placeholders from UI contract in `banking_app/accounts/urls.py`.
- [X] T015 [P] Include accounts URL module in root router in `banking_app/banking_project/urls.py`.

### Tests

- [X] T016 [P] Add reusable account and transaction fixtures in `banking_app/tests/conftest.py`.
- [X] T017 [P] Add security/settings regression tests for env-driven secrets in `banking_app/tests/test_settings_security.py` (TR-003, TR-004).

### Traceability

- [X] T018 Update FR/BR-to-test traceability scaffold in `specs/001-personal-banking-app/checklists/requirements.md` (TR-001, TR-002).

**Checkpoint**: Foundation complete; user stories can proceed.

---

## Phase 3: User Story 1 - Register and View Account (Priority: P1) 🎯 MVP

**Goal**: Let learner register an account and view account details/balance.  
**Independent Test**: Submit valid registration and open account details page to confirm holder info, account number, and balance render correctly.

### Tests (US1)

- [X] T019 [P] [US1] Add registration success and required-field failure tests in `banking_app/tests/test_views_registration.py` (FR-001, FR-010, AS-1.1, AS-1.3).
- [X] T020 [US1] Add account detail rendering, balance display, and no-auth access test in `banking_app/tests/test_views_registration.py` (FR-002, FR-014, AS-1.2).

### Models (US1)

- [X] T021 [US1] Implement unique account number auto-generation on create in `banking_app/accounts/models.py` (FR-013, AS-1.4).

### Forms (US1)

- [X] T022 [US1] Implement account registration form fields and validation in `banking_app/accounts/forms.py` (FR-001, BR-004).

### Views (US1)

- [X] T023 [US1] Implement account registration view with success/error messages in `banking_app/accounts/views.py` (FR-001, FR-010).
- [X] T024 [US1] Implement account detail view lookup and context in `banking_app/accounts/views.py` (FR-002).

### Templates (US1)

- [X] T025 [P] [US1] Build registration page with field-level errors in `banking_app/accounts/templates/accounts/register_account.html` (AS-1.3).
- [X] T026 [P] [US1] Build account detail page showing holder, account number, and balance in `banking_app/accounts/templates/accounts/account_detail.html` (AS-1.2, AS-1.4).

### Routing / Quickstart (US1)

- [X] T027 [US1] Implement register/detail route bindings in `banking_app/accounts/urls.py` and assert named route reverses in `banking_app/tests/test_views_registration.py` (contracts/ui-routes.md, FR-015).
- [X] T028 [US1] Document US1 manual verification steps in `specs/001-personal-banking-app/quickstart.md` (FR-017, BR-005).

**Checkpoint**: US1 is independently functional and testable.

---

## Phase 4: User Story 2 - Deposit and Withdraw Funds Safely (Priority: P1)

**Goal**: Let learner deposit/withdraw with strict positive amount validation and overdraft prevention.  
**Independent Test**: Execute valid and invalid deposit/withdraw submissions; verify balance changes only on valid requests and feedback is clear.

### Tests (US2)

- [X] T029 [P] [US2] Add amount validation tests for zero/negative/malformed/whitespace input in `banking_app/tests/test_forms.py` (FR-004, FR-006, BR-001).
- [X] T030 [P] [US2] Add transaction model tests for successful-only ledger behavior in `banking_app/tests/test_models.py` (FR-008, FR-009, BR-003).
- [X] T031 [P] [US2] Add deposit view tests for success and rejection paths in `banking_app/tests/test_views_deposit.py` (AS-2.1, AS-2.2, FR-003, FR-004).
- [X] T032 [P] [US2] Add withdrawal view tests for success, invalid input, overdraft rejection, exact-balance-to-zero success, and rapid sequential withdrawal safety in `banking_app/tests/test_views_withdraw.py` (AS-2.3, AS-2.4, AS-2.5, AS-2.6, AS-2.7, BR-002).

### Forms (US2)

- [X] T033 [US2] Implement `TransactionAmountForm` decimal cleaning and positive checks in `banking_app/accounts/forms.py` (BR-001, FR-004, FR-006).

### Services (US2)

- [X] T034 [US2] Implement deposit service method with successful transaction creation in `banking_app/accounts/services.py` (FR-003, FR-008, BR-003).
- [X] T035 [US2] Implement withdrawal service method with overdraft guard and no-failure-ledger behavior in `banking_app/accounts/services.py` (FR-005, FR-007, BR-002, BR-003).

### Views (US2)

- [X] T036 [US2] Implement deposit POST/GET flow and learner-friendly feedback in `banking_app/accounts/views.py` (FR-010, BR-004).
- [X] T037 [US2] Implement withdraw POST/GET flow and overdraft feedback in `banking_app/accounts/views.py` (FR-007, FR-010, BR-002, BR-004).

### Templates (US2)

- [X] T038 [P] [US2] Build deposit form page and status messaging in `banking_app/accounts/templates/accounts/deposit.html`.
- [X] T039 [P] [US2] Build withdraw form page and overdraft guidance in `banking_app/accounts/templates/accounts/withdraw.html`.

### Routing / Quickstart (US2)

- [X] T040 [US2] Implement deposit and withdraw route bindings in `banking_app/accounts/urls.py` and assert named route reverses in `banking_app/tests/test_views_deposit.py` and `banking_app/tests/test_views_withdraw.py` (contracts/ui-routes.md, FR-015).
- [X] T041 [US2] Document US2 positive/negative test scenarios in `specs/001-personal-banking-app/quickstart.md` (FR-017, BR-005).

**Checkpoint**: US2 is independently functional and testable.

---

## Phase 5: User Story 3 - Review Transaction History (Priority: P2)

**Goal**: Let learner view successful transaction history with empty-state handling.  
**Independent Test**: Perform successful and failed money operations, open history page, confirm newest-first successful-only records plus clear empty-state when none exist.

### Tests (US3)

- [X] T042 [P] [US3] Add history view tests for newest-first ordering and empty state in `banking_app/tests/test_views_history.py` (FR-011, AS-3.1, AS-3.3).
- [X] T043 [US3] Add regression test that failed operations never appear in history in `banking_app/tests/test_views_history.py` (AS-3.2, BR-003).

### Views (US3)

- [X] T044 [US3] Implement transaction history view filtering by account and ordering by latest first in `banking_app/accounts/views.py` (FR-011, FR-009).

### Templates (US3)

- [X] T045 [P] [US3] Build transaction history list and empty-state template in `banking_app/accounts/templates/accounts/transaction_history.html` (AS-3.3).
- [X] T046 [US3] Add transaction-history navigation from account detail page in `banking_app/accounts/templates/accounts/account_detail.html` (FR-011).

### Routing / Quickstart (US3)

- [X] T047 [US3] Implement transaction history route binding in `banking_app/accounts/urls.py` and assert route reverse + HTTP 200 in `banking_app/tests/test_views_history.py` (contracts/ui-routes.md, FR-015).
- [X] T048 [US3] Document US3 history verification steps in `specs/001-personal-banking-app/quickstart.md` (FR-017, BR-005).

**Checkpoint**: US3 is independently functional and testable.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Final traceability, quality, CI/CD, and deployment readiness improvements across all stories.

### Coverage

- [X] T049 [P] Configure coverage threshold and XML output expectations in `banking_app/pytest.ini` (FR-017, BR-005).
- [X] T050 [P] Add final coverage command and interpretation notes in `specs/001-personal-banking-app/quickstart.md` (FR-017).

### SonarQube Configuration

- [X] T051 [P] Finalize Sonar property values and coverage report path in `banking_app/sonar-project.properties` (TR-002, TR-004).

### GitHub Actions

- [X] T052 [P] Finalize CI workflow with migrations check, pytest-cov, artifact upload, and Sonar secret guard in `banking_app/.github/workflows/ci.yml` (TR-004).

### Windows Deployment

- [X] T053 [P] Implement Waitress entrypoint helper for Windows workshop runs in `banking_app/banking_project/waitress_run.py`.
- [X] T054 [P] Add Windows deployment verification checklist in `specs/001-personal-banking-app/quickstart.md`.

### Traceability / Security

- [X] T055 Update final FR/BR/TR traceability matrix in `specs/001-personal-banking-app/checklists/requirements.md` with explicit test-file references for FR-001..FR-019 and BR-001..BR-005 (TR-001, TR-002, BR-005).
- [X] T056 Add safe placeholder-only variables in `banking_app/.env.example` and document a `git grep` verification step in `specs/001-personal-banking-app/quickstart.md` to confirm no hard-coded secrets (TR-003, TR-004).

---

## Phase 7: Business Account Extension (Owner + Secretary Workflow)

**Purpose**: Add separate business credentials, owner-only authorization decisions, and business request lifecycle while keeping beginner-friendly flows.

- [X] T057 Add business credential fields and business request model in `banking_app/accounts/models.py` and `banking_app/accounts/migrations/0004_business_credentials_and_requests.py` (FR-022, FR-024, FR-025).
- [X] T058 Implement business account creation + one-time credential display in `banking_app/accounts/views.py` and `banking_app/accounts/templates/accounts/business_credentials.html` (FR-022).
- [X] T059 Implement business portal login with owner/secretary role selection in `banking_app/accounts/forms.py`, `banking_app/accounts/views.py`, and `banking_app/accounts/templates/accounts/business_login.html` (FR-023).
- [X] T060 Implement business transaction request creation and owner decision service logic in `banking_app/accounts/services.py` (FR-024, FR-025).
- [X] T061 Implement owner decision UI and route in `banking_app/accounts/views.py`, `banking_app/accounts/urls.py`, and `banking_app/accounts/templates/accounts/decide_business_request.html` (FR-025).
- [X] T062 Update dashboard/detail templates to show linked business accounts, contributors, and pending decisions in `banking_app/accounts/templates/accounts/dashboard.html` and `banking_app/accounts/templates/accounts/account_detail.html` (FR-026).
- [X] T063 Add/refresh tests for business portal and request lifecycle in `banking_app/tests/test_business_portal.py`, `banking_app/tests/test_views_deposit.py`, and `banking_app/tests/test_views_withdraw.py` (FR-023, FR-024, FR-025).
- [X] T064 Update feature documentation in `specs/001-personal-banking-app/spec.md`, `specs/001-personal-banking-app/plan.md`, `specs/001-personal-banking-app/quickstart.md`, and `specs/001-personal-banking-app/checklists/requirements.md` (TR-001, TR-002).

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies.
- **Phase 2 (Foundational)**: Depends on Phase 1 and blocks all user stories.
- **Phase 3 (US1)**: Depends on Phase 2.
- **Phase 4 (US2)**: Depends on Phase 2 and shared account model/service foundations.
- **Phase 5 (US3)**: Depends on Phase 2; uses transaction behavior delivered by US2 for realistic history data.
- **Phase 6 (Polish)**: Depends on completion of selected user stories.

### User Story Dependency Graph

- **US1 (P1)** → enables core account creation and detail view.
- **US2 (P1)** → depends on foundational account model; functionally independent from US3.
- **US3 (P2)** → depends on transaction data path from US2 for full-value scenario validation.

### Within Each User Story

- Write tests first and confirm initial failure.
- Implement forms/models/services next.
- Implement views/routes/templates after domain logic.
- Re-run tests and quickstart checks before story sign-off.

## Parallel Opportunities

- Setup tasks marked `[P]` (T003-T008) can run concurrently.
- Foundational tasks `[P]` (T011, T012, T014-T017) can run concurrently after T009/T010 sequencing needs.
- In US1, templates/tests marked `[P]` (T019, T020, T025, T026) can run in parallel.
- In US2, test tasks (T029-T032) and template tasks (T038-T039) can run in parallel.
- In US3, tests/templates (T042, T043, T045) can run in parallel.
- Polish tasks T049-T054 and T056 are parallel-safe.

## Parallel Example: User Story 1

```bash
# Parallel test + template work
Task: "T019 Add registration success and required-field failure tests in banking_app/tests/test_views_registration.py"
Task: "T025 Build registration page with field-level errors in banking_app/accounts/templates/accounts/register_account.html"

# Parallel template work
Task: "T025 Build registration page with field-level errors in banking_app/accounts/templates/accounts/register_account.html"
Task: "T026 Build account detail page showing holder, account number, and balance in banking_app/accounts/templates/accounts/account_detail.html"
```

## Parallel Example: User Story 2

```bash
# Parallel test work
Task: "T031 Add deposit view tests in banking_app/tests/test_views_deposit.py"
Task: "T032 Add withdrawal view tests in banking_app/tests/test_views_withdraw.py"

# Parallel template work
Task: "T038 Build deposit form page in banking_app/accounts/templates/accounts/deposit.html"
Task: "T039 Build withdraw form page in banking_app/accounts/templates/accounts/withdraw.html"
```

## Parallel Example: User Story 3

```bash
# Parallel test + template work
Task: "T042 Add history view tests in banking_app/tests/test_views_history.py"
Task: "T045 Build transaction history template in banking_app/accounts/templates/accounts/transaction_history.html"
```

## Implementation Strategy

### MVP First (Recommended Scope)

1. Complete Phase 1 and Phase 2.
2. Deliver **Phase 3 (US1)** only.
3. Validate US1 independently via tests + quickstart flow.

### Incremental Delivery

1. Add **US2** after MVP sign-off; re-run rule-focused tests (BR-001, BR-002, BR-003).
2. Add **US3** for transaction-history visibility.
3. Finish with Phase 6 quality/CI/deployment hardening.

### Suggested MVP Scope

- **MVP = US1 + US2 + US3** (registration, balance view, deposit, withdrawal, transaction history).

---

## Format Validation Checklist

- All task lines use markdown checkbox format: `- [ ]`.
- All task lines include sequential task IDs `T001` through `T056`.
- `[US#]` labels are used only in user-story phases (Phase 3-5).
- `[P]` marker is only used for parallelizable tasks.
- Every task description includes an exact repository file path.
