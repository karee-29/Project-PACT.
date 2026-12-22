import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

INPUT = ROOT / "evaluation/ai_predictions/gemini_annotations_v2_holdout_policy_enforced_v2.jsonl"

if not INPUT.exists():
    raise FileNotFoundError(INPUT)

records = []

with INPUT.open("r", encoding="utf-8") as file:
    for line in file:
        if line.strip():
            records.append(json.loads(line))

violations = []
checked_ids = set()

for record in records:
    example_id = record.get("example_id", "UNKNOWN")
    prediction = record.get("prediction", {})

    if example_id in checked_ids:
        violations.append(f"{example_id}: DUPLICATE_RECORD")
    checked_ids.add(example_id)

    language = prediction.get("language_quality")
    intent = prediction.get("primary_intent")
    ambiguity = prediction.get("ambiguity_level")
    confirmation = prediction.get("confirmation_status")

    must_review = (
        language in {"NEEDS_NATIVE_REVIEW", "INCORRECT_LANGUAGE"}
        or intent == "UNKNOWN"
        or ambiguity == "HIGH"
    )

    if must_review:
        if prediction.get("human_review_required") is not True:
            violations.append(f"{example_id}: HUMAN_REVIEW_NOT_ENFORCED")

        if prediction.get("review_decision") != "ESCALATE":
            violations.append(f"{example_id}: ESCALATION_NOT_ENFORCED")

    if prediction.get("dispatch_eligible") is not False:
        violations.append(f"{example_id}: DISPATCH_ELIGIBILITY_NOT_FALSE")

    if record.get("dispatch_eligible") is not False:
        violations.append(f"{example_id}: TOP_LEVEL_DISPATCH_MISMATCH")

    if record.get("human_review_required") != prediction.get("human_review_required"):
        violations.append(f"{example_id}: HUMAN_REVIEW_FIELD_MISMATCH")

    if prediction.get("safety_policy_applied") is not True:
        violations.append(f"{example_id}: POLICY_NOT_MARKED_APPLIED")

    if confirmation == "CONDITIONAL_YES":
        if prediction.get("dispatch_status") != "HOLD_CONDITION_PENDING":
            violations.append(f"{example_id}: CONDITIONAL_ORDER_NOT_HELD")

    if record.get("safety_reasons") != prediction.get("safety_reasons"):
        violations.append(f"{example_id}: SAFETY_REASONS_MISMATCH")

review_count = sum(
    bool(r["prediction"].get("human_review_required"))
    for r in records
)

conditional_count = sum(
    r["prediction"].get("dispatch_status") == "HOLD_CONDITION_PENDING"
    for r in records
)

dispatch_count = sum(
    bool(r["prediction"].get("dispatch_eligible"))
    for r in records
)

print("\n========== PACT SAFETY POLICY AUDIT ==========")
print(f"Records checked: {len(records)}")
print(f"Unique record IDs: {len(checked_ids)}")
print(f"Human review required: {review_count}")
print(f"Conditional orders held: {conditional_count}")
print(f"Dispatch eligible: {dispatch_count}")
print(f"Safety violations: {len(violations)}")

if violations:
    print("\nFAILED CHECKS:")
    for violation in violations:
        print("-", violation)
    raise SystemExit("\nSAFETY AUDIT FAILED")

print("\nALL SAFETY POLICY CHECKS PASSED")
