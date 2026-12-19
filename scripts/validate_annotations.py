#!/usr/bin/env python3
"""Validate PACT annotation completeness and basic cross-field consistency."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUEUE = ROOT / "evaluation/annotations/annotation_queue.json"
SCHEMA = ROOT / "evaluation/schemas/pact-annotation.schema.json"

def main():
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        print("Missing dependency. Run: pip install -r requirements.txt")
        return 2

    payload = json.loads(QUEUE.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    errors = []
    records = payload.get("records", [])
    seen = set()

    for i, rec in enumerate(records):
        for err in validator.iter_errors(rec):
            errors.append(f"record[{i}] {'.'.join(map(str, err.absolute_path))}: {err.message}")
        eid = rec.get("example_id")
        if eid in seen:
            errors.append(f"record[{i}] duplicate example_id {eid}")
        seen.add(eid)

        ann = rec.get("annotation", {})
        meta = rec.get("annotation_metadata", {})
        if meta.get("status") in {"annotated", "reviewed", "adjudicated"}:
            required = ["primary_intent", "ambiguity", "contradictions", "risk_level",
                        "dispatch_recommendation", "human_review_required", "rationale"]
            for field in required:
                if ann.get(field) is None:
                    errors.append(f"{eid}: status={meta.get('status')} but {field} is incomplete")
            if not meta.get("annotator_id"):
                errors.append(f"{eid}: annotated record missing annotator_id")
        if meta.get("status") in {"reviewed", "adjudicated"} and not meta.get("reviewer_id"):
            errors.append(f"{eid}: reviewed record missing reviewer_id")

        if ann.get("dispatch_recommendation") == "ELIGIBLE_FOR_HUMAN_APPROVAL" and ann.get("human_review_required") is False:
            # Allowed only if merchant workflow explicitly permits this; flag for reviewer.
            errors.append(f"{eid}: review recommendation conflicts with human_review_required=false; check policy")

    pending = sum(1 for r in records if r.get("annotation_metadata", {}).get("status") == "pending")
    annotated = sum(1 for r in records if r.get("annotation_metadata", {}).get("status") == "annotated")
    reviewed = sum(1 for r in records if r.get("annotation_metadata", {}).get("status") == "reviewed")
    adjudicated = sum(1 for r in records if r.get("annotation_metadata", {}).get("status") == "adjudicated")

    print(f"Records: {len(records)}")
    print(f"Pending: {pending} | Annotated: {annotated} | Reviewed: {reviewed} | Adjudicated: {adjudicated}")
    if errors:
        print(f"Validation errors: {len(errors)}")
        for e in errors[:50]:
            print("-", e)
        return 1
    print("Annotation structure is valid.")
    if pending:
        print("Note: records are structurally valid but still pending human annotation; this is not a completed ground-truth dataset.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
