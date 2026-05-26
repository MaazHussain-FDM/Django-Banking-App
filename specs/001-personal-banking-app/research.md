# Research: Personal Banking Workshop App

## Decision 1: Keep architecture as single Django project + one `accounts` app
- **Decision**: Use one Django project and one domain app (`accounts`) for all MVP banking flows.
- **Rationale**: Simplest mental model for beginners; avoids premature separation and keeps tutorials readable.
- **Alternatives considered**:
  - Multiple domain apps (`accounts`, `transactions`, `ledger`) — rejected as unnecessary complexity for MVP.
  - Service-heavy layered architecture — rejected for teaching clarity.

## Decision 2: Use Django forms + Decimal validation for amount inputs
- **Decision**: Validate deposit/withdraw amounts through server-side Django forms using `Decimal` values and `amount > 0` checks.
- **Rationale**: Centralizes validation logic and clear user-facing error messages while preventing malformed money inputs.
- **Alternatives considered**:
  - Manual parsing in views — rejected due to duplication and weaker validation consistency.
  - Client-side validation only — rejected because server-side validation is mandatory.

## Decision 3: Enforce balance safety with transactional service methods
- **Decision**: Route deposit/withdraw operations through a simple service layer that updates account and writes transaction records atomically.
- **Rationale**: Keeps money rules in one place and reduces risk of partial updates.
- **Alternatives considered**:
  - Direct updates inside views — rejected due to rule duplication risk.
  - Complex domain-event patterns — rejected as non-beginner-friendly.

## Decision 4: Transaction ledger records successful operations only
- **Decision**: Persist `Transaction` entries only after successful deposit/withdraw completion.
- **Rationale**: Matches constitution and spec rule that failed operations must not appear as successful transactions.
- **Alternatives considered**:
  - Record all attempts with status flags — rejected for MVP simplicity and requirement mismatch.

## Decision 5: Testing stack with pytest ecosystem
- **Decision**: Use `pytest`, `pytest-django`, and `pytest-cov` for model/form/view tests plus coverage reporting.
- **Rationale**: Readable test style, strong Django integration, and direct CI compatibility.
- **Alternatives considered**:
  - Django `unittest` only — rejected because pytest is explicitly required by constraints.

## Decision 6: Sonar quality analysis via CI with secrets
- **Decision**: Configure SonarCloud (or SonarQube) scan in GitHub Actions after coverage generation.
- **Rationale**: Centralized quality gates and coverage visibility without committing secrets.
- **Alternatives considered**:
  - Local-only static checks — rejected as insufficient for team CI quality governance.

## Decision 7: Windows deployment with Waitress
- **Decision**: Document and run local deployment through Waitress serving Django WSGI app.
- **Rationale**: Explicit constitution requirement and predictable Windows workshop runtime.
- **Alternatives considered**:
  - Django dev server for deployment-like use — rejected (not production-style guidance).
  - Gunicorn/Uvicorn — rejected due to Windows-first Waitress constraint.

## Decision 8: Separate business credentials with owner-only authorization key decisions
- **Decision**: Generate a per-business shared username/password for owner+secretary access, while keeping owner authorization key private and required only for approve/reject actions.
- **Rationale**: Matches workshop requirement that both roles can operate business portal but only owner can authorize execution.
- **Alternatives considered**:
  - Require owner key at business login — rejected because role login and transaction authorization must stay separate.
  - Secretary-only transaction execution — rejected due to owner-control rule.

## Decision 9: Business transaction requests execute only after owner decision
- **Decision**: Create pending request records for business deposit/withdrawal first; execute account balance updates only on approved owner decision.
- **Rationale**: Preserves overdraft/validation guarantees while enforcing owner authorization checkpoint.
- **Alternatives considered**:
  - Immediate execution with post-facto approval flag — rejected because unauthorized execution could occur.
