# PACT Step 6 — Gemini-assisted annotation engine

## What this package does
- Reads the existing `evaluation/raw/orders_expanded_v0.3.json` (200 examples).
- Calls Gemini using the `google-genai` SDK.
- Saves provisional predictions as JSONL, separately from human-reviewed labels.
- Resumes automatically by skipping example IDs already saved.
- Retries transient 429/5xx/503 errors with exponential backoff.
- Validates predictions and creates a prioritised CSV review queue.

## Install
From the Project PACT root, with `.venv` activated:

```powershell
python -m pip install --upgrade google-genai python-dotenv
```

Add to project-root `.env` (keep the actual key private):

```env
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=your_working_model_id
```

Do not commit `.env`. Ensure `.gitignore` contains:

```gitignore
.env
.venv/
__pycache__/
*.pyc
```

## First test: five examples
Copy `scripts/`, `prompts/`, and the `evaluation/ai_predictions/` and `evaluation/reports/` folders into the existing Project PACT root. Do not replace the existing raw dataset.

```powershell
python scripts/gemini_annotator.py --limit 5
```

Output:
`evaluation/ai_predictions/gemini_annotations_v1.jsonl`

Then validate:

```powershell
python scripts/annotation_validator.py
```

Output:
- `evaluation/ai_predictions/review_queue_v1.csv`
- `evaluation/reports/gemini_annotation_validation_v1.json`

## Continue to all 200
After inspecting the first five results:

```powershell
python scripts/gemini_annotator.py --limit 200
```

The script skips IDs already in the JSONL file and adds the remaining examples. If a request fails, successful previous rows remain saved; rerun the same command to resume.

To start over from scratch, back up the output first, then:

```powershell
python scripts/gemini_annotator.py --limit 5 --overwrite
```

`--overwrite` deletes the existing prediction JSONL before running. Use it carefully.

## Important research integrity notes
- Gemini outputs are provisional AI annotations, not gold labels.
- Model confidence is self-reported and not calibrated.
- Do not evaluate Gemini against its own labels as if they were independent ground truth.
- Review all flagged examples and a random sample of apparently clear examples.
- With no native-language reviewers, regional-language naturalness is not validated. Keep those records flagged/excluded where meaning cannot be confidently interpreted.
- This script does not write to or overwrite the human annotation workspace.
- This is a prototype annotation pipeline, not proof of RTO reduction.
