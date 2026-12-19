# PACT Evaluation Dataset — Step 1

## Contents
- `raw/orders_raw.json`: 50 synthetic seed examples.
- `raw/real_examples_intake_template.json`: template for approved, anonymised seller examples.
- `schemas/pact-order-example.schema.json`: JSON Schema for each raw record.
- `labels/seed_labels_for_review.json`: provisional synthetic labels; review before formal scoring.
- `processed/`: derived, cleaned data only. Preserve raw data unchanged.
- `results/`: future evaluation outputs.

## Language coverage
English, Hindi, Tamil, Telugu, Kannada, Malayalam, Bengali and Marathi, plus Hinglish and Tanglish code-mixed examples. These are initial coverage examples, not proof of production-level language performance.

## Provenance
The 50 records are synthetic and are not messages from Saurabh or Anti-Ordinary Paper Co. Merchant permission enables the agreed collaboration, but real messages must be separately provided, anonymised and checked against the permission scope before being labelled `real_anonymised`.

## Initial intent taxonomy
- `CONFIRMED`
- `CANCELLED`
- `UNCERTAIN`
- `ORDER_EDIT`
- `CONTEXT_REQUIRED`
- `CONDITIONAL`

Later annotation will separate intent from requested changes, ambiguity, missing information, risk and review requirement. A message may express confirmation and request an edit at the same time.

## Privacy rules
1. Never commit names, phone numbers, full addresses, email addresses or raw order IDs.
2. Do not place identifiable chat exports or screenshots in this repository.
3. Keep real source material in access-controlled storage; commit only approved anonymised examples.
4. Do not infer confirmation from `OK`, emojis or short acknowledgements without conversation context.
5. Preserve original text in `raw`; clean only a derived copy.
6. Keep labels separate from raw inputs.

## Next
Validate schema and records, add approved real examples, review labels, then build the evaluation script and Version 1 baseline.
