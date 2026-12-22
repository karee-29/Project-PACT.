import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "evaluation/results/phase3_artifact_manifest_v2.json"
TEMP = OUTPUT.with_suffix(".tmp")

ARTIFACTS = [
    "prompts/annotation_prompt_v1.md",
    "prompts/annotation_prompt_v2.md",
    "scripts/gemini_annotator.py",
    "scripts/gemini_annotator_v2.py",
    "scripts/gemini_annotator_v2_holdout.py",
    "scripts/annotation_validator.py",
    "scripts/validate_human_review.py",
    "scripts/freeze_ground_truth.py",
    "scripts/evaluate_frozen_ground_truth.py",
    "scripts/evaluate_v2_holdout.py",
    "scripts/safety_policy.py",
    "scripts/test_safety_policy.py",
    "scripts/apply_safety_policy_to_holdout_v2.py",
    "scripts/audit_safety_policy.py",
    "evaluation/ground_truth/ground_truth_v1.csv",
    "evaluation/ai_predictions/gemini_annotations_v2_holdout.jsonl",
    "evaluation/ai_predictions/gemini_annotations_v2_holdout_policy_enforced_v2.jsonl",
    "evaluation/results/gemini_evaluation_v1.json",
    "evaluation/results/gemini_evaluation_v1.md",
    "evaluation/results/gemini_evaluation_v2_holdout.json",
    "evaluation/results/gemini_evaluation_v2_holdout.md",
    "evaluation/results/phase3_final_safety_evaluation_v1.md",
    "evaluation/taxonomy/annotation_taxonomy_adjudication_v1.md",
]

if OUTPUT.exists() or TEMP.exists():
    raise FileExistsError("V2 manifest or temporary file already exists.")

entries = []
missing = []

for relative in ARTIFACTS:
    path = ROOT / relative

    if not path.is_file():
        missing.append(relative)
        continue

    entries.append({
        "path": relative,
        "size_bytes": path.stat().st_size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest()
    })

if missing:
    print("Missing files:")
    for item in missing:
        print("-", item)
    raise SystemExit("Manifest generation stopped.")

manifest = {
    "project": "PACT",
    "phase": 3,
    "manifest_version": "v2",
    "created_at_utc": datetime.now(timezone.utc).isoformat(),
    "artifact_count": len(entries),
    "integrity_algorithm": "SHA-256",
    "evaluation_scope": "Synthetic pilot dataset and exploratory holdout",
    "production_ready": False,
    "artifacts": entries
}

payload = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"

# Write temporary file, validate it, then publish.
TEMP.write_text(payload, encoding="utf-8")

check = json.loads(TEMP.read_text(encoding="utf-8"))

if len(check["artifacts"]) != len(ARTIFACTS):
    raise RuntimeError("Manifest validation failed.")

TEMP.replace(OUTPUT)

print("PHASE 3 MANIFEST V2 CREATED")
print(f"Artifacts: {len(entries)}")
print(f"File: {OUTPUT}")
print(f"Size: {OUTPUT.stat().st_size} bytes")
