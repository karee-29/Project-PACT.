# Product Requirements (v1 Scope)

## Must-Have Features
- Order queue displaying Order ID, items, COD value, shipping address, and customer reply.
- AI classification of English, Hinglish, and Hindi replies into:
  - `Confirmed`
  - `Needs Review / Edit`
  - `Hold / Unclear`
  - `Cancel Requested`
- Highlighted extraction of **address edits, landmarks, phone numbers, and gift/custom notes**.
- Confidence score and short reasoning attached to every AI recommendation.
- One-click human-in-the-loop **Approve / Hold / Cancel** actions.
- Status filter tabs (`All`, `Pending`, `Needs Review`, `Approved`, `Cancelled`).

## Excluded from v1
- Live Meta WhatsApp Business API sending
- Automated courier AWB/label generation
- Payment links / COD-to-prepaid conversion discounts