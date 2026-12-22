from pathlib import Path
import pandas as pd
import json

ROOT = Path(__file__).resolve().parents[1]
REVIEW_DIR = ROOT / "evaluation" / "review_workbooks"
FLAGGED = REVIEW_DIR / "human_review_workbook_v1.csv"
SPOT = REVIEW_DIR / "unflagged_random_spot_check_v1.csv"
OUT_DIR = ROOT / "evaluation" / "human_review"
OUT_DIR.mkdir(parents=True, exist_ok=True)

REQUIRED = [
    "example_id", "predicted_intent",
    "human_review_status", "human_final_intent",
    "human_decision", "language_understood", "human_notes"
]
INTENTS = {
    "CONFIRMATION", "CANCELLATION", "DEFERRED",
    "MODIFICATION", "CONDITIONAL", "INFORMATIONAL", "UNKNOWN"
}
DECISIONS = {
    "ACCEPT_MODEL_LABEL", "CHANGE_LABEL",
    "ESCALATE_LANGUAGE", "EXCLUDE_FROM_EVALUATION"
}

def load_and_check(path):
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")
    df = pd.read_csv(path, dtype=str).fillna("")
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"{path.name}: missing columns: {missing}")

    errors = []
    for col in REQUIRED:
        blanks = df[col].astype(str).str.strip().eq("")
        if blanks.any():
            errors.append(f"{path.name}: {int(blanks.sum())} blank values in {col}")

    bad_status = sorted(set(df["human_review_status"]) - {"REVIEWED"})
    bad_intents = sorted(set(df["human_final_intent"]) - INTENTS)
    bad_decisions = sorted(set(df["human_decision"]) - DECISIONS)
    bad_understood = sorted(set(df["language_understood"]) - {"YES", "NO"})

    if bad_status: errors.append(f"{path.name}: invalid review status {bad_status}")
    if bad_intents: errors.append(f"{path.name}: invalid intents {bad_intents}")
    if bad_decisions: errors.append(f"{path.name}: invalid decisions {bad_decisions}")
    if bad_understood: errors.append(f"{path.name}: invalid language_understood values {bad_understood}")

    accept_mismatch = df[
        (df["human_decision"] == "ACCEPT_MODEL_LABEL") &
        (df["human_final_intent"] != df["predicted_intent"])
    ]
    change_same = df[
        (df["human_decision"] == "CHANGE_LABEL") &
        (df["human_final_intent"] == df["predicted_intent"])
    ]
    bad_escalation = df[
        (df["human_decision"] == "ESCALATE_LANGUAGE") &
        (df["language_understood"] != "NO")
    ]
    bad_verified = df[
        (df["human_decision"].isin(["ACCEPT_MODEL_LABEL", "CHANGE_LABEL"])) &
        (df["language_understood"] != "YES")
    ]

    if len(accept_mismatch): errors.append(f"{path.name}: {len(accept_mismatch)} ACCEPT rows whose final intent differs from prediction")
    if len(change_same): errors.append(f"{path.name}: {len(change_same)} CHANGE rows whose final intent equals prediction")
    if len(bad_escalation): errors.append(f"{path.name}: {len(bad_escalation)} escalations not marked language_understood=NO")
    if len(bad_verified): errors.append(f"{path.name}: {len(bad_verified)} accepted/changed rows not marked language_understood=YES")

    return df, errors

flagged, errors1 = load_and_check(FLAGGED)
spot, errors2 = load_and_check(SPOT)
errors = errors1 + errors2

combined = pd.concat([flagged, spot], ignore_index=True)
duplicate_ids = combined[combined["example_id"].duplicated(keep=False)]["example_id"].unique().tolist()
if duplicate_ids:
    errors.append(f"Duplicate example IDs across workbooks: {duplicate_ids}")

print(f"Flagged records: {len(flagged)}")
print(f"Spot-check records: {len(spot)}")
print(f"Combined records: {len(combined)}")
print("\nDecision counts:")
print(combined["human_decision"].value_counts().to_string())

if errors:
    print("\nVALIDATION FAILED:")
    for error in errors:
        print("-", error)
    raise SystemExit(1)

verified = combined[
    combined["human_decision"].isin(["ACCEPT_MODEL_LABEL", "CHANGE_LABEL"])
].copy()
escalated = combined[combined["human_decision"] == "ESCALATE_LANGUAGE"].copy()
excluded = combined[combined["human_decision"] == "EXCLUDE_FROM_EVALUATION"].copy()

combined_path = OUT_DIR / "human_review_combined_v1.csv"
verified_path = OUT_DIR / "ground_truth_candidates_v1.csv"
escalated_path = OUT_DIR / "language_escalation_v1.csv"
excluded_path = OUT_DIR / "excluded_records_v1.csv"
report_path = OUT_DIR / "human_review_validation_v1.json"

combined.to_csv(combined_path, index=False, encoding="utf-8-sig")
verified.to_csv(verified_path, index=False, encoding="utf-8-sig")
escalated.to_csv(escalated_path, index=False, encoding="utf-8-sig")
excluded.to_csv(excluded_path, index=False, encoding="utf-8-sig")

report = {
    "review_version": "v1",
    "flagged_records": int(len(flagged)),
    "spot_check_records": int(len(spot)),
    "combined_records": int(len(combined)),
    "verified_records": int(len(verified)),
    "language_escalated_records": int(len(escalated)),
    "excluded_records": int(len(excluded)),
    "decision_counts": {str(k): int(v) for k, v in combined["human_decision"].value_counts().items()},
    "duplicate_example_ids": duplicate_ids,
    "structural_validation": "PASSED",
    "note": "AI-assisted, single-reviewer workflow. Escalated language records are not ground truth."
}
report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

print("\nVALIDATION PASSED")
print(f"Combined review: {combined_path}")
print(f"Ground-truth candidates: {verified_path}")
print(f"Language escalations: {escalated_path}")
print(f"Excluded records: {excluded_path}")
print(f"Validation report: {report_path}")
print("\nDo not treat the candidate file as a fully representative ground-truth dataset.")
