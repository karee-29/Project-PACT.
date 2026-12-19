#!/usr/bin/env python3
"""
PACT raw COD dataset validation and cleaning.

- Validates each record against the JSON Schema (when jsonschema is installed).
- Detects exact and normalised duplicate records.
- Detects empty, malformed and suspicious message content.
- Validates language metadata against the project's supported language list.
- Applies conservative Unicode/text normalisation while preserving raw fields.
- Writes cleaned records, rejected records, and machine-readable + Markdown reports.

Usage:
    python scripts/validate_and_clean.py
    python scripts/validate_and_clean.py --input evaluation/raw/orders_raw.json
    python scripts/validate_and_clean.py --strict
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "evaluation/raw/orders_raw.json"
SCHEMA_PATH = ROOT / "evaluation/schemas/pact-order-example.schema.json"
CLEAN_OUTPUT = ROOT / "evaluation/processed/orders_cleaned.json"
REJECTED_OUTPUT = ROOT / "evaluation/processed/orders_rejected.json"
REPORT_JSON = ROOT / "evaluation/results/data_quality_report.json"
REPORT_MD = ROOT / "evaluation/results/data_quality_report.md"

SUPPORTED_LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "ta": "Tamil",
    "te": "Telugu",
    "kn": "Kannada",
    "ml": "Malayalam",
    "bn": "Bengali",
    "mr": "Marathi",
    "hi-Latn-en": "Hinglish",
    "ta-Latn-en": "Tanglish",
}
ZERO_WIDTH_RE = re.compile(r"[\u200B-\u200D\uFEFF]")
CONTROL_RE = re.compile(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]")
WHITESPACE_RE = re.compile(r"\s+")


def load_json(path: Path) -> Any:
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: line {exc.lineno}, column {exc.colno}: {exc.msg}") from exc


def normalise_text(value: str) -> str:
    """Conservative normalisation; raw customer text is never overwritten."""
    value = unicodedata.normalize("NFC", value)
    value = ZERO_WIDTH_RE.sub("", value)
    value = CONTROL_RE.sub("", value)
    value = WHITESPACE_RE.sub(" ", value).strip()
    return value


def stable_digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def schema_errors(record: dict, schema: dict) -> list[str]:
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        return ["jsonschema package is not installed; run: pip install -r requirements.txt"]
    validator = Draft202012Validator(schema)
    return [f"{'.'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}"
            for e in sorted(validator.iter_errors(record), key=lambda e: list(map(str, e.absolute_path)))]


def validate_language(record: dict) -> list[str]:
    errors = []
    lang = record.get("language")
    if not isinstance(lang, dict):
        return ["language must be an object with code and name"]
    code, name = lang.get("code"), lang.get("name")
    if code not in SUPPORTED_LANGUAGES:
        errors.append(f"unsupported language code: {code!r}")
    elif name != SUPPORTED_LANGUAGES[code]:
        errors.append(f"language name mismatch for {code!r}: expected {SUPPORTED_LANGUAGES[code]!r}, got {name!r}")
    return errors


def validate_record(record: Any, schema: dict) -> list[str]:
    if not isinstance(record, dict):
        return ["record must be a JSON object"]
    errors = schema_errors(record, schema)
    for field in ("example_id", "conversation_context", "customer_message"):
        if not isinstance(record.get(field), str) or not record[field].strip():
            errors.append(f"{field} is missing, not a string, or empty")
    if isinstance(record.get("customer_message"), str):
        msg = record["customer_message"]
        if len(msg.strip()) < 1:
            errors.append("customer_message contains only whitespace")
        if CONTROL_RE.search(msg):
            errors.append("customer_message contains control characters")
    if isinstance(record.get("conversation_context"), str) and not record["conversation_context"].strip():
        errors.append("conversation_context contains only whitespace")
    errors.extend(validate_language(record))
    return sorted(set(errors))


def record_fingerprint(record: dict) -> str:
    """Duplicate key ignores example_id and provenance, but includes language, context and message."""
    key = {
        "language_code": record.get("language", {}).get("code"),
        "context": normalise_text(record.get("conversation_context", "")).casefold(),
        "message": normalise_text(record.get("customer_message", "")).casefold(),
    }
    return stable_digest(json.dumps(key, ensure_ascii=False, sort_keys=True))


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate and clean PACT COD message dataset.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--strict", action="store_true", help="exit non-zero if any record is rejected or duplicated")
    args = parser.parse_args()

    input_path = args.input if args.input.is_absolute() else ROOT / args.input
    payload = load_json(input_path)
    if not isinstance(payload, dict) or not isinstance(payload.get("records"), list):
        raise ValueError("Input must be a JSON object containing a 'records' array.")
    schema = load_json(SCHEMA_PATH)
    records = payload["records"]

    accepted, rejected = [], []
    seen_ids, seen_fingerprints = set(), {}
    duplicate_ids, duplicate_content = [], []
    issue_counts = Counter()
    language_counts = Counter()
    source_counts = Counter()

    for index, record in enumerate(records):
        errors = validate_record(record, schema)
        if errors:
            rejected.append({"record_index": index, "record": record, "errors": errors})
            for error in errors:
                issue_counts[error.split(":")[0]] += 1
            continue

        eid = record["example_id"]
        if eid in seen_ids:
            duplicate_ids.append(eid)
            rejected.append({"record_index": index, "record": record, "errors":[f"duplicate example_id: {eid}"]})
            issue_counts["duplicate_example_id"] += 1
            continue
        seen_ids.add(eid)

        fp = record_fingerprint(record)
        if fp in seen_fingerprints:
            original_id = seen_fingerprints[fp]
            duplicate_content.append({"duplicate_id": eid, "matches": original_id})
            rejected.append({"record_index": index, "record": record,
                             "errors":[f"duplicate message/context content matches {original_id}"]})
            issue_counts["duplicate_content"] += 1
            continue
        seen_fingerprints[fp] = eid

        cleaned = json.loads(json.dumps(record, ensure_ascii=False))
        cleaned["normalised"] = {
            "conversation_context": normalise_text(record["conversation_context"]),
            "customer_message": normalise_text(record["customer_message"]),
        }
        cleaned["quality"] = {
            "schema_valid": True,
            "language_valid": True,
            "duplicate": False,
            "message_characters": len(cleaned["normalised"]["customer_message"]),
            "message_sha256": stable_digest(cleaned["normalised"]["customer_message"]),
        }
        accepted.append(cleaned)
        language_counts[record["language"]["code"]] += 1
        source_counts[record["source_type"]] += 1

    CLEAN_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    REPORT_JSON.parent.mkdir(parents=True, exist_ok=True)
    clean_payload = {
        "dataset_name": payload.get("dataset_name", "PACT COD Dataset"),
        "version": payload.get("version", "0.1"),
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "input_file": str(input_path.relative_to(ROOT)) if input_path.is_relative_to(ROOT) else str(input_path),
        "record_count": len(accepted),
        "normalisation_policy": "Unicode NFC; remove zero-width and control characters; collapse whitespace; preserve original raw fields.",
        "records": accepted,
    }
    CLEAN_OUTPUT.write_text(json.dumps(clean_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    REJECTED_OUTPUT.write_text(json.dumps({"rejected_count":len(rejected),"records":rejected},ensure_ascii=False,indent=2),encoding="utf-8")

    report = {
        "dataset_name": payload.get("dataset_name", "PACT COD Dataset"),
        "input_records": len(records),
        "accepted_records": len(accepted),
        "rejected_records": len(rejected),
        "duplicate_content_count": len(duplicate_content),
        "duplicate_ids": duplicate_ids,
        "duplicate_content": duplicate_content,
        "issue_counts": dict(issue_counts),
        "language_counts": dict(language_counts),
        "source_counts": dict(source_counts),
        "schema_validation": "jsonschema Draft 2020-12",
        "normalisation": "NFC; remove zero-width/control chars; collapse whitespace; preserve raw fields",
        "limitations": [
            "Language metadata validation checks declared code/name only; it does not detect language automatically.",
            "A structurally valid record may still have an incorrect intent label or translation.",
            "Synthetic examples are not evidence of merchant performance.",
            "Duplicate detection is exact after conservative normalisation and is not semantic duplicate detection."
        ],
    }
    REPORT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    md = [
        "# PACT Data Quality Report",
        "",
        f"- Input records: **{len(records)}**",
        f"- Accepted records: **{len(accepted)}**",
        f"- Rejected records: **{len(rejected)}**",
        f"- Duplicate content records: **{len(duplicate_content)}**",
        "",
        "## Language counts",
        "",
        "| Language code | Records |",
        "|---|---:|",
    ]
    md += [f"| `{k}` | {v} |" for k,v in sorted(language_counts.items())]
    md += ["", "## Issue counts", ""]
    md += [f"- `{k}`: {v}" for k,v in sorted(issue_counts.items())] or ["- No validation issues detected."]
    md += ["", "## Limitations", ""] + [f"- {x}" for x in report["limitations"]]
    REPORT_MD.write_text("\n".join(md)+"\n", encoding="utf-8")

    print(f"Input records : {len(records)}")
    print(f"Accepted      : {len(accepted)}")
    print(f"Rejected      : {len(rejected)}")
    print(f"Clean output  : {CLEAN_OUTPUT.relative_to(ROOT)}")
    print(f"Quality report: {REPORT_MD.relative_to(ROOT)}")

    if args.strict and (rejected or duplicate_content or duplicate_ids):
        return 2
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
