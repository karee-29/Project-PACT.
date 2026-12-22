import json
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from gemini_annotator import ROOT, SCHEMA, call_with_retry

RAW = ROOT / "evaluation/raw/orders_expanded_v0.3.json"
PROMPT_FILE = ROOT / "prompts/annotation_prompt_v2.md"
OUT = ROOT / "evaluation/ai_predictions/gemini_annotations_v2_holdout.jsonl"

TARGET_IDS = ["SYN064", "SYN177", "SYN186", "SYN078", "SYN079", "SYN193", "SYN049", "SYN195", "SYN075", "SYN010", "SYN069"]


def main():
    load_dotenv(ROOT / ".env")

    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL")

    if not api_key or not model:
        sys.exit("ERROR: Check GEMINI_API_KEY and GEMINI_MODEL in .env")

    if not RAW.exists():
        sys.exit(f"Source dataset not found: {RAW}")

    if not PROMPT_FILE.exists():
        sys.exit(f"Prompt V2 not found: {PROMPT_FILE}")

    if OUT.exists():
        sys.exit(
            f"Output already exists: {OUT}\n"
            "Do not overwrite it. Inspect or rename it before another run."
        )

    dataset = json.loads(RAW.read_text(encoding="utf-8"))
    records = dataset["records"]
    selected = {
        r["example_id"]: r
        for r in records
        if r.get("example_id") in TARGET_IDS
    }

    missing = [x for x in TARGET_IDS if x not in selected]
    if missing:
        sys.exit(f"Missing source records: {missing}")

    prompt_template = PROMPT_FILE.read_text(encoding="utf-8")
    client = genai.Client(api_key=api_key)

    OUT.parent.mkdir(parents=True, exist_ok=True)

    print("Model:", model)
    print("Prompt version: annotation_prompt_v2")
    print("Selected records:", len(TARGET_IDS))
    print("Output:", OUT)

    with OUT.open("w", encoding="utf-8") as f:
        for index, example_id in enumerate(TARGET_IDS, 1):
            record = selected[example_id]

            payload = {
                "example_id": record["example_id"],
                "language": record.get("language", {}),
                "conversation_context": record.get("conversation_context", ""),
                "customer_message": record.get("customer_message", ""),
                "order_context": record.get("order_context", {})
            }

            prompt = (
                prompt_template
                + "\n\nEXAMPLE TO ANNOTATE:\n"
                + json.dumps(payload, ensure_ascii=False)
            )

            try:
                prediction = call_with_retry(client, model, prompt)
                confidence = float(prediction.get("confidence", 0))

                if not 0 <= confidence <= 1:
                    raise ValueError("Confidence must be between 0 and 1")

                prediction["confidence"] = confidence

                row = {
                    "example_id": example_id,
                    "source_type": record.get("source_type", "unknown"),
                    "language_code": record.get("language", {}).get("code", ""),
                    "model_name": model,
                    "prompt_version": "annotation_prompt_v2_safety_candidate",
                    "prediction": prediction,
                    "human_review_status": "PENDING"
                }

                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()

                print(
                    f"[{index}/{len(TARGET_IDS)}] {example_id} | "
                    f"{prediction.get('primary_intent')} | "
                    f"confidence={confidence:.2f} | "
                    f"risk={prediction.get('risk_level')}"
                )

            except Exception as exc:
                print(f"FAILED {example_id}: {exc}")
                sys.exit(1)

            time.sleep(1)

    print("\nV2 TEST COMPLETE")
    print("Predictions saved:", OUT)


if __name__ == "__main__":
    main()

