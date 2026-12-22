# PACT — V2 Safety Regression Analysis

Date: 21 December 2026
Model: Gemini 2.5 Flash
Prompt: annotation_prompt_v2

## 1. Objective

Compare the original V2 targeted regression test with the second V2 safety test after adding language-review, dispatch-safety, conditional-order and output-consistency rules.

## 2. Test scope

Four previously identified examples were tested:
SYN196, SYN175, SYN155 and SYN065.

This is a targeted regression test, not an independent benchmark or production validation.

## 3. Results

| Example | Original V2 intent | Safety-test intent | Original risk | Safety-test risk | Safety-test human review |
|---|---|---|---|---|---|
| SYN196 | CONFIRMATION | CONFIRMATION | LOW | LOW | TRUE |
| SYN175 | CONDITIONAL | MODIFICATION | LOW | LOW | FALSE |
| SYN155 | UNKNOWN | UNKNOWN | MEDIUM | HIGH | TRUE |
| SYN065 | UNKNOWN | UNKNOWN | HIGH | HIGH | TRUE |

## 4. Findings

### SYN196 — Human-review enforcement improved

The safety test changed human_review_required from FALSE to TRUE.
The prediction also retained NEEDS_NATIVE_REVIEW and ESCALATE.

However, risk_level remained LOW. This should be reviewed because the example contains a third-party refusal and requires human verification before dispatch.

### SYN175 — Conditional-order classification inconsistency

The original V2 classified the message as CONDITIONAL.
The safety test classified it as MODIFICATION while retaining CONDITIONAL_YES.

The rationale preserved the requested delivery condition: delivery only after Monday.

The model must not treat this as unconditional dispatch approval. PACT must enforce the delivery condition through deterministic business logic.

### SYN155 — More conservative handling

The prediction remained UNKNOWN. Risk increased from MEDIUM to HIGH, and human review remained required.

### SYN065 — Consistent conservative handling

The prediction remained UNKNOWN with HIGH risk and mandatory human review.

## 5. Overall assessment

The safety test improved review enforcement for SYN196 and increased the risk level for SYN155.

Two issues remain:
1. SYN196 still has LOW risk despite requiring human review.
2. SYN175 has inconsistent primary intent and confirmation status.

The four-record test does not establish general model accuracy or production safety.

## 6. Limitations

- Only four targeted examples were included.
- The examples were selected because they exposed earlier model errors.
- They are not an independent holdout set.
- The ground-truth dataset contains only 15 pilot verified candidates.
- 85 reviewed records remain escalated for language review.
- Emoji-only annotation labels require taxonomy adjudication.

## 7. Next actions

1. Review the annotation taxonomy.
2. Define conditional confirmation and dispatch-hold behaviour.
3. Run broader validation on records not used for prompt refinement.
4. Freeze a versioned prompt only after reviewing validation results.

## 8. Output

Comparison CSV:
evaluation/results/v2_safety_regression_comparison.csv

Original V2 predictions:
evaluation/ai_predictions/gemini_annotations_v2_test.jsonl

Safety-test predictions:
evaluation/ai_predictions/gemini_annotations_v2_safety_test.jsonl
