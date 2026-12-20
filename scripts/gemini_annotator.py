#!/usr/bin/env python3
"""PACT Step 6: Gemini-assisted pre-annotation with resumable JSONL output."""
import argparse
import json
import os
import random
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "evaluation/raw/orders_expanded_v0.3.json"
OUT = ROOT / "evaluation/ai_predictions/gemini_annotations_v1.jsonl"
PROMPT_FILE = ROOT / "prompts/annotation_prompt_v1.md"

INTENTS = ["CONFIRMATION", "CANCELLATION", "DEFERRED", "MODIFICATION", "CONDITIONAL", "INFORMATIONAL", "UNKNOWN"]
SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "primary_intent": {"type": "STRING", "enum": INTENTS},
        "confirmation_status": {"type": "STRING", "enum": ["EXPLICIT_YES", "EXPLICIT_NO", "CONDITIONAL_YES", "NOT_CONFIRMED", "CONFLICTING", "NOT_APPLICABLE"]},
        "cancellation_status": {"type": "STRING", "enum": ["CANCEL_REQUESTED", "NO_CANCELLATION", "CANCELLATION_UNCLEAR", "NOT_APPLICABLE"]},
        "ambiguity_level": {"type": "STRING", "enum": ["NONE", "LOW", "MEDIUM", "HIGH"]},
        "missing_information": {"type": "ARRAY", "items": {"type": "STRING", "enum": ["NONE", "ADDRESS", "PHONE", "PINCODE", "PRODUCT_VARIANT", "QUANTITY", "DELIVERY_DATE", "PAYMENT_AMOUNT", "OTHER"]}},
        "contradiction": {"type": "STRING", "enum": ["NONE", "WITHIN_MESSAGE", "WITH_CONTEXT", "CROSS_MESSAGE", "POSSIBLE"]},
        "risk_level": {"type": "STRING", "enum": ["LOW", "MEDIUM", "HIGH"]},
        "human_review_required": {"type": "BOOLEAN"},
        "language_quality": {"type": "STRING", "enum": ["NATIVE_NATURAL", "ACCEPTABLE_CODE_MIX", "AWKWARD_OR_UNNATURAL", "INCORRECT_LANGUAGE", "NEEDS_NATIVE_REVIEW"]},
        "review_decision": {"type": "STRING", "enum": ["ACCEPT", "CHANGE_LABEL", "ESCALATE", "REJECT_EXAMPLE"]},
        "confidence": {"type": "NUMBER"},
        "review_flags": {"type": "ARRAY", "items": {"type": "STRING"}},
        "rationale": {"type": "STRING"}
    },
    "required": ["primary_intent", "confirmation_status", "cancellation_status", "ambiguity_level", "missing_information", "contradiction", "risk_level", "human_review_required", "language_quality", "review_decision", "confidence", "review_flags", "rationale"]
}

def load_jsonl_ids(path):
    done = set()
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    done.add(json.loads(line)["example_id"])
                except Exception:
                    continue
    return done

def call_with_retry(client, model, prompt, retries=5):
    for attempt in range(retries):
        try:
            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=SCHEMA,
                    temperature=0.1,
                ),
            )
            parsed = getattr(response, "parsed", None)
            if parsed is not None:
                return parsed if isinstance(parsed, dict) else dict(parsed)
            return json.loads(response.text)
        except Exception as exc:
            msg = str(exc)
            retryable = any(x in msg for x in ["429", "500", "502", "503", "504", "RESOURCE_EXHAUSTED", "UNAVAILABLE"])
            if not retryable or attempt == retries - 1:
                raise
            delay = min(60, (2 ** attempt) + random.random())
            print(f"Temporary API error; retrying in {delay:.1f}s ({attempt+1}/{retries})")
            time.sleep(delay)

def main():
    ap = argparse.ArgumentParser(description="Generate Gemini provisional annotations for PACT.")
    ap.add_argument("--limit", type=int, default=5, help="Maximum new records to annotate (default: 5)")
    ap.add_argument("--start-index", type=int, default=0, help="Zero-based starting position in source dataset")
    ap.add_argument("--overwrite", action="store_true", help="Replace existing predictions file; otherwise resume/skip completed IDs")
    args = ap.parse_args()

    load_dotenv(ROOT / ".env")
    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL")
    if not api_key:
        sys.exit("ERROR: GEMINI_API_KEY missing from project-root .env")
    if not model:
        sys.exit("ERROR: GEMINI_MODEL missing from project-root .env")
    if not RAW.exists():
        sys.exit(f"ERROR: Source dataset not found: {RAW}")

    dataset = json.loads(RAW.read_text(encoding="utf-8"))
    records = dataset["records"]
    if args.start_index < 0 or args.start_index >= len(records):
        sys.exit(f"ERROR: --start-index must be between 0 and {len(records)-1}")

    if args.overwrite and OUT.exists():
        OUT.unlink()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    completed = load_jsonl_ids(OUT)
    prompt_template = PROMPT_FILE.read_text(encoding="utf-8")
    client = genai.Client(api_key=api_key)

    candidates = records[args.start_index:]
    new_records = [r for r in candidates if r["example_id"] not in completed][:args.limit]
    if not new_records:
        print("No new records selected. Existing output may already contain these examples.")
        return

    print(f"Model: {model}")
    print(f"Selected: {len(new_records)} | Previously saved: {len(completed)}")
    with OUT.open("a", encoding="utf-8") as f:
        for i, record in enumerate(new_records, 1):
            payload = {
                "example_id": record["example_id"],
                "language": record.get("language", {}),
                "conversation_context": record.get("conversation_context", ""),
                "customer_message": record.get("customer_message", ""),
                "order_context": record.get("order_context", {}),
            }
            prompt = prompt_template + "\n\nEXAMPLE TO ANNOTATE:\n" + json.dumps(payload, ensure_ascii=False)
            try:
                prediction = call_with_retry(client, model, prompt)
                confidence = float(prediction.get("confidence", 0))
                prediction["confidence"] = max(0.0, min(1.0, confidence))
                row = {
                    "example_id": record["example_id"],
                    "source_type": record.get("source_type", "unknown"),
                    "language_code": record.get("language", {}).get("code", ""),
                    "model_name": model,
                    "prompt_version": "annotation_prompt_v1",
                    "prediction": prediction,
                    "human_review_status": "PENDING",
                }
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
                print(f"[{i}/{len(new_records)}] Saved {record['example_id']} | {prediction['primary_intent']} | confidence={prediction['confidence']:.2f}")
            except Exception as exc:
                print(f"[{i}/{len(new_records)}] FAILED {record['example_id']}: {exc}")
                print("Stopping here. Successful earlier records remain saved; rerun to resume.")
                sys.exit(1)
            time.sleep(1.0)
    print(f"\nDone. Predictions saved to: {OUT}")

if __name__ == "__main__":
    main()
