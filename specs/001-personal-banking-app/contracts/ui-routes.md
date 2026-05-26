# UI Route Contract (Template-Based, No REST API)

## Scope

User-facing routes for workshop flows using server-rendered Django templates.

## Routes

| Route | Method(s) | Input Contract | Success Outcome | Failure Outcome |
|---|---|---|---|---|
| `/accounts/signup/` | GET, POST | Username, unique email, strong password | User created and signed in | Form errors shown; no user created |
| `/accounts/login/` | GET, POST | Username + password | User signed in | Authentication error shown |
| `/accounts/register/` | GET, POST | Required personal-account holder fields | Personal account created, account number shown | Form errors shown; no account created |
| `/accounts/business/create/` | GET, POST | Required business fields (`business_name`, `uen`) + secretary fields when secretary-managed | Business account created, one-time credentials screen shown | Form errors shown; no business account created |
| `/accounts/business/<account_number>/credentials/` | GET | Business account path owned by signed-in user | Business username/password + owner authorization key displayed once | Redirect with info message if not newly created |
| `/accounts/business/login/` | GET, POST | Business username/password + role (owner/secretary) | Business portal session established | Validation/auth error shown |
| `/accounts/business/portal/` | GET | Active business portal session | Business account summary + pending requests shown | Redirect to business login |
| `/accounts/business/portal/request-transaction/` | GET, POST | `transaction_type`, `amount > 0` | Pending business request created | Validation/business-rule error shown |
| `/accounts/<account_number>/` | GET | Owned account number path param | Account details, current balance, pending owner decisions shown | Not found page/error message |
| `/accounts/<account_number>/deposit/` | GET, POST | `amount` numeric decimal, `> 0` | Personal: immediate deposit + transaction; Business: pending request | Validation error; no invalid state changes |
| `/accounts/<account_number>/withdraw/` | GET, POST | `amount` numeric decimal, `> 0` | Personal: immediate withdraw if <= balance; Business: pending request | Validation/overdraft error; no invalid state changes |
| `/accounts/<account_number>/requests/<request_id>/decide/` | GET, POST | Owner decision (`APPROVE`/`REJECT`) + owner authorization key | Request resolved; approved requests execute and create transaction | Invalid key or invalid state keeps request pending |
| `/accounts/<account_number>/transactions/` | GET | Valid owned account number path param | Successful transactions listed newest-first | Empty state message when none |

## Behavioral Guarantees

1. Amount must be positive for all deposit/withdraw actions.
2. Overdraft attempts are rejected and keep balance unchanged.
3. Balance never becomes negative.
4. Only successful money movements are recorded as transactions.
5. Business portal actions create pending requests; owner authorization key is required for decision.
6. Responses are HTML pages with beginner-friendly messages.

## Out of Scope

- REST API endpoints
- JavaScript SPA/frontend
- Advanced payment gateways or external banking integrations
