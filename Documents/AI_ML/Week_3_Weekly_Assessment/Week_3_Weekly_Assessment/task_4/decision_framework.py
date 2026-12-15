from pathlib import Path
import csv

rows = [
["GST calculation on invoices","Structured invoice line items and GST rate","Exact tax amount and breakdown","Low latency; deterministic; auditable","Python decimal arithmetic / rules; SQL for stored invoice data","Human review for exceptions, rate changes, and high-value adjustments; do not use an LLM for arithmetic"],
["Current leave balance of an employee","Employee ID and approved leave transactions","Exact remaining balance","Low latency; access control; explainable","SQL aggregation with validated business rules","HR review for disputed or missing transactions; do not use ML/LLM to guess balances"],
["Ranking resumes for a role","Resume text + job criteria + consented job-related data","Ranked shortlist with evidence","Fairness, explainability, privacy, human accountability","Structured criteria + NLP/ML assist; human-reviewed ranking","Human must review every shortlist and rejection; never auto-reject solely by model score"],
["Questions from a 60-page contract","Contract document and user question","Grounded answer with clause/page citations","High factuality; access control; traceability","Document parsing + chunking + embeddings retrieval + LLM (RAG)","Human/legal review for legal interpretation, obligations, ambiguity; do not rely on uncited answer"],
["Forecast next month's sales","Historical sales, calendar, promotions, pricing, stockouts","Forecast with prediction interval","Accuracy, monitoring, explainability, data freshness","Time-series forecasting baseline then ML if it beats baseline","Sales/finance review before decisions; do not use LLM to predict numeric sales"]
]

def main():
    path = Path(__file__).resolve().parent / "decision_table.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Problem","Input type","Output type","Constraints","Tool choice","Human review / when AI should NOT be used"])
        writer.writerows(rows)
    print(f"Created {path}")
    for row in rows:
        print("\n" + " | ".join(row))

if __name__ == "__main__":
    main()
