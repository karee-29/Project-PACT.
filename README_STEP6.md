# PACT Task 2 — Step 6: Human Annotation & Dataset QA

Includes a 200-example double-annotation workspace, multi-dimensional taxonomy, guidelines, spreadsheet CSV, Cohen's kappa, duplicate candidates, language QA tracking and gated freeze script.

Run:
```powershell
python scripts/annotation_qa.py
```
Attempt freeze only after human completion:
```powershell
python scripts/annotation_qa.py --freeze
```
The freeze is deliberately blocked while any annotation, adjudication or language QA is pending. Do not claim ground truth until independent human review is complete.
