import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

OUTPUT = ROOT / "evaluation/results/phase3_artifact_manifest_v1.json"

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

if OUTPUT.exists():
    raise FileExistsError(
        f"Manifest already exists: {OUTPUT}. Do not overwrite it."
    )

missing = []
entries = []

for relative_path in ARTIFACTS:
    path = ROOT / relative_path

    if not path.is_file():
        missing.append(relative_path)
        continue

    digest = hashlib.sha256(path.read_bytes()).hexdigest()

    entries.append({
        "path": relative_path.replace("\\", "/"),
        "size_bytes": path.stat().st_size,
        "sha256": digest
    })

if missing:
    print("MISSING REQUIRED ARTIFACTS:")
    for item in missing:
        print("-", item)
    raise SystemExit("Manifest not generated. Resolve missing files first.")

manifest = {
    "project": "PACT",
    "phase": 3,
    "manifest_version": "v1",
    "created_at_utc": datetime.now(timezone.utc).isoformat(),
    "artifact_count": len(entries),
    "integrity_algorithm": "SHA-256",
    "evaluation_scope": "Synthetic pilot dataset and exploratory holdout",
    "production_ready": False,
    "artifacts": entries
}

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text(
    json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
    encoding="utf-8"
)

print("PHASE 3 ARTIFACT MANIFEST CREATED")
print(f"Artifacts recorded: {len(entries)}")
print(f"Manifest: {OUTPUT}")
print(f"SHA-256 checksums generated: {len(entries)}")
