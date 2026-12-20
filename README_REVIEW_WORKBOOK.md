# PACT Step 6 — Human review workbook

Copy `scripts/build_human_review_workbook.py` into the existing Project PACT `scripts/` folder.

Run from the Project PACT root:

```powershell
python scripts/build_human_review_workbook.py
```

It joins:
- `evaluation/raw/orders_expanded_v0.3.json`
- `evaluation/ai_predictions/gemini_annotations_v1.jsonl`
- `evaluation/ai_predictions/review_queue_v1.csv`

It creates:
- `evaluation/review_workbooks/human_review_workbook_v1.csv` — all flagged records, prioritised.
- `evaluation/review_workbooks/unflagged_random_spot_check_v1.csv` — a deterministic random sample of 20 unflagged records.

Review flagged high-risk, contradictory and low-confidence examples first. For regional-language examples you cannot confidently interpret, record `language_understood=NO` and leave the final intent unresolved; do not guess. A model-generated label is not ground truth.

Suggested human decision values:
- ACCEPT_MODEL_LABEL
- CHANGE_LABEL
- ESCALATE_LANGUAGE
- EXCLUDE_FROM_EVALUATION

For a record you review, set `human_review_status=COMPLETED`, fill `human_decision`, and enter `human_final_intent` only if you can justify it. For language-unverified examples, use `ESCALATE_LANGUAGE` and do not approve the intent as human-verified.

The random spot check is a quality safeguard for apparently unflagged cases; it is not a second independent annotator.
