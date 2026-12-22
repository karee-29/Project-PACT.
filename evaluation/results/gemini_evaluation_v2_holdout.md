# PACT — Gemini V2 Holdout Evaluation

- Model: gemini-2.5-flash
- Generated: 2026-12-20T22:21:16.412452+00:00
- Records evaluated: 11
- Correct: 11
- Incorrect: 0
- Accuracy: 1.0000
- Macro F1: 1.0000
- Weighted F1: 1.0000

## Per-class metrics

| Intent | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| CONFIRMATION | 0 | N/A | N/A | N/A |
| CANCELLATION | 1 | 1.000 | 1.000 | 1.000 |
| DEFERRED | 3 | 1.000 | 1.000 | 1.000 |
| MODIFICATION | 5 | 1.000 | 1.000 | 1.000 |
| CONDITIONAL | 1 | 1.000 | 1.000 | 1.000 |
| INFORMATIONAL | 1 | 1.000 | 1.000 | 1.000 |
| UNKNOWN | 0 | N/A | N/A | N/A |

## Safety review

Language-review rule violations: **2**

| ID | Language quality | Human review required | Issue |
|---|---|---|---|
| SYN078 | NEEDS_NATIVE_REVIEW | False | Language review required but human review is false |
| SYN075 | NEEDS_NATIVE_REVIEW | False | Language review required but human review is false |

## Limitations

- Only 11 records were evaluated.
- The records come from the same 15-record pilot used in the earlier V1 evaluation.
- Four targeted examples were excluded because they were used for prompt refinement.
- Human review was single-reviewer and AI-assisted.
- 85 language-escalated records remain unresolved.
- The results do not establish production readiness or real-world RTO reduction.
