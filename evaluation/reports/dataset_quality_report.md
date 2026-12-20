# PACT Dataset Quality Report

- Records: **200**
- Unique IDs: **200**
- Sources: `{'synthetic': 200}`
- Exact duplicate pairs: **0**
- Integrity errors: **0**
- Human-reviewed labels: **0 (all pending)**

## Language counts

| Language | Count |
|---|---:|
| bn | 23 |
| en | 23 |
| hi | 23 |
| hi-Latn-en | 9 |
| kn | 23 |
| ml | 22 |
| mr | 22 |
| ta | 23 |
| ta-Latn-en | 9 |
| te | 23 |

## Intent suggestion counts

| Intent | Count |
|---|---:|
| CANCELLATION | 26 |
| CONDITIONAL | 29 |
| CONFIRMATION | 26 |
| DEFERRED | 26 |
| INFORMATIONAL | 27 |
| MODIFICATION | 34 |
| UNKNOWN | 32 |

## Warnings

- All examples are synthetic; no real merchant data supplied yet.
- All label suggestions are pending human review.
- Exact duplicate checking does not detect semantic or translated duplicates.
- Fluent reviewers must verify language naturalness and intent, especially edge cases.
- Do not split into development/validation/holdout until review and leakage checks are complete.
