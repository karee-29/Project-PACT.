import json
from pathlib import Path

from safety_policy import enforce_safety_policy

ROOT = Path(__file__).resolve().parents[1]

SOURCE = ROOT / "evaluation/ai_predictions/gemini_annotations_v2_holdout.jsonl"
OUTPUT = ROOT / "evaluation/ai_predictions/gemini_annotations_v2_holdout_policy_enforced.jsonl"

if not SOURCE.exists():
    raise FileNotFoundError(f"Input file not found: {SOURCE}")

if OUTPUT.exists():
    raise FileExistsError(
        f"Output already exists: {OUTPUT}\n"
        "Do not overwrite previous results. Inspect or version the output first."
    )

processed = 0
review_count = 0
dispatch_eligible_count = 0

with SOURCE.open("r", encoding="utf-8") as source, \
     OUTPUT.open("w", encoding="utf-8") as output:

    for line in source:
        if not line.strip():
            continue

        prediction = json.loads(line)
        enforced = enforce_safety_policy(prediction)

        output.write(json.dumps(enforced, ensure_ascii=False) + "\n")

        processed += 1
        review_count += bool(enforced.get("human_review_required"))
        dispatch_eligible_count += bool(enforced.get("dispatch_eligible"))

print("SAFETY POLICY APPLICATION COMPLETE")
print(f"Records processed: {processed}")
print(f"Records requiring human review: {review_count}")
print(f"Dispatch eligible: {dispatch_eligible_count}")
print(f"Output: {OUTPUT}")
