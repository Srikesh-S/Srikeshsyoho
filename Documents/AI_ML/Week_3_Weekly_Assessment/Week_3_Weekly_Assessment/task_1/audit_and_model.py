from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix, classification_report
from sklearn.cluster import KMeans

HERE = Path(__file__).resolve().parent
RAW = HERE / "tickets_raw.csv"
CLEAN = HERE / "tickets_clean.csv"

def main():
    df = pd.read_csv(RAW)
    before_rows = len(df)
    missing_pct = (df.isna().mean() * 100).round(2)
    duplicate_rows = int(df.duplicated().sum())

    # Normalize casing and whitespace before checking duplicate records.
    df["text"] = df["text"].fillna("").astype(str).str.strip()
    df["category"] = df["category"].fillna("").astype(str).str.strip().str.title()
    df.loc[df["category"].str.lower().eq(""), "category"] = ""
    valid = df["text"].ne("") & df["category"].isin(["Billing", "Technical", "Account"])
    cleaned = df.loc[valid].drop_duplicates(subset=["text", "category"]).copy()
    cleaned["category"] = cleaned["category"].str.title()
    cleaned.to_csv(CLEAN, index=False)

    category_counts = cleaned["category"].value_counts().to_dict()
    X_train, X_test, y_train, y_test = train_test_split(
        cleaned["text"], cleaned["category"], test_size=0.20,
        random_state=42, stratify=cleaned["category"]
    )
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    majority = y_train.value_counts().idxmax()
    baseline_pred = [majority] * len(y_test)
    model = LogisticRegression(max_iter=2000, class_weight="balanced", random_state=42)
    model.fit(X_train_vec, y_train)
    pred = model.predict(X_test_vec)

    def metrics(name, truth, guess):
        return (f"{name}: accuracy={accuracy_score(truth, guess):.2f}, "
                f"macro_f1={f1_score(truth, guess, average='macro', zero_division=0):.2f}\n"
                f"Confusion matrix (labels={list(model.classes_)}):\n"
                f"{confusion_matrix(truth, guess, labels=model.classes_)}\n")

    # Three representative error-analysis rows: actual model errors first; if fewer than
    # three, show the lowest-confidence test examples and explain they are uncertain.
    test_frame = pd.DataFrame({"text": X_test.values, "actual": y_test.values, "predicted": pred})
    errors = test_frame[test_frame.actual != test_frame.predicted].head(3)
    if len(errors) < 3:
        probabilities = model.predict_proba(X_test_vec).max(axis=1)
        uncertain = test_frame.assign(confidence=probabilities).sort_values("confidence").head(3-len(errors))
        errors = pd.concat([errors, uncertain], ignore_index=True)

    # Unsupervised clustering over all cleaned ticket TF-IDF vectors.
    all_vec = vectorizer.fit_transform(cleaned["text"])
    clusters = KMeans(n_clusters=3, random_state=42, n_init=10).fit_predict(all_vec)
    cluster_table = pd.crosstab(clusters, cleaned["category"])

    report = [
        f"Rows: {before_rows} -> {len(cleaned)}",
        f"Missing percentage before cleaning:\n{missing_pct.to_string()}",
        f"Exact duplicate rows before cleaning: {duplicate_rows}",
        f"Category balance after cleaning: {category_counts}",
        f"Removed rows: {before_rows-len(cleaned)} (blank/invalid fields and duplicate records)",
        metrics("Baseline (majority class)", y_test, baseline_pred),
        metrics("TF-IDF + LogisticRegression", y_test, pred),
        "Classification report:\n" + classification_report(y_test, pred, zero_division=0),
        "Three misclassified/uncertain examples:"
    ]
    for _, row in errors.iterrows():
        reason = ("The wording may overlap categories or contain too little category-specific context."
                  if row.actual != row.predicted else
                  "Not misclassified; included as a low-confidence example because fewer than three errors occurred.")
        report.append(f"- Text: {row.text!r} | actual={row.actual} | predicted={row.predicted} | {reason}")
    report += [
        "KMeans cluster vs real category crosstab (clusters have no inherent category names):",
        cluster_table.to_string(),
        "Cluster comparison:",
        "1. A cluster dominated by one category suggests similar vocabulary, but does not prove labels were learned.",
        "2. Mixed clusters are expected because tickets can share words such as account, app, payment, and update.",
        "3. KMeans is unsupervised: it groups by TF-IDF distance without using the category column."
    ]
    (HERE / "task1_report.txt").write_text("\n\n".join(report), encoding="utf-8")
    print("\n\n".join(report))
    print(f"\nCreated: {CLEAN}")

if __name__ == "__main__":
    main()
