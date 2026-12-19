# PACT — Task 2, Step 2: Data Validation & Cleaning

## Run
```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/validate_and_clean.py
```

Outputs:
- `evaluation/processed/orders_cleaned.json`
- `evaluation/processed/orders_rejected.json`
- `evaluation/results/data_quality_report.json`
- `evaluation/results/data_quality_report.md`

The pipeline preserves original text and adds normalised text separately.
