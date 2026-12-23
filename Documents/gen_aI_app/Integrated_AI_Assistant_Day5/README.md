# Integrated AI Assistant — Day 5

A training project combining document Q&A, sample CRM/order lookups, a chat frontend, and a safe email-draft endpoint.

## Features
- `POST /documents`: upload UTF-8 `.txt`, `.md` or `.csv` documents (2 MB limit).
- `POST /chat`: ask document questions or retrieve sample CRM/order records.
- `POST /draft-email`: summarise a session into a Pydantic-validated subject/body using `formal` or `friendly` tone.
- Draft-only safety: **no email provider or send operation exists in this application**.
- HTML/JavaScript frontend with loading states, friendly errors, source labels and editable draft fields.
- CORS uses an explicit allow-list from `CORS_ORIGINS`.

## Architecture
See [docs/architecture.md](docs/architecture.md). The default local database is SQLite for easy setup. PostgreSQL is supported by setting `DATABASE_URL`. The starter vector store is a persistent local lexical-retrieval implementation; it is deliberately easy to run for training and can be replaced with Chroma/pgvector for production.

## Requirements
- Python 3.10+
- VS Code (recommended)
- Git
- Optional: PostgreSQL and a Gemini API key

## Setup (Windows PowerShell)
```powershell
cd Integrated_AI_Assistant_Day5
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```
Open `.env`. For a local run, keep `GEMINI_API_KEY` empty. To enable Gemini, add your own key. Never commit `.env`.

## Run
```powershell
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000. API docs: http://127.0.0.1:8000/docs.

## Example questions
- What is the return policy? (after uploading `data/sample_policy.txt`)
- What are the support hours?
- Show customer profile for rahul@example.com
- Show order status for rahul@example.com
- What is the office Wi-Fi password? (should be unanswerable)
- Click **Draft email** after a conversation; change the tone to Formal or Friendly.

## Sample records
| Customer | Email | City | Sample order |
|---|---|---|---|
| Rahul | rahul@example.com | Chennai | Wireless Headphones — Shipped — ₹2,499 |
| Priya | priya@example.com | Bangalore | Laptop Stand — Processing — ₹1,299 |

These are seeded demonstration records, not real customer data.

## Tests and report
```powershell
pytest -q
pytest -s tests/test_scenarios.py -q
```
- `tests/test_tools.py` contains mocked CRM/order tool unit tests.
- `tests/test_scenarios.py` runs 10 scenarios and prints pass/fail, response time and tools used.
- Copy the actual measured output to `reports/scenario_results_template.md`.
- If a test fails, fix the relevant code and rerun the failing test. Record at least two observed failures and their fixes in the report; do not invent results.

## PostgreSQL (optional)
Create a database named `ai_assistant`, then set this in `.env`:
```env
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/ai_assistant
```
Restart the API. SQLAlchemy creates the demo tables and seed rows at startup.

## GitHub branch, PR and merge
```powershell
git init
git add .
git commit -m "Build integrated AI assistant"
git branch -M main
git checkout -b feature/day5-integration
git add .
git commit -m "Add email draft, frontend and end-to-end tests"
git push -u origin feature/day5-integration
```
Create a GitHub repository, add it as `origin` if needed:
```powershell
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
```
Open a Pull Request from `feature/day5-integration` to `main`, review the files and test results, then merge it. Replace placeholders with your real repository URL. A repository and PR cannot be created by this ZIP itself.

## Submission checklist
- [ ] Task 1: `/draft-email` works with two different conversation sessions and both tones.
- [ ] Task 2: screenshots of chat, upload and email draft screens.
- [ ] Task 3: scenario results table, test report and mocked CRM/order tests.
- [ ] Task 4: repository link, README, architecture diagram and 5-minute demo.
