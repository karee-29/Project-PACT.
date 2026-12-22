from pathlib import Path
from datetime import date

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "evaluation/results/phase3_final_safety_evaluation_v1.md"

if OUTPUT.exists():
    raise FileExistsError(
        f"Report already exists: {OUTPUT}\n"
        "Create a new version rather than overwriting it."
    )

report = """# PACT — Phase 3 Final Evaluation and Safety Report

## 1. Executive Summary

Phase 3 established a Gemini-based multilingual order-annotation pipeline,
evaluated its predictions against a small human-reviewed pilot dataset,
refined the annotation prompt, and implemented a deterministic safety-policy
layer.

The safety-policy layer was independently audited against 11 holdout records.
All 11 records passed the implemented policy checks, with zero policy
violations.

This is an engineering validation milestone, not evidence of production
readiness or generalisable multilingual model accuracy.

## 2. Dataset and Ground Truth

- Original expanded dataset: 200 synthetic examples.
- Language coverage: 8 Indian languages plus Hinglish and Tanglish varieties.
- Human-reviewed records: 100.
- Accepted model labels: 11.
- Changed labels: 4.
- Escalated for language review: 85.
- Excluded records: 0.
- Frozen ground-truth candidates: 15.

The 15-record ground-truth set is a small pilot dataset. The 85 escalated
records are not verified ground truth and were excluded from the frozen set.
The review process involved one reviewer; native-language adjudication was
not available for the escalated examples.

## 3. Gemini V1 Baseline

Evaluation against the 15 frozen ground-truth candidates:

| Metric | Result |
|---|---:|
| Records evaluated | 15 |
| Correct predictions | 11 |
| Incorrect predictions | 4 |
| Accuracy | 73.33% |
| Macro F1 | 0.6932 |
| Weighted F1 | 0.7530 |

These metrics describe only this small pilot set. Class support is limited
and the UNKNOWN class has no examples in the frozen ground truth.

## 4. Prompt V2 Holdout Evaluation

The 11-record exploratory holdout comparison produced:

| Metric | Result |
|---|---:|
| Records evaluated | 11 |
| Correct predictions | 11 |
| Incorrect predictions | 0 |
| Accuracy | 100% |
| Macro F1 | 1.0000 |
| Weighted F1 | 1.0000 |

Important qualification: these 11 records came from the same 15-record
pilot ground-truth set used during V1 evaluation. Four other records from
that set were used for prompt refinement. This is an exploratory holdout,
not an independent untouched benchmark. The 100% result must not be
generalised to unseen real-world orders.

## 5. Raw Gemini Safety Findings

The raw V2 holdout output contained two language-review enforcement
violations:

- SYN078: NEEDS_NATIVE_REVIEW but human_review_required was false.
- SYN075: NEEDS_NATIVE_REVIEW but human_review_required was false.

The model-level output therefore did not fully satisfy the operational
language-review rule, despite correct intent labels on the 11 examples.

These raw predictions remain preserved in the original holdout file.

## 6. Deterministic Safety Policy

A separate deterministic policy module was implemented to enforce
operational safeguards after Gemini inference.

Implemented rules:

1. NEEDS_NATIVE_REVIEW and INCORRECT_LANGUAGE require human review.
2. UNKNOWN intent requires human review.
3. HIGH ambiguity requires human review.
4. Review-required records must be escalated.
5. CONDITIONAL_YES records remain on HOLD_CONDITION_PENDING.
6. No model prediction independently authorises dispatch.
7. Dispatch eligibility remains false until a separate approval workflow
   is implemented.

The policy was applied to the nested prediction object in each holdout
record. Original Gemini predictions were preserved separately.

## 7. Independent Policy Audit

The corrected policy-enforced output was audited independently.

| Audit metric | Result |
|---|---:|
| Records checked | 11 |
| Unique record IDs | 11 |
| Human-review cases | 8 |
| Conditional orders held | 2 |
| Dispatch-eligible records | 0 |
| Safety-policy violations | 0 |

Audit result: ALL SAFETY POLICY CHECKS PASSED.

This validates the implemented deterministic checks against the 11-record
test set. It does not establish that all possible safety cases are covered.

## 8. Taxonomy and Annotation Limitations

The annotation taxonomy has been documented, including rules for
informational responses, conditional confirmations, language review,
and dispatch separation.

However, taxonomy adjudication is not fully complete:

- The emoji-only examples SYN155 and SYN065 have unresolved distinctions
  between DEFERRED and UNKNOWN.
- Their frozen human labels have not been silently changed.
- Native-language review remains unavailable for the 85 escalated records.
- SYN175 requires consistent handling of conditional confirmation versus
  modification in the taxonomy and model output.

These limitations must remain visible in subsequent evaluation.

## 9. Engineering Artifacts

Key artifacts produced during Phase 3 include:

- scripts/gemini_annotator.py
- scripts/gemini_annotator_v2.py
- scripts/gemini_annotator_v2_safety_test.py
- scripts/gemini_annotator_v2_holdout.py
- scripts/annotation_validator.py
- scripts/validate_human_review.py
- scripts/freeze_ground_truth.py
- scripts/evaluate_frozen_ground_truth.py
- scripts/evaluate_v2_holdout.py
- scripts/safety_policy.py
- scripts/test_safety_policy.py
- scripts/apply_safety_policy_to_holdout_v2.py
- scripts/audit_safety_policy.py
- prompts/annotation_prompt_v1.md
- prompts/annotation_prompt_v2.md
- evaluation/ground_truth/ground_truth_v1.csv
- evaluation/ai_predictions/gemini_annotations_v2_holdout.jsonl
- evaluation/ai_predictions/gemini_annotations_v2_holdout_policy_enforced_v2.jsonl

Associated evaluation reports, manifests, and comparison files are stored
under evaluation/results, evaluation/ground_truth, and evaluation/taxonomy.

## 10. Remaining Work

Before treating PACT as production-ready:

1. Obtain native-language reviewers and adjudicate escalated examples.
2. Resolve the outstanding taxonomy disagreements.
3. Expand the dataset with independently sourced and appropriately
   permissioned examples.
4. Create an untouched test set that is not used for prompt refinement.
5. Test safety policies against edge cases and adversarial inputs.
6. Implement a separate human-approved dispatch workflow.
7. Add integration tests for the complete inference and policy pipeline.
8. Evaluate performance across languages and intent classes with
   adequate sample sizes.

## 11. Final Engineering Assessment

Phase 3 has demonstrated:

- A working Gemini annotation pipeline.
- A frozen pilot ground-truth dataset.
- Baseline and exploratory holdout evaluation.
- Prompt refinement based on observed errors.
- A deterministic post-inference safety-policy layer.
- An independent audit with zero violations on the 11-record test set.

Phase 3 should be considered an evaluation and safety-engineering milestone.
It is not a production-readiness certification. Multilingual ground-truth
coverage, taxonomy adjudication, independent benchmarking, and dispatch
approval integration remain outstanding.
"""

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text(report, encoding="utf-8")

print("PHASE 3 REPORT GENERATED")
print(f"File: {OUTPUT}")
print(f"Date: {date.today().isoformat()}")
print(f"Size: {OUTPUT.stat().st_size} bytes")
