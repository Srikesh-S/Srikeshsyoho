# Week 2 Assessment - Order Analytics & Customer API

PostgreSQL + SQLAlchemy + Alembic + MongoDB + FastAPI, with a secured API and integration tests.

## What is in this project

| Task | Files |
|------|-------|
| 1 SQL analysis | `sql/analysis.sql` |
| 2 Performance & safety | `sql/task2_performance.sql`, `scripts/task2_injection.py`, `sql/task2_constraints.sql` |
| 3 ORM, migrations, transactions, Mongo | `app/models.py`, `app/database.py`, `app/services.py`, `alembic/`, `app/mongo_events.py`, `scripts/task3_demo.py` |
| 4 Secured API + tests | `app/main.py`, `app/routers/`, `app/security.py`, `app/client.py`, `app/mock_server.py`, `tests/` |

## 0. One-time setup

Requirements: **Python 3.11+**, **Docker Desktop**, **Git**.

```bash
# 1. create & activate a virtual environment
python -m venv .venv
.venv\Scripts\activate            # Windows (PowerShell / cmd)
source .venv/bin/activate         # macOS / Linux

# 2. install dependencies
pip install -r requirements.txt

# 3. create your own .env  (it is git-ignored - never commit it)
copy .env.example .env            # Windows
cp .env.example .env              # macOS / Linux
#   -> open .env and change API_KEY and WEBHOOK_SECRET to your own random values

# 4. start PostgreSQL and MongoDB
docker compose up -d
docker compose ps                 # wait until "db" shows (healthy)
```

Postgres is exposed on **localhost:5433** (not 5432) so it does not clash with a Postgres already installed on your laptop.
Open a SQL prompt any time with: `docker compose exec db psql -U retail -d retail`

---

## Task 1 - SQL analysis
```bash
docker compose exec db psql -U retail -d retail -f /sql/analysis.sql
```
Prints Q0-Q5 with headings. **Screenshot the terminal** for `analysis.sql`.
(Everything is created in a separate schema `analysis`, so the script is safe to re-run.)

## Task 2 - Performance and safety
```bash
# 2a. 200,000 rows, EXPLAIN ANALYZE before and after the index
docker compose exec db psql -U retail -d retail -f /sql/task2_performance.sql
#   note "Execution Time" of the Seq Scan (before) and the Index/Bitmap scan (after)

# 2b. SQL injection demo (needs 2a to have run first)
python -m scripts.task2_injection

# 2c. one error per constraint
docker compose exec db psql -U retail -d retail -f /sql/task2_constraints.sql
```

## Task 3 - ORM, Alembic, transactions, MongoDB
The two migrations are already in `alembic/versions/` (0001 = tables, 0002 = `phone` column).
```bash
alembic upgrade head          # applies 0001 and then 0002
alembic history               # <- screenshot this
alembic current

python -m scripts.task3_demo  # atomicity proof: stock 10 -> 8, forced failure -> still 10
python -m app.mongo_events    # 5 events in MongoDB, $group totals (customer 1 -> 1300)
```

**Optional - redo the migrations yourself with `--autogenerate`** (what the brief literally asks for;
do this if you want to demonstrate generating them):
```bash
docker compose exec db psql -U retail -d retail -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
#  delete the two files in alembic/versions/ (keep the folder)
#  in app/models.py temporarily comment out the `phone` line in Customer
alembic revision --autogenerate -m "initial schema"
alembic upgrade head
#  now un-comment the `phone` line
alembic revision --autogenerate -m "add customer phone"
alembic upgrade head
alembic history
```

## Task 4 - Secured API, client, tests
```bash
# run the API (docs at http://localhost:8000/docs)
uvicorn app.main:app --reload

# try it (PowerShell: use curl.exe) - replace the key with the API_KEY from your .env
curl -i http://localhost:8000/customers                                  # 401 (no key)
curl -i -H "X-API-Key: wrong" http://localhost:8000/customers            # 403 (wrong key)
curl -i -H "X-API-Key: YOUR_KEY" "http://localhost:8000/customers?page=1&per_page=5"   # 200

# webhook: valid signature -> 200, tampered body -> 401
python -m scripts.send_webhook
```
**fetch_all client** (needs two terminals):
```bash
uvicorn app.mock_server:app --port 9000      # terminal A  (mock token endpoint + paginated, rate-limited API)
python -m scripts.run_client                 # terminal B  (watch: 401 -> token refresh, rate-limit sleeps)
```
**Tests** (a separate `retail_test` database is created automatically):
```bash
pytest -v
```

## Design decisions (short)
* **Pool**: `pool_size=5, max_overflow=10, pool_pre_ping=True, pool_recycle=1800` - reuse connections, allow bursts, avoid dead ones.
* **place_order**: one `session.begin()` block = one transaction; `SELECT ... FOR UPDATE` locks the product row so two buyers cannot oversell; a `CHECK (stock >= 0)` is a second safety net at DB level.
* **API key**: 401 when the header is missing, 403 when wrong; compared with `secrets.compare_digest` (constant time). Key comes from `.env`.
* **Webhook** is protected by an HMAC-SHA256 signature (`X-Signature: sha256=<hex>`) over the raw body instead of the API key, because senders sign requests rather than hold our key. It returns 200 at once and processes the event in a background task.
* **Status codes**: 201 create, 204 delete, 404 unknown id, 409 duplicate email (UNIQUE) or deleting a customer that has orders (FK), 422 invalid input.
* **Tests** run against real PostgreSQL (not mocks), with tables truncated before each test.

## Git
```bash
git init
git add .
git commit -m "Task 1: SQL analysis"      # commit after each task with a clear message
git status                                  # make sure .env is NOT listed
```
