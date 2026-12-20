# PACT Annotation Guidelines v1

## Independence
Two annotators label every example independently and cannot see each other's labels. Suggested labels are hints only. A third adjudicator resolves disagreements and records a rationale.

## Primary intent
- CONFIRMATION: clear permission to dispatch the order as currently specified.
- CANCELLATION: explicit request to cancel/not receive.
- DEFERRED: decision postponed to a later time.
- MODIFICATION: request to change address, item, variant, quantity or other order detail.
- CONDITIONAL: agrees only if a stated condition is met.
- INFORMATIONAL: asks for information without authorising dispatch.
- UNKNOWN: ambiguous, contradictory, uninterpretable or insufficient context.

Example: “Yes, but change my address” is generally MODIFICATION, with confirmation status recorded separately.

## Dimensions
- confirmation_status: EXPLICIT_YES, EXPLICIT_NO, CONDITIONAL_YES, NOT_CONFIRMED, CONFLICTING, NOT_APPLICABLE.
- cancellation_status: CANCEL_REQUESTED, NO_CANCELLATION, CANCELLATION_UNCLEAR, NOT_APPLICABLE.
- ambiguity_level: NONE, LOW, MEDIUM, HIGH.
- missing_information: select every missing field needed for the requested action.
- contradiction: NONE, WITHIN_MESSAGE, WITH_CONTEXT, CROSS_MESSAGE, POSSIBLE.
- risk_level: LOW, MEDIUM, HIGH. HIGH includes wrong-recipient, conflicting instruction or unsafe dispatch risk.
- human_review_required: true when ambiguous, conflicting, high-risk, language-uncertain or incomplete.
- language_quality: assess naturalness separately from intent. Native speakers should review regional-language examples.
- review_decision: ACCEPT, CHANGE_LABEL, ESCALATE, REJECT_EXAMPLE.

## Adjudication and freeze
Record both annotators' original decisions. Adjudicator sets final labels and rationale. Do not silently overwrite. Every record needs two completed annotations, adjudication, language QA and resolved high-risk issues before freeze. Corrections after freeze require a new version.
