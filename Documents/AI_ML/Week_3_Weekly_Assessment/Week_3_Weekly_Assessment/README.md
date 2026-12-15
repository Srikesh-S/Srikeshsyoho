# Week 3 - Weekly Assessment
**ML/AI Fundamentals + Decision Framework | Yoho scenario**

This project contains runnable code, sample data, reports, and the proposal for all four tasks.

## Setup (Python 3.10+)
```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
```

Run each task from the project root (the folder containing `README.md` and `requirements.txt`):
```bash
python task_1/audit_and_model.py
python task_2/semantic_search.py
python task_3/token_cost_experiment.py
python task_4/decision_framework.py
```

### Important notes
- Task 1 creates `tickets_raw.csv`, `tickets_clean.csv`, and `task1_report.txt` in `task_1/`.
- Task 2 uses `sentence-transformers` (`all-MiniLM-L6-v2`). The first run downloads the model and needs internet access.
- Task 3 token counts use `tiktoken`. Pricing is configurable in `task_3/token_cost_experiment.py` because the trainer's exact prices were not supplied. Replace the two rates before submitting. The live temperature and hallucination experiments use Gemini (`gemini-3.5-flash-lite`). Create a key in [Google AI Studio](https://aistudio.google.com/apikey), then put it in the project-root `.env` file:
  ```powershell
  GEMINI_API_KEY=your-new-key-here
  ```
  Task 3 loads this file automatically. Run it from the project root:
  ```powershell
  python task_3/token_cost_experiment.py
  ```
  `.env` is ignored by Git; never commit or share the key. If a key has been exposed, revoke it and use a newly generated one.
- Task 4 includes a decision table, proposal, and 3-minute presentation notes.
- Never commit `.env`, API keys, or passwords.

## Suggested Git commits
```bash
git add .
git commit -m "Add support ticket audit and model evaluation"
git commit -m "Add embedding semantic search experiment"
git commit -m "Add token cost and LLM behavior experiment"
git commit -m "Add decision framework and contract QA proposal"
```
