# Quickstart: Personal Banking Workshop App (MVP)

## 1) Beginner setup prerequisites

- Python 3.11+
- Git
- Windows terminal / PowerShell

## 2) Local setup

1. Create virtual environment:
   - `python -m venv .venv`
2. Activate it:
   - `.venv\Scripts\activate`
3. Install dependencies:
   - `pip install -r requirements.txt`
4. Add local configuration:
     - copy `.env.example` values into your local environment
     - set `DJANGO_SECRET_KEY` to your own local secret

## 3) Database setup (SQLite3 local default)

1. `python manage.py migrate`
2. (Optional) `python manage.py createsuperuser`
3. (Optional fresh reset for workshop demo):
   - `del db.sqlite3`
   - `python manage.py migrate`

## 4) Run application

- Development run:
  - `python manage.py runserver`
- Windows workshop deployment-style run:
  - `python -m banking_project.waitress_run`
- UI note:
  - The app now uses a shared modern stylesheet at `banking_app/static/css/app.css` for consistent navigation, forms, alerts, and table design.

## 5) User + account setup verification

1. Open `/accounts/signup/` and create a user login (username, unique email, password).
2. Login at `/accounts/login/`.
3. Open `/accounts/register/` to create your personal account.
4. Open `/accounts/business/create/` to create business accounts from your personal profile.

## 6) User Story 1 verification (register + detail)

1. Open `/accounts/register/`.
2. Create a **personal** account using holder name and email.
3. Confirm success message and account details are shown.
4. Open `/accounts/business/create/`.
5. Create a **business** account and verify business fields (Business Name, UEN) are required.
6. Confirm credentials screen shows:
   - business login username/password (shareable with secretary)
   - owner authorization key (private; owner only)
7. Confirm dashboard shows business account as active with owner/secretary contributors.

## 7) User Story 2 verification (deposit + withdraw safety)

1. Open personal-account deposit page and submit a valid positive amount.
2. Confirm balance increases and success feedback is shown.
3. Submit invalid deposit values (`0`, negative, malformed); confirm rejection and unchanged balance.
4. Open personal-account withdraw page and submit valid amount <= balance; confirm success.
5. Submit withdrawal > balance; confirm overdraft rejection message and unchanged balance.
6. For business account:
   - log into `/accounts/business/login/` with business credentials as owner or secretary
   - initiate deposit/withdraw request in business portal
   - confirm request is pending and no balance change yet
   - owner approves/rejects in personal account detail with authorization key
   - confirm only approved requests change balance and create transactions

## 8) User Story 3 verification (history)

1. Open transaction history page.
2. Confirm successful deposit/withdrawal records appear newest-first.
3. Confirm failed attempts do not appear.
4. Confirm empty-state message appears if there are no successful transactions.

## 9) Automated tests + coverage XML

- Run:
  - `pytest`
- Coverage XML output:
  - `coverage.xml` (generated in `banking_app/coverage.xml`)
- Current threshold:
  - `--cov-fail-under=85`

## 10) Sonar analysis (CI-driven)

- Configure `SONAR_TOKEN` in GitHub Secrets.
- CI runs migrations check, tests with coverage, uploads `coverage.xml`, and runs Sonar scanner when token is available.

## 11) Secrets hygiene check

- Verify no secrets are hard-coded:
  - `git grep -n "DJANGO_SECRET_KEY\\|SONAR_TOKEN" -- ":!*.md"`
- Keep real values in local environment variables and GitHub Secrets only.

## 12) Windows deployment verification checklist

- [ ] Virtual environment created and activated
- [ ] Dependencies installed from `requirements.txt`
- [ ] Environment variables set locally (no real secrets committed)
- [ ] `python manage.py migrate` completed
- [ ] `python -m banking_project.waitress_run` starts successfully
- [ ] Register/deposit/withdraw/history flows validated in browser
- [ ] Login, personal account, and business account flows validated in browser
- [ ] Business credential sharing and owner-only authorization-key decision flow validated

## 13) Stakeholder demo script (recommended)

1. Sign up User A and create a personal account.
2. From Dashboard, click **Create business account** (not personal account form).
3. Create business account (`Business name: Nike`, `UEN`, management mode and optional secretary).
4. On credentials screen, explain:
   - Business username/password can be shared with secretary.
   - Owner authorization key is private and used only for approval/rejection.
5. Login to Business Portal as secretary (or owner), submit a deposit/withdraw request.
6. Return to owner account detail, approve the request using owner authorization key.
7. Show resulting balance update and transaction history entry for approved request only.

## 14) Troubleshooting

- If business details are entered on the personal-account page, switch to **Create business account** from Dashboard.
- If business credentials screen is missed, create a new business account for demo (credentials are one-time display).
