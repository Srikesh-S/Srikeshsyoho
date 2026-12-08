# Customer Management API — Week 2 Day 5

FastAPI CRUD API using PostgreSQL, SQLAlchemy 2, Alembic migrations, API-key authentication, HMAC-SHA256 webhooks and pytest integration tests.

## 1. Requirements
- Python 3.10+
- PostgreSQL
- Git

## 2. Setup (Windows PowerShell)

Run these commands from the directory containing `pyproject.toml`. In the provided
nested workspace, if your terminal is in the parent directory, first run:

```powershell
Set-Location .\week2_day5_customer_api
```

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
```

Edit `.env` and set your PostgreSQL password, API key and webhook secret.

Create the database in PostgreSQL (pgAdmin Query Tool or psql):

```sql
CREATE DATABASE customer_db;
```

## 3. Migration

```powershell
alembic upgrade head
```

This creates the `customers` table. Verify it in pgAdmin under Databases → customer_db → Schemas → public → Tables, then refresh.

## 4. Run the API

```powershell
uvicorn src.main:app --reload
```

Open http://127.0.0.1:8000/docs and http://127.0.0.1:8000/health.

For protected routes, click **Authorize** in Swagger and enter the API key as the value for `X-API-Key` (or enter it in the endpoint header field if prompted).

## 5. Routes

| Method | Route | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/customers` | Create customer (201) |
| GET | `/customers?page=1&per_page=10` | List customers with pagination |
| GET | `/customers/{id}` | Get one customer |
| PUT | `/customers/{id}` | Update customer |
| DELETE | `/customers/{id}` | Delete customer |
| POST | `/webhooks/customer-events` | HMAC-signed webhook |

All customer routes require `X-API-Key`. Duplicate email returns 409; unknown ID returns 404. Webhook uses `X-Signature: sha256=<hex digest>`.

## 6. Test and coverage

Tests use a separate in-memory SQLite database; they do not modify your PostgreSQL data.

```powershell
pytest --cov=src --cov-report=term-missing
```

## 7. Webhook demo

Keep the API running in one terminal. In a second terminal, with the virtual environment active:

```powershell
python scripts/send_webhook.py
```

The script sends one valid and one tampered request. Expected: valid → 200 accepted; tampered → 401 Invalid signature.

## 8. Git branch and GitHub Pull Request

Create the required branch before committing:

```powershell
git init
git switch -c feature/customer-api
git add .
git commit -m "Build customer management API"
```

Create an empty GitHub repository named `week2-day5-customer-api`, then connect and push:

```powershell
git remote add origin https://github.com/YOUR-USERNAME/week2-day5-customer-api.git
git push -u origin feature/customer-api
```

On GitHub, create a Pull Request from `feature/customer-api` into `main`. Review it and merge it. The ZIP cannot create a remote repository, push commits, or merge a PR on your behalf.

## 9. Submission checklist
- [ ] GitHub repository link
- [ ] `alembic/versions/` initial migration file
- [ ] Screenshot of `customers` table in PostgreSQL/pgAdmin
- [ ] Screenshot of `pytest --cov=src --cov-report=term-missing`
- [ ] README
- [ ] Merged Pull Request
- [ ] 5-minute demo
