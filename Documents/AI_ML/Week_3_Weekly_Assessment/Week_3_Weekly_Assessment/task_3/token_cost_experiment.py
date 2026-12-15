from pathlib import Path
import os
import tiktoken
from dotenv import load_dotenv

# REPLACE these with the exact trainer-provided prices, expressed as USD per 1M tokens.
INPUT_PRICE_PER_MILLION = 0.15
OUTPUT_PRICE_PER_MILLION = 0.60
CHATS_PER_DAY = 300
DAYS_PER_MONTH = 30
INPUT_TOKENS_PER_CHAT = 1200
OUTPUT_TOKENS_PER_CHAT = 300

TEXTS = {
    "Sentence": "The support team resolved my login issue today.",
    "Paragraph": "Our company uses a customer support platform to manage billing, technical, and account questions. The team reviews incoming tickets, assigns categories, and tracks resolution time.",
    "Longer text": ("Machine learning systems learn patterns from examples. A supervised model uses labeled examples, "
                    "while an unsupervised model finds structure without labels. Evaluation metrics help compare "
                    "models against a simple baseline and identify failure cases. " * 8),
    "JSON": '{"employee_id": 1042, "department": "Engineering", "leave_balance": 12.5, "active": true}'
}

def token_report():
    enc = tiktoken.get_encoding("cl100k_base")
    rows = []
    for name, text in TEXTS.items():
        tokens = len(enc.encode(text))
        words = len(text.split())
        rows.append((name, words, tokens, round(words / tokens, 3) if tokens else 0))
    return rows

def cost_report():
    total_input = CHATS_PER_DAY * DAYS_PER_MONTH * INPUT_TOKENS_PER_CHAT
    total_output = CHATS_PER_DAY * DAYS_PER_MONTH * OUTPUT_TOKENS_PER_CHAT
    input_cost = total_input / 1_000_000 * INPUT_PRICE_PER_MILLION
    output_cost = total_output / 1_000_000 * OUTPUT_PRICE_PER_MILLION
    return total_input, total_output, input_cost, output_cost, input_cost + output_cost

def live_gemini_experiment():
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        print("\nLIVE TEMPERATURE / HALLUCINATION TEST NOT RUN: set GEMINI_API_KEY.")
        return
    from google import genai

    client = genai.Client(api_key=key)
    model = "gemini-3.5-flash-lite"
    prompt = "Write a two-sentence explanation of why clear support ticket categories help a service team."
    for temp in (0, 1.0):
        print(f"\nTemperature={temp}")
        for run in range(1, 6):
            response = client.interactions.create(
                model=model,
                input=prompt,
                generation_config={"temperature": temp},
            )
            print(f"Run {run}: {response.output_text}")
    unknown = "Who won the fictional 1897 Moonlight Cup in the city of Zoravia?"
    for instruction in ("Answer the question.", "If unsure, say I don't know. Do not invent facts."):
        response = client.interactions.create(
            model=model,
            input=instruction + "\n" + unknown,
            generation_config={"temperature": 0},
        )
        print(f"\nHallucination test [{instruction}]: {response.output_text}")

def main():
    print("TOKEN / WORD REPORT (cl100k_base)")
    print("Text | Words | Tokens | Words per token")
    for row in token_report():
        print(" | ".join(map(str, row)))
    ti, to, ci, co, total = cost_report()
    print("\nMONTHLY COST ESTIMATE")
    print(f"Chats/month: {CHATS_PER_DAY * DAYS_PER_MONTH}")
    print(f"Input tokens: {ti:,}; output tokens: {to:,}")
    print(f"Input cost: ${ci:.4f}; output cost: ${co:.4f}; total: ${total:.4f}")
    print(f"Rates used: input ${INPUT_PRICE_PER_MILLION}/1M; output ${OUTPUT_PRICE_PER_MILLION}/1M")
    live_gemini_experiment()

if __name__ == "__main__":
    main()
