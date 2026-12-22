
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

SOURCE = ROOT / "evaluation/human_review/ground_truth_candidates_v1.csv"
OUTPUT_DIR = ROOT / "evaluation/ground_truth"

OUTPUT = OUTPUT_DIR / "ground_truth_v1.csv"
MANIFEST = OUTPUT_DIR / "ground_truth_manifest_v1.json"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

if not SOURCE.exists():
    raise FileNotFoundError(f"Missing source file: {SOURCE}")

df = pd.read_csv(SOURCE)

required_columns = [
    "example_id",
    "customer_message",
    "language_name",
    "predicted_intent",
    "human_final_intent",
    "human_decision",
    "language_understood",
    "human_notes",
]

missing = [c for c in required_columns if c not in df.columns]
if missing:
    raise ValueError(f"Missing columns: {missing}")

if df["example_id"].duplicated().any():
    raise ValueError("Duplicate example IDs detected.")

if not df["human_decision"].isin(
    ["ACCEPT_MODEL_LABEL", "CHANGE_LABEL"]
).all():
    raise ValueError("Unverified decisions found in candidate dataset.")

if not (df["human_review_status"] == "REVIEWED").all():
    raise ValueError("Some records have not been reviewed.")

if not (df["language_understood"] == "YES").all():
    raise ValueError("Some records have unresolved language status.")

if not df["human_final_intent"].notna().all():
    raise ValueError("Missing human-final intent labels.")

# Preserve all source columns and original model predictions.
df.to_csv(OUTPUT, index=False, encoding="utf-8-sig")

manifest = {
    "dataset_name": "PACT Human-Reviewed Ground Truth",
    "version": "v1",
    "record_count": len(df),
    "source_file": "evaluation/human_review/ground_truth_candidates_v1.csv",
    "review_method": "AI-assisted, single human reviewer",
    "verified_records": len(df),
    "unresolved_language_records": 85,
    "unresolved_records_included": False,
    "excluded_from_verified_evaluation": 85,
    "independent_double_annotation": False,
    "inter_annotator_agreement_calculated": False,
    "limitations": [
        "Small pilot evaluation dataset.",
        "Single-reviewer annotation process.",
        "Not representative of all eight target languages.",
        "85 language-escalated records are excluded.",
        "Results must not be generalized to all Indian COD customers."
    ]
}

with open(MANIFEST, "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=4, ensure_ascii=False)

print("GROUND-TRUTH DATASET CREATED")
print(f"Records: {len(df)}")
print(f"Dataset: {OUTPUT}")
print(f"Manifest: {MANIFEST}")
