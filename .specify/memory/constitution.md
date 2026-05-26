<!--
Sync Impact Report
- Version change: template → 1.0.0
- Modified principles:
  - Template Principle Slot 1 → I. Beginner-Friendly Readability (NON-NEGOTIABLE)
  - Template Principle Slot 2 → II. MVP Technology Boundaries
  - Template Principle Slot 3 → III. Monetary Input Validation
  - Template Principle Slot 4 → IV. Balance Safety & Overdraft Prevention
  - Template Principle Slot 5 → V. Mandatory Transaction Ledger
  - Added: VI. Automated Banking Rule Tests (NON-NEGOTIABLE)
  - Added: VII. Secrets & Configuration Hygiene
  - Added: VIII. Simple Windows Deployment
  - Added: IX. End-to-End Rule Traceability
  - Added: X. Simplicity-First Django Design
- Added sections:
  - Technical & Domain Constraints
  - Workflow, Quality Gates, and Traceability
- Removed sections:
  - None
- Templates requiring updates:
  - ✅ updated: .specify/templates/plan-template.md
  - ✅ updated: .specify/templates/spec-template.md
  - ✅ updated: .specify/templates/tasks-template.md
  - ⚠ pending/manual check: .specify/templates/commands/*.md (directory not present)
- Deferred TODOs:
  - None
-->
# Django Banking App Constitution

## Core Principles

### I. Beginner-Friendly Readability (NON-NEGOTIABLE)
All MVP code and docs MUST prioritize readability for workshop beginners. Teams MUST use clear
names, small focused functions, and straightforward control flow. Complex abstractions,
meta-programming, and unnecessary indirection SHOULD be avoided unless a documented teaching
need exists. Rationale: this project is a learning-first banking workshop.

### II. MVP Technology Boundaries
The MVP MUST use Python, Django, and SQLite3 only. New frameworks, alternate databases, or
polyglot services MUST NOT be introduced in MVP scope. Waitress is the approved local Windows
serving stack for deployment/runtime. Rationale: constrained tooling reduces setup friction.

### III. Monetary Input Validation
Every deposit and withdrawal amount MUST be validated server-side as numeric and greater than
zero before business logic runs. Zero, negative, empty, and malformed amounts MUST be rejected
with explicit user feedback and no balance change. Rationale: money operations require strict
data correctness.

### IV. Balance Safety & Overdraft Prevention
Withdrawal processing MUST block requests that would make an account balance negative. The
application MUST return a clear rejection outcome and leave account balance unchanged when funds
are insufficient. Rationale: preventing overdraft is a core banking safety rule.

### V. Mandatory Transaction Ledger
Every successful deposit and successful withdrawal MUST create a persistent transaction record
with account reference, type, amount, timestamp, and resulting balance snapshot (or equivalent
auditable fields). Failed operations MUST NOT be recorded as successful transactions. Rationale:
auditability is mandatory for financial behavior.

### VI. Automated Banking Rule Tests (NON-NEGOTIABLE)
Automated tests MUST cover account creation, deposit, withdrawal, and overdraft rejection.
Feature work that changes these flows MUST include updated tests proving rule compliance. Test
suites SHOULD remain simple and understandable for beginner contributors. Rationale: business
rules stay safe through repeatable checks.

### VII. Secrets & Configuration Hygiene
Secrets (API keys, passwords, OTP seeds, SMTP credentials, Django SECRET_KEY, etc.) MUST NOT be
hard-coded and MUST NOT be committed to GitHub. Sensitive values MUST be loaded via local
environment variables or ignored local config files. Rationale: secure defaults are required
even in a workshop setting.

### VIII. Simple Windows Deployment
Local deployment guidance MUST target Windows-first execution and MUST use Waitress for serving
the Django app in local workshop runs. Deployment steps SHOULD be short, reproducible, and
documented for beginners. Rationale: a predictable local environment lowers workshop overhead.

### IX. End-to-End Rule Traceability
Every significant business rule MUST be traceable from specification to implementation and to
automated tests. Specs MUST define rule IDs or equivalent references; tasks and tests MUST map
back to those rules. Rationale: traceability improves review quality and change safety.

### X. Simplicity-First Django Design
For workshop MVP features, teams MUST prefer straightforward Django views, forms, and templates
over advanced architecture patterns. New architectural complexity MUST include explicit written
justification in planning artifacts. Rationale: teaching clarity and delivery speed outrank
architectural novelty.

## Technical & Domain Constraints

- Email validation MUST be enforced for account-holder and secretary email fields.
- UEN MUST be unique for each business account; duplicate UEN creation MUST be rejected.
- If business account creation fails, account type selection MUST default back to Personal.
- Business accounts MUST support a secretary role for approval workflows.
- When a business transaction is awaiting approval, the system MUST notify the secretary by
  email to prompt account-holder approval.
- Business accounts MUST NOT be tied to any personal account record.
- Account creation MUST offer a self-managed or secretary-assisted option where applicable.
- Business account creation pages MUST use "manage secretary" behavior instead of "manage
  authorisers" for MVP scope.
- High-risk transaction approvals MUST use OTP or equivalent second-factor authorization.

## Workflow, Quality Gates, and Traceability

- Plans MUST pass constitution checks for stack restrictions, money-rule validation, overdraft
  safety, ledger recording, and test obligations before implementation begins.
- Specs MUST define acceptance scenarios for money validation and overdraft rejection where
  funds movement is involved.
- Tasks MUST include traceability work that links rules → implementation tasks → tests.
- Pull requests MUST include a brief constitution compliance note for changed business rules.
- Simplicity violations MUST be documented in a complexity tracking table with rejected simpler
  alternatives.

## Governance

This constitution is the highest authority for repository delivery decisions. Amendments MUST be
proposed in writing, include rationale and impacted templates/docs, and be approved by project
maintainers before merge.

Versioning policy for this constitution MUST follow semantic versioning:
- MAJOR: incompatible governance or principle removals/redefinitions.
- MINOR: new principle/section or materially expanded mandatory guidance.
- PATCH: clarifications, wording fixes, and non-semantic edits.

Compliance reviews MUST occur at specification, planning, task generation, and pull request
stages. Non-compliant changes MUST be corrected or formally waived with written justification.

**Version**: 1.0.0 | **Ratified**: 2026-05-25 | **Last Amended**: 2026-05-25
