# Week 4 Weekly Assessment — Mini Support Assistant

## Before you start
1. Install Python 3.12. The Task 4 vector-store dependencies are not yet compatible with the Python 3.15 environment used by some installations.
2. Open this folder in VS Code.
3. Create a virtual environment and install `requirements.txt`.
4. Copy `.env.example` to `.env` and add your Gemini API key.
5. Put the actual company product manual PDF at `data/product_manual.pdf`. The assessment prompt did not include the PDF, so the project cannot contain the real manual. Do not submit a made-up manual as if it were supplied.
6. Run each task separately in the order below.

## Setup (Windows PowerShell)
```powershell
py -3.12 -m venv .venv312
.\.venv312\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```
Edit `.env` and paste your API key. Never commit `.env`.

## Task 1 — Prompt engineering and golden dataset
```powershell
python -m task1.main
```
This loads `prompts/classifier_v1.txt` and `classifier_v2.txt`, classifies the 12 examples in `golden.jsonl` at temperature 0, and prints accuracy. It pauses between model requests to stay under the Gemini free-tier request limit, so the evaluation takes about two minutes. The prompts are starter versions: model accuracy is not guaranteed to equal the assessment's illustrative 8/12 and 11/12. Improve the prompt and/or golden examples based on observed errors. Commit prompt versions separately:
```powershell
git add prompts/classifier_v1.txt
git commit -m "Add classifier prompt v1"
git add prompts/classifier_v2.txt
git commit -m "Improve classifier prompt v2"
```

## Task 2 — Structured output and validation
```powershell
python -m task2.run
```
The script tests five tickets. Invalid JSON/schema values are sent back to the model with validation feedback, up to three attempts per ticket. A failed extraction returns a result object instead of crashing.

## Task 3 — Tool calling
```powershell
python -m task3.run
```
The example question triggers customer and order lookups. Customer records are mocked in Python; order records are stored in SQLite and seeded automatically. Unknown IDs return structured errors. The dispatcher only executes the two allow-listed tools, so unknown tool names are rejected safely.

## Task 4 — RAG Assistant API
First place the real PDF at `data/product_manual.pdf`, then:
```powershell
python -m task4.ingest
python -m uvicorn task4.api:app --reload
```
Open `http://127.0.0.1:8000/docs`. Test:
- `POST /ask` with `{"question":"..."}`.
- `POST /classify` with `{"ticket":"..."}`.
- `POST /chat` with `{"message":"..."}`.

The RAG pipeline extracts PDF page numbers, splits with chunk size 512 and overlap 50, embeds locally, and stores chunks in Chroma. `/ask` retrieves up to three chunks and instructs the model to answer only from them. If the evidence is insufficient it must return `I don't know.` and the source page list. `/chat` gives the model access to the CRM, order lookup, and manual search functions.

## Required assessment evidence
- Save terminal output for Task 1 showing v1/v2 accuracy.
- Save an example Task 2 validation error followed by a successful retry (the exact attempt pattern can vary by model).
- Save Task 3 output showing both tool calls and a safe unknown-ID result.
- Use the actual PDF to create six answerable and four unanswerable questions. Record the results in `task4/test_questions.md`.
- For each wrong answer, record whether it was a retrieval or generation failure, the evidence, and one fix. Starter template: `task4/failure_analysis.md`.
- Test all three endpoints in Swagger (`/docs`).
- Make regular Git commits. Do not commit `.env`, API keys, passwords, the PDF if it is proprietary, or the Chroma database.

## Notes
- The assessment's expected accuracy and example validation attempt are targets/examples, not guaranteed outputs. LLM output can vary.
- If the provided PDF is missing, Task 4 ingestion intentionally stops with a clear error. The other tasks can be completed independently.
