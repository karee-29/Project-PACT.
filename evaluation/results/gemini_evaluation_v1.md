# PACT — Gemini Model Evaluation Report

- Generated: 2026-12-20T21:30:20.531911+00:00
- Dataset: `evaluation\ground_truth\ground_truth_v1.csv`
- Evaluated records: **15**
- Correct predictions: **11**
- Incorrect predictions: **4**

## Overall metrics

- Accuracy: 0.7333
- Macro precision: 0.7222
- Macro recall: 0.6833
- Macro F1: 0.6932
- Weighted F1: 0.7530

Macro averages include only classes with at least one human-labelled example.

## Per-intent metrics

| Intent | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| CONFIRMATION | 1 | 0.000 | 0.000 | 0.000 |
| CANCELLATION | 1 | 1.000 | 1.000 | 1.000 |
| DEFERRED | 5 | 1.000 | 0.600 | 0.750 |
| MODIFICATION | 5 | 0.833 | 1.000 | 0.909 |
| CONDITIONAL | 2 | 0.500 | 0.500 | 0.500 |
| INFORMATIONAL | 1 | 1.000 | 1.000 | 1.000 |
| UNKNOWN | 0 | N/A | N/A | N/A |

## Confusion matrix

Rows = human-final intent; columns = Gemini predicted intent.

| Human / Gemini | CONFIRMATION | CANCELLATION | DEFERRED | MODIFICATION | CONDITIONAL | INFORMATIONAL | UNKNOWN |
|---|---|---|---|---|---|---|---|
| CONFIRMATION | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| CANCELLATION | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| DEFERRED | 2 | 0 | 3 | 0 | 0 | 0 | 0 |
| MODIFICATION | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| CONDITIONAL | 0 | 0 | 0 | 1 | 1 | 0 | 0 |
| INFORMATIONAL | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| UNKNOWN | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Misclassified records

| ID | Gemini prediction | Human-final intent |
|---|---|---|
| SYN196 | CONDITIONAL | CONFIRMATION |
| SYN175 | MODIFICATION | CONDITIONAL |
| SYN155 | CONFIRMATION | DEFERRED |
| SYN065 | CONFIRMATION | DEFERRED |

## Limitations

- Only 15 manually reviewed records were evaluated.
- The dataset is a small pilot sample and is not representative.
- 85 language-escalated records were excluded.
- The review process used one reviewer, without independent double annotation.
- UNKNOWN has no examples in this evaluation dataset.
- Metrics do not establish production readiness or real-world RTO reduction.
