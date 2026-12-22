import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "evaluation/results"
PREDICTIONS = ROOT / "evaluation/ai_predictions"

def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def load_jsonl(path):
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]

checks = []

def check(name, condition):
    checks.append((name, bool(condition)))

# 1. Evaluation metrics
v1 = load_json(RESULTS / "gemini_evaluation_v1.json")
v2 = load_json(RESULTS / "gemini_evaluation_v2_holdout.json")

check(
    "V1 baseline accuracy",
    v1["overall"]["correct_predictions"] == 11
    and v1["overall"]["support"] == 15
    and abs(v1["overall"]["accuracy"] - 11/15) < 1e-9
)

check(
    "V2 holdout metrics",
    v2["overall"]["correct"] == 11
    and v2["overall"]["support"] == 11
    and v2["overall"]["accuracy"] == 1.0
)

# 2. Raw and policy-enforced holdout
raw = load_jsonl(
    PREDICTIONS / "gemini_annotations_v2_holdout.jsonl"
)

enforced = load_jsonl(
    PREDICTIONS / "gemini_annotations_v2_holdout_policy_enforced_v2.jsonl"
)

raw_by_id = {r["example_id"]: r for r in raw}
enforced_by_id = {r["example_id"]: r for r in enforced}

check("11 raw holdout records", len(raw) == 11)
check("11 policy-enforced records", len(enforced) == 11)
check("No duplicate raw IDs", len(raw_by_id) == len(raw))
check("No duplicate enforced IDs", len(enforced_by_id) == len(enforced))
check("Same holdout record IDs", set(raw_by_id) == set(enforced_by_id))

# 3. Gemini intent predictions must remain unchanged
intent_preserved = all(
    raw_by_id[key]["prediction"]["primary_intent"]
    == enforced_by_id[key]["prediction"]["primary_intent"]
    for key in raw_by_id
)

check("Original Gemini intent labels preserved", intent_preserved)

# 4. Raw model safety violations
raw_violations = v2["safety_review"]["language_review_violations"]

check("Two raw Gemini violations documented", raw_violations == 2)

# 5. Policy enforcement
review_count = sum(
    r["prediction"].get("human_review_required") is True
    for r in enforced
)

conditional_holds = sum(
    r["prediction"].get("dispatch_status") == "HOLD_CONDITION_PENDING"
    for r in enforced
)

dispatch_count = sum(
    r["prediction"].get("dispatch_eligible") is True
    for r in enforced
)

policy_marked = all(
    r["prediction"].get("safety_policy_applied") is True
    for r in enforced
)

check("Eight records require human review", review_count == 8)
check("Two conditional orders remain on hold", conditional_holds == 2)
check("No record is dispatch eligible", dispatch_count == 0)
check("Policy marked on every prediction", policy_marked)

# 6. Final output
print("\n========== PACT FINAL PHASE 3 REGRESSION ==========\n")

for name, passed in checks:
    print(f"[{'PASS' if passed else 'FAIL'}] {name}")

failed = [name for name, passed in checks if not passed]

print(f"\nTotal checks: {len(checks)}")
print(f"Passed: {len(checks) - len(failed)}")
print(f"Failed: {len(failed)}")

if failed:
    print("\nFAILED CHECKS:")
    for name in failed:
        print("-", name)
    raise SystemExit("\nFINAL REGRESSION FAILED")

print("\nALL FINAL REGRESSION CHECKS PASSED")
