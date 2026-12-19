# Risks, Safety & Operational Constraints

## Safety Rules
- **No automatic dispatch:** PACT only recommends; Saurabh or the operations lead clicks final approval.
- **No silent cancellations:** Cancel requests always require human confirmation so genuine gift/festival orders are not lost.
- **No silent address overwrites:** Old and new address/landmark values are always shown side-by-side.
- **Low-confidence flagging:** Ambiguous replies (emojis, "will confirm by evening", vague changes) are routed to `Needs Review / Hold`.

## Privacy & Security
- Customer phone numbers, recipient addresses, and gift notes remain isolated inside authenticated (JWT) merchant workspaces.
- Evaluation datasets are anonymized (real names, exact house numbers, and phone numbers stripped).
- Every approval, hold, or override decision is logged with an audit timestamp.