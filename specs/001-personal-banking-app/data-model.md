# Data Model: Personal + Business Banking Workshop App

## Entity: BankAccount

**Purpose**: Represents a learner-owned personal or business bank account.

### Fields
- `id` (PK, auto)
- `owner` (FK → Django `User`, required)
- `account_number` (string, unique, auto-generated at creation)
- `account_type` (enum: `PERSONAL`, `BUSINESS`)
- `holder_name` (string, required)
- `holder_email` (email, required)
- `business_name` (string, required for business accounts)
- `uen` (string, unique, required for business accounts)
- `management_mode` (enum: `SELF`, `SECRETARY`)
- `secretary_name` (string, required when `management_mode=SECRETARY`)
- `secretary_email` (email, required when `management_mode=SECRETARY`)
- `business_login_username` (string, unique, generated for business accounts)
- `business_password_hash` (string, hashed business password)
- `owner_authorization_key_hash` (string, hashed owner authorization key)
- `balance` (decimal, default `0.00`, must remain `>= 0`)
- `created_at` (datetime)
- `updated_at` (datetime)

### Validation Rules
- `account_number` must be unique.
- `balance` cannot be negative.
- Personal accounts must not carry business-only fields.
- Business accounts must provide `business_name` + `uen`.
- Secretary-managed business accounts must provide secretary identity fields.

### Relationships
- One `BankAccount` has many `Transaction` records.
- One business `BankAccount` has many `BusinessTransactionRequest` records.

## Entity: Transaction

**Purpose**: Represents one successful deposit or withdrawal event.

### Fields
- `id` (PK, auto)
- `bank_account` (FK → `BankAccount`, required, indexed)
- `transaction_type` (enum: `DEPOSIT`, `WITHDRAWAL`)
- `amount` (decimal, required, `> 0`)
- `resulting_balance` (decimal, required, `>= 0`)
- `created_at` (datetime, timestamp of successful operation)

### Validation Rules
- `amount` must be numeric and greater than zero.
- `resulting_balance` must be non-negative.
- Record created only for successful operations.

## Entity: BusinessTransactionRequest

**Purpose**: Represents a pending business deposit/withdrawal request awaiting owner decision.

### Fields
- `id` (PK, auto)
- `bank_account` (FK → business `BankAccount`, required)
- `requested_by_role` (enum: `OWNER`, `SECRETARY`)
- `requested_by_label` (string, request initiator display label)
- `transaction_type` (enum: `DEPOSIT`, `WITHDRAWAL`)
- `amount` (decimal, required, `> 0`)
- `status` (enum: `PENDING`, `APPROVED`, `REJECTED`)
- `created_at` (datetime)
- `decided_at` (datetime, nullable)
- `decided_by` (FK → Django `User`, nullable)
- `decision_note` (string, optional)

### Validation Rules
- Request amount must be greater than zero.
- Withdrawal requests above current balance are rejected.
- Only `PENDING` requests can be decided.
- Owner authorization key is required to approve or reject.

## State Transitions

### Personal deposit / withdraw
1. Validate amount > 0.
2. For withdraw, enforce amount <= balance.
3. Update account balance atomically.
4. Create `Transaction` with resulting balance.

### Business request submission
1. Validate amount > 0.
2. For withdraw request, enforce amount <= current business balance.
3. Create `BusinessTransactionRequest(status=PENDING)`.
4. Do not change account balance yet.

### Business request decision (owner only)
1. Validate owner authorization key.
2. If reject: mark request `REJECTED`; no balance change.
3. If approve: execute deposit/withdraw service, then mark request `APPROVED`.
4. Persist decision metadata (`decided_at`, `decided_by`, optional note).

## Invariants

1. Account balance is always non-negative.
2. Only successful deposits/withdrawals create `Transaction` records.
3. Pending business requests never change balance until approved.
4. Owner authorization key is never stored in plaintext.
