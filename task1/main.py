import json
import os
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

def get_client():
    if not os.getenv("GEMINI_API_KEY"):
        raise RuntimeError("GEMINI_API_KEY is missing. Copy .env.example to .env and add your key.")
    return genai.Client()

def classify(client, model, prompt_template, ticket):
    prompt = prompt_template.replace("{ticket}", ticket)
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0, max_output_tokens=20),
    )
    time.sleep(5)
    return (response.text or "").strip().replace("`", "")

def run_eval(version):
    prompt_path = ROOT / "prompts" / f"classifier_{version}.txt"
    template = prompt_path.read_text(encoding="utf-8")
    rows = [json.loads(line) for line in (ROOT / "golden.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    client = get_client()
    model = "gemini-3.5-flash-lite"
    correct = 0
    for row in rows:
        predicted = classify(client, model, template, row["ticket"])
        predicted = predicted.splitlines()[0].strip()
        ok = predicted.casefold() == row["category"].casefold()
        correct += int(ok)
        print(f"Expected: {row['category']:<10} Predicted: {predicted:<15} {'OK' if ok else 'WRONG'}")
    accuracy = correct / len(rows) * 100
    print(f"{version}: {correct}/{len(rows)} ({accuracy:.1f}%)")
    return accuracy

if __name__ == "__main__":
    v1 = run_eval("v1")
    v2 = run_eval("v2")
    print(f"Accuracy difference: {v2-v1:+.1f} percentage points")




