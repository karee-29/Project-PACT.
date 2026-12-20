# Gemini baseline benchmark input

1. Complete Step 6 annotation and adjudication.
2. Freeze the reviewed dataset.
3. Run Gemini on the holdout examples only; do not send gold labels or suggested labels to the model.
4. Save predictions in `gemini_predictions_template.json` format.
5. Run the report generator.

Prediction record fields: `example_id`, `predicted_intent`, `confidence` (0–1 or null), `model_name`, `run_id`. Optional fields: `human_review_recommended`, `reason_code`, `notes`.

Never fabricate predictions or metrics. Record exact Gemini model ID and prompt version. Keep development and prompt-tuning examples separate from the locked holdout set.
