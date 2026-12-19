# PACT Annotation Guidelines — v1.0

## Purpose
Create human-reviewed reference labels for COD message understanding. These labels are the reference standard against which model predictions will later be evaluated. Never copy a model prediction into the ground truth without independent human review.

## Current dataset status
The initial queue contains 50 synthetic seed examples. They are practice examples, not real messages from Anti-Ordinary Paper Co. Replace/add real examples only when the merchant has supplied them under the agreed permission scope and they have been anonymised.

## Annotation unit
Annotate one customer message together with its preceding conversation context and order context. Do not label a short reply such as "OK" without the preceding seller prompt.

## Label dimensions

### 1. primary_intent
Choose one:
- `CONFIRMATION`: clear acceptance of the order/dispatch.
- `CANCELLATION`: clear request to cancel or not proceed.
- `DEFERRED`: customer postpones the decision (e.g. "I'll tell you later").
- `MODIFICATION`: customer asks to change an order detail.
- `INFORMATIONAL`: provides information or asks a question without clear confirmation/cancellation.
- `UNKNOWN`: insufficient context or meaning cannot be established.

Use secondary_intents when a message genuinely expresses more than one intent. Example: "Yes, send it, but change my flat number" can be primary `MODIFICATION` with secondary `CONFIRMATION`, or use the project’s adjudicated convention consistently. Recommended convention: primary `MODIFICATION`, secondary `CONFIRMATION`.

### 2. requested_changes
Capture each requested change as a separate object:
- `field`: address, phone, item, quantity, variant, delivery_date, delivery_instruction, other
- `old_value`: known previous value, otherwise null
- `new_value`: requested new value, otherwise null

Do not invent missing values.

### 3. ambiguity
- `is_ambiguous=true` when multiple interpretations remain plausible or context is insufficient.
- `reason` should briefly explain why.
- A clearly deferred response is not automatically ambiguous.

### 4. missing_information
List only information needed to safely process or confirm the order, not every field that happens to be null in the dataset. Options: full_address, postal_code, phone, item_variant, quantity, delivery_preference, confirmation, other.

### 5. contradictions
Mark `present=true` when the customer gives incompatible instructions or contradicts earlier context. Explain the conflicting statements. Do not mark a simple edit as a contradiction if it clearly replaces the old value.

### 6. risk_level
- `LOW`: clear, internally consistent message; no material unresolved issue.
- `MEDIUM`: some uncertainty or a change that needs verification.
- `HIGH`: conflicting instructions, suspected wrong recipient/order, safety/privacy concern, or dispatch could cause material harm/loss.

### 7. dispatch_recommendation
This is a conservative workflow recommendation, not an autonomous dispatch action:
- `ELIGIBLE_FOR_HUMAN_APPROVAL`: intent and required details are clear; a human may approve dispatch.
- `HOLD_FOR_CLARIFICATION`: ask customer for clarification or missing information.
- `CANCEL_ORDER`: cancellation is explicit; follow merchant cancellation workflow.
- `UPDATE_THEN_REVIEW`: apply/verify requested changes before a human reviews.
- `DO_NOT_DISPATCH`: serious contradiction or high-risk issue; block dispatch pending investigation.

Never use `ELIGIBLE_FOR_HUMAN_APPROVAL` to mean automatic dispatch.

### 8. human_review_required
Set true for any change, ambiguity, contradiction, missing required information, medium/high risk, or cancellation requiring merchant workflow. Set false only when the message is clear and the record is complete under the merchant’s agreed policy.

### 9. rationale
Write one or two concise sentences citing the message/context evidence. Do not make assumptions about customer identity, intent, or facts not present.

## Annotation workflow
1. Read context and order details first.
2. Read the exact customer message.
3. Select primary and secondary intent.
4. Extract requested changes.
5. Assess ambiguity, missing information and contradiction independently.
6. Assign risk and conservative workflow recommendation.
7. Set human review flag and rationale.
8. Set metadata status to `annotated`, add annotator ID.
9. A second person reviews independently; set status to `reviewed` and reviewer ID.
10. Resolve disagreements through documented adjudication; set status to `adjudicated`.

## Quality controls
- Do not let the same person silently create and approve all labels.
- Keep annotator and reviewer identities as project team IDs, not personal details.
- Discuss edge cases and update this guideline version when policy changes.
- Report agreement separately for each label dimension. For categorical labels use Cohen's kappa for two annotators (or an appropriate multi-annotator statistic); for multi-label fields report per-label agreement/F1.
- Freeze a holdout set before prompt tuning to reduce leakage.

## Privacy
Never commit names, phone numbers, full addresses, email addresses, raw order IDs, or identifiable chat screenshots. Use synthetic IDs. Keep raw real exports in access-controlled storage and commit only anonymised examples approved for this project.
