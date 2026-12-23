# Five-minute demo plan

1. **0:00–0:40 — Introduction:** Explain the UI, FastAPI backend, retrieval store, CRM/order tools and database.
2. **0:40–1:40 — Document Q&A:** Upload `data/sample_policy.txt`; ask “What is the return policy?” Show the source under the answer.
3. **1:40–2:40 — Tool call:** Ask “Show order status for rahul@example.com”. Point out the Order tool in the response.
4. **2:40–3:30 — Refusal:** Ask “What is the office Wi-Fi password?” Show that the assistant does not invent an answer.
5. **3:30–4:40 — Email draft:** Ask a follow-up question, click Draft email, choose Formal/Friendly, and show subject/body. Emphasise that the endpoint only returns a draft and never sends.
6. **4:40–5:00 — Wrap-up:** Mention tests, secrets in `.env`, and the GitHub PR/merge workflow.
