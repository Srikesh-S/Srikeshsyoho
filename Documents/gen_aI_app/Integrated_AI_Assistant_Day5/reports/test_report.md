# Test report

## Environment
- Python: fill in `python --version`
- OS: Windows (expected training environment)
- Database: SQLite by default; record PostgreSQL if configured
- LLM: local fallback if `GEMINI_API_KEY` is blank; Gemini if configured

## Commands
```powershell
pytest -q
pytest -s tests/test_scenarios.py -q
```

## Results
Paste the actual terminal output here. Include test count, pass/fail status, and scenario response times.

## Failure investigation and fixes
Document at least two failures that actually occurred:
1. Failure observed:
   Root cause:
   Fix:
   Retest:
2. Failure observed:
   Root cause:
   Fix:
   Retest:

## Secrets hygiene
- `.env` is ignored by Git.
- `.env.example` contains placeholders only.
- No API key is stored in source code.
- Before pushing, run `git status` and confirm `.env` is not staged.
