import json
import csv
from pathlib import Path
from datetime import datetime, timezone

import pandas as pd

GOLD_FILE = Path("evaluation/ground_truth/ground_truth_v1.csv")
OUTPUT_DIR = Path("evaluation/results")

CLASSES = [
    "CONFIRMATION",
    "CANCELLATION",
    "DEFERRED",
    "MODIFICATION",
    "CONDITIONAL",
    "INFORMATIONAL",
    "UNKNOWN"
]


def calculate_metrics(y_true, y_pred):
    total = len(y_true)

    if total == 0:
        raise ValueError("No records available for evaluation.")

    correct = sum(a == b for a, b in zip(y_true, y_pred))
    per_class = {}

    for label in CLASSES:
        tp = sum(a == label and b == label for a, b in zip(y_true, y_pred))
        fp = sum(a != label and b == label for a, b in zip(y_true, y_pred))
        fn = sum(a == label and b != label for a, b in zip(y_true, y_pred))
        support = sum(a == label for a in y_true)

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

    supported = [
        values for values in per_class.values()
        if values["support"] > 0
    ]

    if not supported:
        raise ValueError("No supported classes found in ground-truth labels.")

    macro_precision = sum(x["precision"] for x in supported) / len(supported)
    macro_recall = sum(x["recall"] for x in supported) / len(supported)
    macro_f1 = sum(x["f1"] for x in supported) / len(supported)

    weighted_f1 = sum(
        x["f1"] * x["support"] for x in supported
    ) / total

    return {
        "support": total,
        "correct_predictions": correct,
        "incorrect_predictions": total - correct,
        "accuracy": correct / total,
        "macro_precision": macro_precision,
        "macro_recall": macro_recall,
        "macro_f1": macro_f1,
        "weighted_f1": weighted_f1,
        "macro_average_classes": len(supported),
        "per_class": per_class
    }


def main():
    if not GOLD_FILE.exists():
        raise FileNotFoundError(f"Ground-truth file not found: {GOLD_FILE}")

    df = pd.read_csv(GOLD_FILE, encoding="utf-8-sig").fillna("")

    required = [
        "example_id",
        "predicted_intent",
        "human_final_intent",
        "human_decision"
    ]

    missing_columns = [c for c in required if c not in df.columns]

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    if df["example_id"].duplicated().any():
        raise ValueError("Duplicate example IDs found.")

    allowed_decisions = {"ACCEPT_MODEL_LABEL", "CHANGE_LABEL"}

    invalid_decisions = sorted(
        set(df["human_decision"]) - allowed_decisions
    )

    if invalid_decisions:
        raise ValueError(
            f"Unexpected review decisions in frozen dataset: {invalid_decisions}"
        )

    invalid_predictions = sorted(
        set(df["predicted_intent"]) - set(CLASSES)
    )
    invalid_gold = sorted(
        set(df["human_final_intent"]) - set(CLASSES)
    )

    if invalid_predictions or invalid_gold:
        raise ValueError(
            f"Invalid labels. Predictions: {invalid_predictions}; "
            f"Human labels: {invalid_gold}"
        )

    y_true = df["human_final_intent"].tolist()
    y_pred = df["predicted_intent"].tolist()

    overall = calculate_metrics(y_true, y_pred)

    confusion = {
        gold: {pred: 0 for pred in CLASSES}
        for gold in CLASSES
    }

    for gold, pred in zip(y_true, y_pred):
        confusion[gold][pred] += 1

    mistakes = []

    for _, row in df.iterrows():
        if row["human_final_intent"] != row["predicted_intent"]:
            mistakes.append({
                "example_id": row["example_id"],
                "language_code": row.get("language_code", ""),
                "predicted_intent": row["predicted_intent"],
                "human_final_intent": row["human_final_intent"],
                "human_decision": row["human_decision"],
                "human_notes": row.get("human_notes", "")
            })

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    report = {
        "project": "PACT",
        "evaluation_version": "v1",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "dataset": str(GOLD_FILE),
        "evaluation_method": "Gemini predictions compared against frozen human-reviewed labels",
        "reviewer_count": 1,
        "evaluated_records": len(df),
        "overall": overall,
        "confusion_matrix": confusion,
        "misclassified_examples": mistakes,
        "limitations": [
            f"Only {len(df)} manually reviewed records were evaluated.",
            "The dataset is a small pilot sample and is not representative.",
            "85 language-escalated records were excluded.",
            "The review process used one reviewer, without independent double annotation.",
            "UNKNOWN has no examples in this evaluation dataset." if overall["per_class"]["UNKNOWN"]["support"] == 0 else "UNKNOWN examples are included in this evaluation dataset.",
            "Metrics do not establish production readiness or real-world RTO reduction."
        ]
    }

    json_path = OUTPUT_DIR / "gemini_evaluation_v1.json"
    md_path = OUTPUT_DIR / "gemini_evaluation_v1.md"
    csv_path = OUTPUT_DIR / "misclassified_examples_v1.csv"

    json_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
        fields = [
            "example_id",
            "language_code",
            "predicted_intent",
            "human_final_intent",
            "human_decision",
            "human_notes"
        ]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(mistakes)

    lines = [
        "# PACT — Gemini Model Evaluation Report",
        "",
        f"- Generated: {report['generated_at']}",
        f"- Dataset: `{GOLD_FILE}`",
        f"- Evaluated records: **{len(df)}**",
        f"- Correct predictions: **{overall['correct_predictions']}**",
        f"- Incorrect predictions: **{overall['incorrect_predictions']}**",
        "",
        "## Overall metrics",
        "",
        f"- Accuracy: {overall['accuracy']:.4f}",
        f"- Macro precision: {overall['macro_precision']:.4f}",
        f"- Macro recall: {overall['macro_recall']:.4f}",
        f"- Macro F1: {overall['macro_f1']:.4f}",
        f"- Weighted F1: {overall['weighted_f1']:.4f}",
        "",
        "Macro averages include only classes with at least one human-labelled example.",
        "",
        "## Per-intent metrics",
        "",
        "| Intent | Support | Precision | Recall | F1 |",
        "|---|---:|---:|---:|---:|"
    ]

    for label, values in overall["per_class"].items():
        def fmt(value):
            return "N/A" if value is None else f"{value:.3f}"

        lines.append(
            f"| {label} | {values['support']} | "
            f"{fmt(values['precision'])} | "
            f"{fmt(values['recall'])} | {fmt(values['f1'])} |"
        )

    lines += [
        "",
        "## Confusion matrix",
        "",
        "Rows = human-final intent; columns = Gemini predicted intent.",
        "",
        "| Human / Gemini | " + " | ".join(CLASSES) + " |",
        "|" + "---|" * (len(CLASSES) + 1)
    ]

    for gold in CLASSES:
        values = " | ".join(str(confusion[gold][pred]) for pred in CLASSES)
        lines.append(f"| {gold} | {values} |")

    lines += [
        "",
        "## Misclassified records",
        "",
        "| ID | Gemini prediction | Human-final intent |",
        "|---|---|---|"
    ]

    for item in mistakes:
        lines.append(
            f"| {item['example_id']} | {item['predicted_intent']} | "
            f"{item['human_final_intent']} |"
        )

    lines += [
        "",
        "## Limitations",
        ""
    ]

    lines.extend(f"- {x}" for x in report["limitations"])

    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("\n========== PACT EVALUATION COMPLETE ==========")
    print("Evaluated records:", len(df))
    print("Correct predictions:", overall["correct_predictions"])
    print("Incorrect predictions:", overall["incorrect_predictions"])
    print("Accuracy:", round(overall["accuracy"], 4))
    print("Macro F1:", round(overall["macro_f1"], 4))
    print("Weighted F1:", round(overall["weighted_f1"], 4))
    print("\nMisclassified records:")

    for item in mistakes:
        print(
            item["example_id"],
            "| Gemini:", item["predicted_intent"],
            "| Human:", item["human_final_intent"]
        )

    print("\nGenerated files:")
    print(json_path)
    print(md_path)
    print(csv_path)


if __name__ == "__main__":
    main()