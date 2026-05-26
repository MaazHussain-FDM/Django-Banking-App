# Feature Specification: Personal Banking Workshop App

**Feature Branch**: `[001-personal-banking-app]`

**Created**: 2026-05-25

**Status**: Draft

**Input**: User description: "Build a simple personal banking web application for workshop learners with account registration, balance view, deposits, withdrawals, transaction history, strict money validation, overdraft prevention, transaction recording, and clear user feedback."

## Clarifications

### Session 2026-05-25

- Q: Can account balance become negative? → A: No, balance must never become negative.
- Q: What amount constraints apply to deposits and withdrawals? → A: Both must be strictly greater than 0.
- Q: How should withdrawals above available balance be handled? → A: Reject the withdrawal and keep balance unchanged.
- Q: Which operations create transaction records? → A: Only successful deposits and successful withdrawals.
- Q: How are account numbers assigned? → A: Auto-generate as `ACC-<8 HEX CHARS>` from UUID4; if collision occurs, regenerate before save.
- Q: Is authentication required for MVP user flows? → A: Yes, authentication is required for dashboard and account operations.
- Q: Which database is assumed for local development? → A: SQLite3.
- Q: What UI/API architecture is in scope? → A: Server-rendered Django templates only; no REST API or JavaScript frontend.
- Q: What minimum test coverage is required? → A: Tests must cover account creation, deposit, withdrawal, overdraft rejection, and transaction creation.
- Q: How must secrets and tokens be managed? → A: Use environment variables or GitHub Secrets; never commit them to files.
- Q: What makes success/error feedback "clear"? → A: Messages must state outcome, reason (for failures), and next action (for example "enter an amount greater than 0").
- Q: Which account types must MVP support? → A: Both personal and business account creation must be supported, with required UEN for business accounts.
- Q: How should business-account access work? → A: Each business account has separate business login credentials shared by owner/secretary, while owner keeps a private authorization key.
- Q: Who authorizes business transactions? → A: Owner only, using the private authorization key to approve or reject requests.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Register and View Account (Priority: P1)

As a workshop learner, I can register a personal bank account and view my account details and current balance so I can start banking exercises with a clear account state.

**Why this priority**: This is the entry point for all other banking actions and provides immediate learner value.

**Independent Test**: Can be fully tested by registering a new account and opening the account details page to confirm identity details and opening balance are shown correctly.

**Acceptance Scenarios**:

1. **(AS-1.1)** Given a learner provides valid registration details, **When** they submit account registration, **Then** a new personal account is created and a success message is shown.
2. **(AS-1.2)** Given a learner has a registered account, **When** they open account details, **Then** they see account identifier, account holder details, and current balance.
3. **(AS-1.3)** Given registration input is missing required fields, **When** the learner submits, **Then** the account is not created and clear error messages identify what must be corrected.
4. **(AS-1.4)** Given a learner submits valid registration details, **When** account creation succeeds, **Then** the system auto-generates a unique account number and displays it to the learner.

---

### User Story 2 - Deposit and Withdraw Funds Safely (Priority: P1)

As a workshop learner, I can deposit and withdraw money with clear validation and feedback so I can practice core banking operations safely.

**Why this priority**: Money movement and validation rules are the core learning objective for this workshop feature.

**Independent Test**: Can be fully tested by submitting valid and invalid deposit/withdrawal amounts and verifying balance changes (or non-changes), rejection behavior, and user messages.

**Acceptance Scenarios**:

1. **(AS-2.1)** Given a learner enters a valid positive deposit amount, **When** they submit a deposit, **Then** the balance increases by that amount and a success message is shown.
2. **(AS-2.2)** Given a learner enters zero, a negative number, or non-numeric value for deposit, **When** they submit, **Then** the request is rejected, balance remains unchanged, and a clear error message is shown.
3. **(AS-2.3)** Given a learner enters a valid positive withdrawal amount not exceeding current balance, **When** they submit a withdrawal, **Then** the balance decreases by that amount and a success message is shown.
4. **(AS-2.4)** Given a learner enters a withdrawal amount greater than current balance, **When** they submit, **Then** the request is rejected for overdraft, balance remains unchanged, and a clear error message is shown.
5. **(AS-2.5)** Given a learner enters zero, a negative number, or non-numeric value for withdrawal, **When** they submit, **Then** the request is rejected, balance remains unchanged, and a clear error message is shown.
6. **(AS-2.6)** Given two withdrawal requests are submitted in quick succession, **When** the first reduces available balance below the second amount, **Then** the second request is rejected and balance remains non-negative.
7. **(AS-2.7)** Given a learner enters a withdrawal equal to the exact current balance, **When** they submit, **Then** the withdrawal succeeds and resulting balance is exactly zero.

---

### User Story 3 - Review Transaction History (Priority: P2)

As a workshop learner, I can view transaction history so I can verify what successful deposits and withdrawals occurred over time.

**Why this priority**: Reinforces banking audit concepts and helps learners validate outcomes of earlier actions.

**Independent Test**: Can be fully tested by performing successful deposits and withdrawals, then opening history and verifying each successful transaction appears with required details in correct order.

**Acceptance Scenarios**:

1. **(AS-3.1)** Given a learner has completed successful deposits and withdrawals, **When** they view transaction history, **Then** each successful operation appears as a transaction record with type, amount, timestamp, and resulting balance.
2. **(AS-3.2)** Given a learner has attempted invalid deposits or withdrawals, **When** they view transaction history, **Then** failed operations do not appear as successful transactions.
3. **(AS-3.3)** Given a learner has no successful transactions yet, **When** they view transaction history, **Then** the page clearly indicates that no transactions are available.

---

### Constitution Alignment *(mandatory)*

| Rule ID | Business Rule | Functional Requirement Mapping | Scenario Coverage | Automated Test Verification |
| --- | --- | --- | --- | --- |
| BR-001 | Positive numeric amount validation for deposits/withdrawals | FR-004, FR-006 | AS-2.2, AS-2.5 | Tests verify invalid amounts are rejected and balance is unchanged |
| BR-002 | Overdraft prevention | FR-007 | AS-2.4 | Tests verify withdrawal above balance is rejected with no balance change |
| BR-003 | Transaction ledger for successful money movement only | FR-008, FR-009 | AS-3.1, AS-3.2 | Tests verify successful operations create records and failed operations do not |
| BR-004 | Beginner-friendly behavior and messaging | FR-010, FR-012 | AS-1.3, AS-2.2, AS-2.4, AS-2.5 | Tests verify clear success/error messaging for all key user actions |
| BR-005 | End-to-end rule traceability to automated tests | TR-001, TR-002 | AS-1.1 to AS-3.3 and AS-1.4 | Test suite includes coverage mapping from BR/FR to scenarios |

### Edge Cases

- User attempts deposit or withdrawal with decimal formats that are malformed (for example, multiple decimal points).
- User submits deposit or withdrawal with surrounding whitespace; system must trim input and still validate correctly.
- User submits two withdrawal requests quickly; second request must be validated against the updated balance to prevent accidental overdraft.
- User attempts a withdrawal equal to the exact current balance; operation should succeed and resulting balance should be zero.
- Transaction history contains many entries; most recent successful transactions should appear first.
- Failed deposit/withdrawal keeps the learner on the same page with entered values preserved where safe, so they can correct and resubmit.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST allow a learner to register personal and business bank accounts with required identity details.
- **FR-002**: System MUST provide an account details view showing account holder details and current balance.
- **FR-003**: System MUST allow learners to submit a deposit amount for their account using numeric input with up to 2 decimal places.
- **FR-004**: System MUST reject deposit requests when the amount is zero, negative, empty, or malformed, show a clear error message, and leave balance unchanged.
- **FR-005**: System MUST process withdrawals when the amount is valid, positive, has up to 2 decimal places, and is less than or equal to current balance.
- **FR-006**: System MUST reject withdrawal requests when the amount is zero, negative, empty, or malformed, show a clear error message, and leave balance unchanged.
- **FR-007**: System MUST reject withdrawal requests that would make balance negative, show a clear overdraft error message, and leave balance unchanged.
- **FR-008**: System MUST create and persist a transaction record for every successful deposit and successful withdrawal.
- **FR-009**: Each successful transaction record MUST include account reference, transaction type, amount, timestamp, and resulting balance after the transaction.
- **FR-010**: System MUST show clear success or error feedback after every registration, deposit, and withdrawal attempt, including outcome, reason for rejection, and corrective next step, using a consistent beginner-friendly visual style.
- **FR-011**: System MUST allow learners to view a transaction history list of successful transactions for their account.
- **FR-012**: System MUST keep workflow simple for workshop learners by limiting scope to core personal banking actions and excluding advanced online banking capabilities.
- **FR-013**: System MUST automatically generate account numbers in format `ACC-<8 HEX CHARS>` using UUID4-derived values and MUST retry generation on uniqueness collision before persisting.
- **FR-014**: MVP flows (dashboard, registration, balance view, deposit, withdrawal, transaction history) MUST require authenticated user access and enforce account ownership checks.
- **FR-015**: System MUST implement server-rendered Django template pages; REST API and JavaScript frontend implementations are out of scope for this feature.
- **FR-016**: Local development environment MUST use SQLite3 as the persistence engine.
- **FR-017**: Automated tests MUST include coverage for account creation, successful deposit, successful withdrawal, overdraft rejection, and transaction creation from successful money movement.
- **FR-018**: Workshop deployment guidance MUST include a Windows local run path using Waitress and environment-variable-based configuration.
- **FR-019**: After a failed deposit or withdrawal, system MUST keep account balance and transaction history unchanged and keep the learner on the same operation page with actionable error messaging.
- **FR-020**: System MUST reject duplicate account creation attempts for the same holder name + holder email + account type.
- **FR-021**: Business account creation MUST require Business Name and unique UEN; personal accounts MUST NOT require those business-only fields.
- **FR-022**: Business account creation MUST generate separate business login credentials (username/password) and a private owner authorization key.
- **FR-023**: Owner and secretary MUST be able to access the same business account via shared business login credentials.
- **FR-024**: Every business deposit/withdrawal MUST be submitted as a pending request and MUST require owner approval or rejection before execution.
- **FR-025**: Owner approvals/rejections MUST require the owner authorization key and MUST NOT be executable by secretary-only access.
- **FR-026**: Personal dashboard/account views MUST show linked business accounts, active status, and contributors (owner + secretary when present).

### Traceability Requirements *(mandatory)*

- **TR-001**: Each functional requirement MUST map to at least one acceptance scenario (AS-1.1 to AS-3.3 and AS-1.4).
- **TR-002**: Each business rule (BR-001 to BR-005) MUST map to functional requirements and planned automated test coverage.
- **TR-003**: Security-sensitive configuration values used by this feature MUST be handled through non-committed local configuration and never hard-coded in source control.
- **TR-004**: Secrets and tokens MUST be sourced from environment variables or GitHub Secrets and MUST NOT be committed to repository-tracked files.

#### FR-to-Scenario Mapping

| Functional Requirement | Acceptance Scenario(s) |
| --- | --- |
| FR-001 | AS-1.1, AS-1.3 |
| FR-002 | AS-1.2 |
| FR-003 | AS-2.1, AS-2.2 |
| FR-004 | AS-2.2 |
| FR-005 | AS-2.3, AS-2.4, AS-2.7 |
| FR-006 | AS-2.5 |
| FR-007 | AS-2.4, AS-2.6 |
| FR-008 | AS-2.1, AS-2.3, AS-3.1, AS-3.2 |
| FR-009 | AS-3.1 |
| FR-010 | AS-1.1, AS-1.3, AS-2.1, AS-2.2, AS-2.3, AS-2.4, AS-2.5 |
| FR-011 | AS-3.1, AS-3.3 |
| FR-012 | AS-1.1 to AS-3.3 (scope limitation applied across all scenarios) |
| FR-013 | AS-1.1, AS-1.4 |
| FR-014 | AS-1.1 to AS-3.3 (authenticated, owner-scoped workflow) |
| FR-015 | AS-1.1 to AS-3.3 (template-based web flow) |
| FR-016 | AS-1.1 to AS-3.3 (local dev execution baseline) |
| FR-017 | AS-1.1, AS-2.1, AS-2.3, AS-2.4, AS-3.1, AS-3.2 |
| FR-018 | AS-1.1 to AS-3.3 (Windows workshop deployment and local run guidance) |
| FR-019 | AS-2.2, AS-2.4, AS-2.5, AS-2.6 |
| FR-020 | AS-1.1, AS-1.3 (duplicate identity rejection) |
| FR-021 | AS-1.1, AS-1.3 (business account validation path) |
| FR-022 | AS-1.1, AS-1.4 (business credentials + authorization key shown at creation) |
| FR-023 | AS-1.1, AS-1.2 (shared business login for owner/secretary roles) |
| FR-024 | AS-2.1, AS-2.3 (business requests pending until owner decision) |
| FR-025 | AS-2.4, AS-2.5 (owner key required for approval/rejection) |
| FR-026 | AS-1.2, AS-3.3 (linked business visibility and contributor listing) |

### Key Entities *(include if feature involves data)*

- **Personal Account**: Represents a learner-owned personal bank account with auto-generated unique account number, holder details, and current balance.
- **Business Account**: Represents a learner-owned business bank account with holder details, Business Name, unique UEN, and management mode (self-managed or secretary-assisted).
- **Business Credentials**: Per-business username/password used by both owner and secretary to enter business portal flows.
- **Owner Authorization Key**: Private key known only to owner, required to approve/reject business transaction requests.
- **Business Transaction Request**: Pending business deposit/withdrawal request initiated by owner or secretary and resolved by owner decision.
- **Transaction Record**: Represents one successful deposit or withdrawal, including account reference, transaction type, amount, timestamp, and resulting balance.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: At least 90% of workshop learners can register an account, complete one deposit, and view updated balance within 10 minutes on first attempt.
- **SC-002**: 100% of tested invalid deposit/withdrawal inputs (zero, negative, empty, malformed) are rejected with no balance change.
- **SC-003**: 100% of tested overdraft withdrawal attempts are rejected with no balance change.
- **SC-004**: 100% of successful deposits and withdrawals appear in transaction history with required record fields.
- **SC-005**: At least 90% of workshop learners report that success/error messages are clear enough to understand next steps without instructor help.
- **SC-006**: 100% of mandatory automated tests for account creation, deposit, withdrawal, overdraft rejection, and successful transaction recording pass in CI/local workshop runs.

## Assumptions

- The feature supports both personal and business account setup with owner-authorized business transaction workflow.
- Each learner uses one account during workshop exercises; multi-account management is out of scope.
- Currency handling is single-currency for workshop use; foreign exchange and cross-currency conversion are out of scope.
- The workshop environment uses sample learning data only and does not process real customer banking data.
- Basic account identity handling already exists or will be provided in workshop setup so users can act on their own account context.
- Authentication is required for all account operations in MVP workshop usage.
- Local development and workshop execution use SQLite3.
- The implementation uses Django template rendering; REST API endpoints and JavaScript SPA frontend are out of scope.
- OTP/email notification delivery remains an implementation option, but owner authorization key gating is mandatory for business transaction decisions.
