# PACT — Problem Statement

## Project Overview
PACT is an AI-powered COD Order Intelligence System designed to help small Indian e-commerce sellers understand customer purchase intent before dispatching Cash on Delivery orders.

### 1. Target User
Small and medium-sized Indian online sellers who regularly process COD orders and manually verify customer purchase intent—specifically exemplified by **Anti-Ordinary Paper Co. (`aopc.in`, Seller 01)**, a D2C designer stationery, eco-friendly diary, and gifting brand handling ~25–40 retail orders/day (spiking to ~60–90+ orders/day during gifting seasons), with approximately 65–70% of retail orders placed as COD.

### 2. Problem
COD order verification often involves interpreting unstructured customer messages, handling unclear responses, checking missing information, and making dispatch decisions manually. Communication may include regional languages, English, and code-mixed messages such as Hinglish and Tanglish, creating extra manual work and opportunities for incorrect order decisions.

### 3. Existing Workflow
Documented from customer discovery sessions with **Saurabh (Founder & Operations Lead, Anti-Ordinary Paper Co.)**:
1. A new COD order lands on the `aopc.in` web storefront admin panel.
2. Once or twice daily, the team exports/copies new COD orders into a shared **Google Sheet** tracker.
3. For each order, the team sends a manual **WhatsApp Business** message to verify purchase intent, shipping address/landmark, active phone number, and any gifting/customization note (e.g., gift card message or song name for Spotify Song Cards).
4. If no reply arrives within a few hours, the team sends a follow-up message or places a manual phone call.
5. Customer replies arrive in English, Hinglish, or Hindi as unstructured free text, frequently combining confirmation with edits or gifting instructions.
6. The team manually reads each message, updates the Google Sheet status (`Confirmed` / `Hold` / `Edit Needed` / `Cancelled`), and double-checks notes before packing and booking the courier label through the shipping aggregator panel.

### 4. Identified Pain Points
Confirmed during Discovery Sessions 01 and 02:
- **High manual effort triaging free-text replies:** Reading unstructured English/Hinglish replies that mix order confirmation with gift notes, custom song card details, or address tweaks takes ~2–3 minutes for straightforward orders and ~5–7 minutes for unclear ones (~50–65 minutes per 20-order batch, or ~1.5–2 hours/day on normal days).
- **Missed address and gifting edits before dispatch:** Address updates (such as hostel/flat numbers or landmarks) and special gift notes sent over WhatsApp risk being lost between chat and label creation, causing failed deliveries, RTOs (Return to Origin), and poor gifting experiences.
- **Difficulty separating silent impulse buyers from genuine orders:** Roughly 15–20% of retail COD orders receive no reply after initial outreach, holding up dispatch decisions before courier pickup—while auto-cancelling risks losing legitimate gift/festival orders.
- **Queue clutter during peak periods:** Custom gift hampers and bulk orders sit in the same WhatsApp inbox as smaller retail COD orders, making it harder to prioritize dispatch-ready orders.

### 5. Proposed Solution
PACT analyses customer messages and order information using multilingual NLP and LLMs. It identifies customer intent, ambiguity, missing information, and contradictory responses, then generates structured, confidence-scored recommendations (`Confirmed`, `Needs Review / Edit`, `Hold / Unclear`, `Cancel Requested`) while extracting key edits such as updated addresses, landmarks, phone numbers, and gift/custom notes. The merchant reviews the recommendations and retains control over the final dispatch decision through a human-in-the-loop approval dashboard.

### 6. Primary Success Metric
**Merchant processing time to dispatch decision.**
- **Baseline:** ~2.7 minutes per order (~55 minutes for a 20-order batch) using the manual Google Sheet + WhatsApp workflow.
- **Target:** Reduce processing time by approximately **50%** (to ~1.2–1.3 minutes per order, or ~25 minutes for a 20-order batch) while flagging address and gift-note edits consistently.
- **Measurement method:** Stopwatch-timed comparison across the same 20-order test batch before and after PACT-assisted processing.

### 7. Existing System Integration
- **Existing systems:** `aopc.in` web storefront (order management), WhatsApp Business and Instagram DMs (customer communication), Google Sheets (tracking/status storage), and courier aggregator panel (dispatch/label booking).
- **Agreed integration (v1):** Lightweight CSV/JSON order intake and pasted/simulated customer replies inside the PACT web dashboard. Direct live WhatsApp Business API sending and automated courier AWB generation are excluded from the first release.

### 8. Safety Requirements
- **No automatic dispatch without human approval:** PACT recommends a status; Saurabh or the operations lead clicks final `Approve`, `Hold`, or `Cancel`.
- **No silent cancellations or address overwrites:** Cancelled orders require manual confirmation, and address edits must display old vs. new details side-by-side.
- **Low-confidence results must be flagged:** Ambiguous replies (e.g., emojis, "will confirm by evening", or vague change requests) are routed to `Needs Review / Hold`.
- **Customer personal information must be protected:** Phone numbers, recipient/shipping addresses, and gift notes remain isolated inside authenticated (JWT) merchant workspaces and are anonymized for evaluation/prompt testing.
- **All important approval decisions must be auditable:** Every dispatch approval, hold, or override records the order ID, AI-suggested intent, confidence score, and approval timestamp.

### 9. Initial Scope
One COD verification workflow for one seller (**Anti-Ordinary Paper Co. — Seller 01**), covering order intake, AI-powered multilingual reply analysis (English/Hinglish/Hindi), extraction of address/gift-note edits, confidence-scored triage, and human-in-the-loop dispatch approval using 30–40 anonymized representative order-reply pairs.

### 10. Expected Outcome
Reduce the merchant's manual order verification effort while improving the consistency and traceability of COD dispatch decisions—especially reducing missed address/gift-note edits and keeping genuine orders from being mistakenly cancelled. Actual improvements will be established through evaluation on the anonymized dataset and a real-world pilot.