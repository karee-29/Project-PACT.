\# PACT — Phase 3 Technical Handover



\*\*Project:\*\* PACT — AI-powered COD Order Intelligence System  

\*\*Phase:\*\* Phase 3 — AI Annotation, Evaluation and Safety  

\*\*Handover date:\*\* 22 December 2026  

\*\*Status:\*\* Engineering implementation and regression validation completed  

\*\*Production status:\*\* Not production-ready



\## 1. Phase Overview



Phase 3 focused on building and evaluating the AI-based order-intent annotation pipeline for PACT.



The objective was to analyse customer responses to Cash on Delivery (COD) orders, identify their intent, evaluate model predictions against a manually reviewed pilot dataset, and introduce deterministic safety controls.



The system uses Gemini 2.5 Flash for language-based annotation and a separate Python safety-policy layer for operational safeguards.



\## 2. Dataset and Ground Truth



The dataset contains 200 synthetic order-message examples covering eight Indian languages and mixed-language varieties, including Hinglish and Tanglish.



Dataset characteristics:



\- Total synthetic examples: 200

\- Manually reviewed records: 100

\- Accepted model labels: 11

\- Changed model labels: 4

\- Escalated for language review: 85

\- Excluded records: 0

\- Frozen ground-truth pilot: 15 records



The 85 escalated examples have not been independently verified by native-language reviewers. The 15-record ground-truth set is a limited pilot, not a comprehensive benchmark.



\## 3. Annotation Pipeline



The Gemini annotation workflow uses:



\- `scripts/gemini\_annotator.py`

\- `scripts/gemini\_annotator\_v2.py`

\- `scripts/annotation\_validator.py`

\- `prompts/annotation\_prompt\_v1.md`

\- `prompts/annotation\_prompt\_v2.md`



Important output files:



\- `evaluation/ai\_predictions/gemini\_annotations\_v1.jsonl`

\- `evaluation/ai\_predictions/gemini\_annotations\_v2\_test.jsonl`

\- `evaluation/ai\_predictions/gemini\_annotations\_v2\_holdout.jsonl`



The raw model predictions are retained separately from policy-enforced predictions.



\## 4. Intent Taxonomy



| Intent | Meaning |

|---|---|

| CONFIRMATION | Explicit acceptance without an outstanding condition |

| CONDITIONAL | Acceptance subject to a condition |

| MODIFICATION | Request to change order details |

| DEFERRED | Decision postponed or confirmation promised later |

| CANCELLATION | Clear rejection or cancellation |

| UNKNOWN | Insufficient evidence to establish intent |

| INFORMATIONAL | Relevant information without confirmation or cancellation |



The taxonomy is documented in `evaluation/taxonomy/annotation\_taxonomy\_adjudication\_v1.md`.



Some taxonomy disagreements remain unresolved. The document records proposed interpretations and operational rules; it is not complete independent adjudication.



\## 5. Evaluation Results



\### V1 baseline



| Metric | Result |

|---|---:|

| Evaluated records | 15 |

| Correct predictions | 11 |

| Incorrect predictions | 4 |

| Accuracy | 73.33% |

| Macro F1 | 0.6932 |

| Weighted F1 | 0.7530 |



The four misclassified examples were SYN196, SYN175, SYN155 and SYN065.



\### V2 exploratory holdout



| Metric | Result |

|---|---:|

| Evaluated records | 11 |

| Correct predictions | 11 |

| Accuracy | 100% |

| Macro F1 | 1.0000 |

| Weighted F1 | 1.0000 |



This is an exploratory result from the same 15-record pilot used during V1. Four examples were used for prompt refinement. It is not an independent or untouched benchmark and does not establish general model accuracy.



Raw V2 predictions also contained two language-review safety violations.



Detailed reports:



\- `evaluation/results/gemini\_evaluation\_v1.md`

\- `evaluation/results/gemini\_evaluation\_v2\_holdout.md`

\- `evaluation/results/phase3\_final\_safety\_evaluation\_v1.md`



\## 6. Deterministic Safety Policy



The project implements a deterministic post-LLM policy in `scripts/safety\_policy.py`.



Its key controls include:



1\. Predictions marked NEEDS\_NATIVE\_REVIEW or INCORRECT\_LANGUAGE require human review.

2\. UNKNOWN intent requires human review.

3\. HIGH ambiguity requires human review.

4\. CONDITIONAL\_YES responses remain on hold until their conditions are verified.

5\. Model predictions cannot independently authorise dispatch.

6\. Every prediction remains subject to separate human approval.



\### Policy-enforced holdout results



| Check | Result |

|---|---:|

| Records processed | 11 |

| Records requiring human review | 8 |

| Conditional orders held | 2 |

| Dispatch-eligible records | 0 |

| Policy violations found by audit | 0 |



The final policy-enforced output is:



`evaluation/ai\_predictions/gemini\_annotations\_v2\_holdout\_policy\_enforced\_v2.jsonl`



The raw Gemini predictions remain preserved separately.



\## 7. Reproducibility and Validation



| Validation | Result |

|---|---|

| Safety-policy unit tests | Passed |

| Safety-policy audit | Passed |

| Artifact manifest verification | 23/23 verified |

| Final Phase 3 regression | 13/13 passed |



Run these commands from the project root:



```powershell

python scripts/test\_safety\_policy.py

python scripts/audit\_safety\_policy.py

python scripts/verify\_phase3\_manifest\_v2.py

python scripts/final\_phase3\_regression\_check.py

