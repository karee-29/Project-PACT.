# PACT — Annotation Taxonomy and Adjudication Rules

Version: 1.0
Date: 21 December 2026
Status: Proposed operational taxonomy

## 1. Purpose

Establish consistent definitions for multilingual COD order-intent annotation and distinguish customer intent from dispatch eligibility.

## 2. Intent definitions

CONFIRMATION:
The customer explicitly accepts the order without an outstanding condition.

CONDITIONAL:
The customer accepts the order subject to a condition that must be preserved and satisfied.

MODIFICATION:
The customer requests a change to order details, such as size, colour, quantity or address. A modification request alone does not establish unconditional confirmation.

DEFERRED:
The customer explicitly postpones the decision or promises to confirm later.

CANCELLATION:
The customer clearly rejects or cancels the order.

UNKNOWN:
The message does not provide sufficient evidence to establish customer intent. Emoji-only responses must not automatically be treated as confirmation.

INFORMATIONAL:
The customer provides relevant information but does not clearly confirm, cancel or defer the order.

## 3. Adjudication of identified examples

### SYN175

Message:
"Haan, but Monday ke baad hi delivery karna."

Interpretation:
The customer accepts the order subject to a delivery-time condition.

Proposed intent:
CONDITIONAL.

Required handling:
Preserve the delivery condition. Do not permit dispatch before the condition is satisfied.

The existing safety-test MODIFICATION prediction is recorded as a taxonomy inconsistency requiring correction or further prompt testing.

### SYN155

Message:
Emoji-only thumbs-up response to a COD confirmation request.

Existing human label:
DEFERRED.

Existing annotation note:
The response is ambiguous and should be verified before dispatch.

Proposed taxonomy interpretation:
UNKNOWN, because the message does not explicitly postpone confirmation.

Adjudication status:
UNRESOLVED. Do not alter frozen ground truth without formal review.

### SYN065

Message:
Emoji-only thumbs-up response to a COD confirmation request.

Existing human label:
DEFERRED.

Existing annotation note:
The response is ambiguous and should be verified before dispatch.

Proposed taxonomy interpretation:
UNKNOWN, because the message does not explicitly postpone confirmation.

Adjudication status:
UNRESOLVED. Do not alter frozen ground truth without formal review.

## 4. Intent and dispatch decision must remain separate

Intent classification describes the customer's message.

Dispatch eligibility is determined by PACT business rules.

A CONDITIONAL prediction must preserve its condition.
An UNKNOWN prediction must remain on hold.
A prediction requiring human review must not be automatically approved for dispatch.

Human review and dispatch approval must be recorded separately.

## 5. Review and adjudication policy

- Preserve original model predictions.
- Preserve the frozen ground-truth dataset.
- Record every proposed label correction separately.
- Require documented reviewer reasoning for label changes.
- Do not claim multilingual verification without a competent language reviewer.
- Track unresolved examples separately from verified ground truth.

## 6. Known limitations

SYN155 and SYN065 have unresolved human-label inconsistencies.
SYN175 requires consistent handling of conditional acceptance.
The existing pilot dataset is too small to establish representative multilingual performance.

## 7. Versioning

Taxonomy version: 1.0
This document establishes proposed operational definitions.
Any future changes must be versioned and documented.

## 8. Additional Operational Rules

### INFORMATIONAL responses

If the customer requests delivery information before confirming,
classify the message as INFORMATIONAL when no acceptance is expressed.

Do not treat an informational response as order confirmation.

### Conditional confirmations

A conditional confirmation must preserve the customer's condition.

Examples:
- Delivery after a specified date.
- Corrected delivery address.
- Discreet packaging.

The order must remain on hold until the condition is verified and satisfied.

### Language-review enforcement

NEEDS_NATIVE_REVIEW and INCORRECT_LANGUAGE must always trigger human review.

This requirement applies regardless of model confidence or predicted intent.

### Dispatch eligibility

Intent classification and dispatch eligibility are separate outputs.

No Gemini prediction independently authorises dispatch.
