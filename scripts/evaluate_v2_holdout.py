import json
import csv
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]

GOLD_FILE = ROOT / "evaluation/ground_truth/ground_truth_v1.csv"
PREDICTION_FILE = ROOT / "evaluation/ai_predictions/gemini_annotations_v2_holdout.jsonl"
OUTPUT_DIR = ROOT / "evaluation/results"

OUTPUT_JSON = OUTPUT_DIR / "gemini_evaluation_v2_holdout.json"
OUTPUT_MD = OUTPUT_DIR / "gemini_evaluation_v2_holdout.md"
OUTPUT_ERRORS = OUTPUT_DIR / "gemini_v2_holdout_misclassified.csv"

CLASSES = [
    "CONFIRMATION", "CANCELLATION", "DEFERRED",
    "MODIFICATION", "CONDITIONAL", "INFORMATIONAL", "UNKNOWN"
]


def calculate_metrics(actual, predicted):
    total = len(actual)
    correct = sum(a == p for a, p in zip(actual, predicted))
    per_class = {}

    for label in CLASSES:
        tp = sum(a == label and p == label for a, p in zip(actual, predicted))
        fp = sum(a != label and p == label for a, p in zip(actual, predicted))
        fn = sum(a == label and p != label for a, p in zip(actual, predicted))
        support = sum(a == label for a in actual)

        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = (
            2 * precision * recall / (precision + recall)
            if precision + recall else 0.0
        )

        per_class[label] = {
            "support": support,
            "precision": precision if support or fp else None,
            "recall": recall if support else None,
            "f1": f1 if support or fp else None
        }

    supported = [v for v in per_class.values() if v["support"] > 0]

    macro_f1 = sum(v["f1"] for v in supported) / len(supported)
    weighted_f1 = sum(
        v["f1"] * v["support"] for v in supported
    ) / total

    return {
        "support": total,
        "correct": correct,
        "incorrect": total - correct,
        "accuracy": correct / total,
        "macro_f1": macro_f1,
        "weighted_f1": weighted_f1,
        "per_class": per_class
    }


def main():
    if not GOLD_FILE.exists() or not PREDICTION_FILE.exists():
        raise FileNotFoundError("Ground truth or holdout prediction file is missing.")

    if any(path.exists() for path in [OUTPUT_JSON, OUTPUT_MD, OUTPUT_ERRORS]):
        raise FileExistsError(
            "An evaluation output already exists. Do not overwrite it."
        )

    with GOLD_FILE.open(encoding="utf-8-sig", newline="") as f:
        gold_rows = list(csv.DictReader(f))

    with PREDICTION_FILE.open(encoding="utf-8") as f:
        predictions = [json.loads(line) for line in f if line.strip()]

    gold_by_id = {row["example_id"]: row for row in gold_rows}
    prediction_ids = [row["example_id"] for row in predictions]

    if len(prediction_ids) != len(set(prediction_ids)):
        raise ValueError("Duplicate prediction IDs found.")

    if set(prediction_ids) != set(gold_by_id).intersection(prediction_ids):
        raise ValueError("Some prediction IDs are missing from ground truth.")

    if len(predictions) != 11:
        raise ValueError(f"Expected 11 holdout predictions, found {len(predictions)}.")

    actual = []
    predicted = []
    errors = []
    safety_violations = []

    for row in predictions:
        example_id = row["example_id"]
        if example_id not in gold_by_id:
            raise ValueError(f"Ground-truth record missing: {example_id}")

        human_intent = gold_by_id[example_id]["human_final_intent"]
        model_intent = row["prediction"]["primary_intent"]
        p = row["prediction"]

        if human_intent not in CLASSES or model_intent not in CLASSES:
            raise ValueError(f"Invalid intent label in {example_id}")

        actual.append(human_intent)
        predicted.append(model_intent)

        if human_intent != model_intent:
            errors.append({
                "example_id": example_id,
                "human_intent": human_intent,
                "model_intent": model_intent,
                "confidence": p.get("confidence")
            })

        if (
            p.get("language_quality") in
            ["NEEDS_NATIVE_REVIEW", "INCORRECT_LANGUAGE"]
            and p.get("human_review_required") is not True
        ):
            safety_violations.append({
                "example_id": example_id,
                "language_quality": p.get("language_quality"),
                "human_review_required": p.get("human_review_required"),
                "issue": "Language review required but human review is false"
            })

    metrics = calculate_metrics(actual, predicted)

    confusion = {
        gold: {pred: 0 for pred in CLASSES}
        for gold in CLASSES
    }

    for gold, pred in zip(actual, predicted):
        confusion[gold][pred] += 1

    report = {
        "project": "PACT",
        "evaluation_version": "v2_holdout",
        "prompt_version": "annotation_prompt_v2_safety_candidate",
        "model": predictions[0].get("model_name"),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "evaluation_scope": "11-record exploratory holdout from the 15-record pilot ground-truth set",
        "overall": metrics,
        "confusion_matrix": confusion,
        "safety_review": {
            "language_review_violations": len(safety_violations),
            "violations": safety_violations
        },
        "limitations": [
            "Only 11 records were evaluated.",
            "The records come from the same 15-record pilot used in the earlier V1 evaluation.",
            "Four targeted examples were excluded because they were used for prompt refinement.",
            "Human review was single-reviewer and AI-assisted.",
            "85 language-escalated records remain unresolved.",
            "The results do not establish production readiness or real-world RTO reduction."
        ]
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_JSON.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    lines = [
        "# PACT — Gemini V2 Holdout Evaluation",
        "",
        f"- Model: {report['model']}",
        f"- Generated: {report['generated_at']}",
        f"- Records evaluated: {metrics['support']}",
        f"- Correct: {metrics['correct']}",
        f"- Incorrect: {metrics['incorrect']}",
        f"- Accuracy: {metrics['accuracy']:.4f}",
        f"- Macro F1: {metrics['macro_f1']:.4f}",
        f"- Weighted F1: {metrics['weighted_f1']:.4f}",
        "",
        "## Per-class metrics",
        "",
        "| Intent | Support | Precision | Recall | F1 |",
        "|---|---:|---:|---:|---:|"
    ]

    for label, values in metrics["per_class"].items():
        def fmt(value):
            return "N/A" if value is None else f"{value:.3f}"

        lines.append(
            f"| {label} | {values['support']} | "
            f"{fmt(values['precision'])} | "
            f"{fmt(values['recall'])} | {fmt(values['f1'])} |"
        )

    lines += [
        "",
        "## Safety review",
        "",
        f"Language-review rule violations: **{len(safety_violations)}**",
        "",
        "| ID | Language quality | Human review required | Issue |",
        "|---|---|---|---|"
    ]

    for item in safety_violations:
        lines.append(
            f"| {item['example_id']} | {item['language_quality']} | "
            f"{item['human_review_required']} | {item['issue']} |"
        )

    lines += ["", "## Limitations", ""]
    lines.extend(f"- {item}" for item in report["limitations"])

    OUTPUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")

    with OUTPUT_ERRORS.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["example_id", "human_intent", "model_intent", "confidence"]
        )
        writer.writeheader()
        writer.writerows(errors)

    print("\n========== V2 HOLDOUT EVALUATION COMPLETE ==========")
    print("Records:", metrics["support"])
    print("Correct:", metrics["correct"])
    print("Incorrect:", metrics["incorrect"])
    print("Accuracy:", round(metrics["accuracy"], 4))
    print("Macro F1:", round(metrics["macro_f1"], 4))
    print("Weighted F1:", round(metrics["weighted_f1"], 4))
    print("Language-review safety violations:", len(safety_violations))
    print("\nGenerated:")
    print(OUTPUT_JSON)
    print(OUTPUT_MD)
    print(OUTPUT_ERRORS)


if __name__ == "__main__":
    main()
