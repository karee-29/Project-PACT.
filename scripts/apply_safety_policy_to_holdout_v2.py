import json
from pathlib import Path

from safety_policy import enforce_safety_policy

ROOT = Path(__file__).resolve().parents[1]

SOURCE = ROOT / "evaluation/ai_predictions/gemini_annotations_v2_holdout.jsonl"
OUTPUT = ROOT / "evaluation/ai_predictions/gemini_annotations_v2_holdout_policy_enforced_v2.jsonl"

if not SOURCE.exists():
    raise FileNotFoundError(f"Input file not found: {SOURCE}")

if OUTPUT.exists():
    raise FileExistsError(f"Output already exists: {OUTPUT}")

processed = 0
review_count = 0
conditional_holds = 0
dispatch_eligible_count = 0

with SOURCE.open("r", encoding="utf-8") as source, \
     OUTPUT.open("w", encoding="utf-8") as output:

    for line in source:
        if not line.strip():
            continue

        record = json.loads(line)

        if "prediction" not in record:
            raise ValueError(
                f"Missing nested prediction for {record.get('example_id')}"
            )

        # Apply policy to the actual Gemini prediction.
        enforced = enforce_safety_policy(record["prediction"])

        # Preserve the record and replace only its prediction with
        # the policy-enforced version.
        record["prediction"] = enforced

        # Mirror important operational fields at record level.
        record["human_review_required"] = enforced["human_review_required"]
        record["review_decision"] = enforced["review_decision"]
        record["dispatch_eligible"] = enforced["dispatch_eligible"]
        record["dispatch_status"] = enforced["dispatch_status"]
        record["safety_policy_applied"] = enforced["safety_policy_applied"]
        record["safety_reasons"] = enforced["safety_reasons"]

        output.write(json.dumps(record, ensure_ascii=False) + "\n")

        processed += 1
        review_count += bool(enforced["human_review_required"])
        conditional_holds += (
            enforced["dispatch_status"] == "HOLD_CONDITION_PENDING"
        )
        dispatch_eligible_count += bool(enforced["dispatch_eligible"])

print("\nCORRECTED SAFETY POLICY APPLICATION COMPLETE")
print(f"Records processed: {processed}")
print(f"Records requiring human review: {review_count}")
print(f"Conditional orders on hold: {conditional_holds}")
print(f"Dispatch eligible: {dispatch_eligible_count}")
print(f"Output: {OUTPUT}")
