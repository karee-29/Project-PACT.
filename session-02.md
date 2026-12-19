# PACT — Discovery Session 02
## Problem Validation and Success Criteria

- **Session date:** 20 December 2026
- **Customer reference:** Seller 01 — Anti-Ordinary Paper Co. (`aopc.in`)
- **Interviewee role:** Saurabh — Founder & Operations Lead
- **Session duration:** 30 minutes

## 1. Previous Findings Reviewed
Reviewed the Session 01 workflow (`aopc.in` → Google Sheet → WhatsApp → manual review → dispatch) and the three core pain points: slow manual reply triage, missed address/gift-note edits in Hinglish replies, and unresponsive impulse COD buyers.

## 2. Customer Validation
- **Workflow accuracy:** Confirmed as accurately representing how a lean stationery/gifting team operates day-to-day.
- **Confirmed pain points:** All three confirmed, especially extracting mixed confirmation + address/gift notes and separating serious buyers from silent impulse orders before courier pickup.
- **Corrected/rejected assumptions:** Corrected the idea of fully auto-cancelling silent orders—for gift hampers or festival seasons, Saurabh prefers keeping them on `Hold` for one more follow-up rather than losing the sale immediately.
- **Additional problems discovered:** Bulk orders and custom gift hampers sometimes clog the same WhatsApp inbox as smaller retail COD orders, making it harder to prioritize which orders are ready to ship today.

## 3. Problem Prioritisation
- **Primary problem:** Manually reading, interpreting, and flagging free-text English/Hinglish COD replies (especially those containing address or gifting edits) before dispatch.
- **Secondary problems:**
  1. No clean queue to separate `Confirmed` vs. `Needs Review` vs. `Hold` orders.
  2. Avoiding RTOs on impulse COD orders without hurting genuine customers.
- **Most time-consuming activity:** Triage of messy, multi-part WhatsApp replies during peak gifting weeks.
- **Most costly operational mistake:** Shipping a wrong-address or missing-note gift order (especially custom hampers or handmade diaries), leading to RTO shipping losses and disappointed gifting customers.

## 4. Integration Requirements
- **Existing order management system:** `aopc.in` web storefront (CSV export or manual entry acceptable for v1).
- **Customer communication channel:** WhatsApp Business.
- **Existing spreadsheet or CRM:** Google Sheets.
- **Integration approved:** Yes—lightweight CSV/JSON intake + pasted/simulated customer replies approved for v1 testing.
- **Access method:** Anonymized CSV exports and simulated reply snippets inside the PACT dashboard.

## 5. Sample Data Availability
- **Historical examples available:** Yes (representative anonymized examples).
- **Number of examples:** 30–40 order-and-reply pairs.
- **Languages represented:** English (~45%), Hinglish (~45%), Hindi (~10%).
- **Anonymisation requirements:** Remove real customer names, full addresses, and phone numbers before uploading/evaluating.
- **Permission to use for evaluation:** Approved for project evaluation and AI prompt testing.

## 6. Agreed Success Metric
- **Primary metric:** Merchant processing time to dispatch decision.
- **Current baseline measurement:** ~2.7 minutes per order (~55 minutes for a 20-order batch).
- **Measurement method:** Stopwatch timing of a 20-order batch from intake/reply review to final dispatch status (`Approved` / `Hold` / `Cancelled`).
- **Target improvement:** Cut processing time by ~50% (target: ~1.2–1.3 minutes per order, or ~25 minutes for a 20-order batch) with reliable flagging of address/gift edits.
- **Pilot measurement method:** Side-by-side comparison on the same 20-order test batch—manual sheet workflow vs. PACT dashboard with Gemini-assisted classification and one-click approval.

## 7. Product Requirements
- **Must-have features:**
  - Clean order queue showing Order ID, items, COD value, address, and customer reply.
  - AI classification of English/Hinglish/Hindi replies into `Confirmed`, `Needs Review / Edit`, `Hold / Unclear`, and `Cancel Requested`.
  - Highlighted extraction of address changes, landmarks, phone numbers, and gift/custom notes.
  - One-click merchant **Approve / Hold / Cancel** actions (human-in-the-loop).
  - Status filter tabs so the packing team can grab `Approved` orders immediately.
- **Required approval process:** Merchant must review flagged edits and click final approval before dispatch.
- **Required information:** Order ID, reply text, AI-suggested status, extracted edits/gift notes, confidence level, and approval timestamp.
- **Safety constraints:**
  - Never auto-cancel orders without human review.
  - Never overwrite an address silently—always show old vs. new side-by-side.
  - Keep merchant data isolated behind authentication (JWT).
- **Excluded from v1:** Direct live WhatsApp Business API messaging, automated courier AWB/label generation, prepaid discount/payment link automation.

## 8. Customer Agreement
- **First version trial:** Yes—willing to evaluate the v1 dashboard on a sample batch.
- **Follow-up pilot session:** Scheduled after MVP build completes.
- **Integration feasibility:** Yes—CSV/manual intake avoids API blockers.
- **Evaluation access:** Anonymized representative replies available.

## 9. Final Findings
The validated bottleneck for **Anti-Ordinary Paper Co.** is **triaging free-text, multilingual COD replies that mix order confirmations with address tweaks and gifting notes**. PACT v1 solves this with a focused, human-in-the-loop web dashboard powered by the Gemini API to classify replies, surface edits, and target a ~50% reduction in processing time.

