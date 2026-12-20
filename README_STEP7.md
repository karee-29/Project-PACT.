# PACT Task 2 — Step 7: Evaluation Reporting

This step creates a reproducible reporting pipeline for Gemini baseline evaluation:
- adjudicated gold-label loader
- Gemini prediction ingestion
- accuracy, macro precision/recall/F1 and per-class metrics
- confusion matrix
- language-wise metrics
- confidence buckets
- misclassified-example export
- JSON and Markdown reports

## Prerequisite
Step 6 must produce a genuinely adjudicated, frozen dataset. The report generator intentionally scores only records with adjudication status `ADJUDICATED` and a final primary intent. If Step 6 is not complete, the gold set will be empty and meaningful metrics cannot be generated.

## Run
```powershell
python scripts/generate_evaluation_report.py --gold evaluation/frozen/annotation_workspace_v1.json --predictions evaluation/benchmark/gemini_predictions_template.json
```
The template starts with an empty `records` list. Populate it with actual Gemini outputs. Never use invented model predictions.

## Outputs
- `evaluation/reports/gemini_baseline/evaluation_report.json`
- `evaluation/reports/gemini_baseline/evaluation_report.md`
- `evaluation/reports/gemini_baseline/misclassified_examples.csv`

This measures dataset classification performance only. It does not prove a reduction in return-to-origin (RTO); that requires a real merchant pilot and operational outcome data.
