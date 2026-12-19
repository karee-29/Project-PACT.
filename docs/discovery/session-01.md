# PACT — Discovery Session 01
## Understanding the Existing COD Verification Workflow

- **Session date:** 20 December 2026
- **Customer reference:** Seller 01 — Anti-Ordinary Paper Co. (`aopc.in`)
- **Business type:** D2C Designer Stationery, Eco-Friendly Diaries & Gifting (est. 2018)
- **Interviewee role:** Saurabh — Founder & Operations Lead
- **Session duration:** 30 minutes
- **Interview conducted by:** Karan

## 1. Business Overview
- **Products sold:** Quirky, aesthetic designer stationery and gifting products ("Delivering Love Through Paper")—including anime journals, Spotify song cards, bookmarks, badges, wooden journals, gift cards, pocket diaries, scrapbooks, plantable/organic/handmade paper diaries, planners, gift hampers, and bulk orders.
- **Order channels:** Primarily via the `aopc.in` web storefront (driven by Instagram and Facebook), plus direct WhatsApp and Instagram DM inquiries for custom gift hampers and bulk orders.
- **COD proportion:** Approximately 65–70% of individual retail orders are Cash on Delivery (COD). Bulk/corporate orders are usually prepaid or partial-advance.
- **Daily order volume:** Typically 25–40 retail orders/day on normal days, spiking to 60–90+ orders/day during gifting peaks (Valentine's, Friendship Day, New Year planner season, Rakhi, college fest drops).

## 2. Existing COD Verification Workflow
1. Customer places a COD order on `aopc.in`.
2. Once or twice daily, Saurabh or a team member exports/copies new COD orders into a shared Google Sheet tracker.
3. For each order, the team sends a manual WhatsApp Business message to confirm purchase intent, shipping address/landmark, active phone number, and any gifting or customization note (e.g., gift card message or Spotify song name/link).
4. If no reply arrives within a few hours, the team sends a follow-up message or places a manual phone call.
5. Customer replies arrive in English, Hinglish, or Hindi—often mixing confirmation with address edits or gift notes.
6. The team manually reads each reply, updates the Google Sheet status (`Confirmed` / `Hold` / `Edit Needed` / `Cancelled`), double-checks notes before packing, and books the courier label through the shipping aggregator panel.

## 3. Existing Tools
- **Order management:** `aopc.in` web storefront admin panel
- **Customer communication:** WhatsApp Business & Instagram DMs + occasional phone calls
- **Data storage:** Google Sheets (daily order & status tracker)
- **Dispatch management:** Courier aggregator panel

## 4. Observed Problems
- **Problem 1 — High manual effort reading free-text replies:** With stationery and gifting orders, customers rarely just say "Yes." They reply with gift notes or Spotify song card details, forcing the team to read every chat closely and copy notes into the sheet.
- **Problem 2 — Missed address/gift edits before dispatch:** When a student updates their hostel/flat number or asks to change the landmark over WhatsApp, there's a risk it gets lost between chat and label creation—leading to failed deliveries and RTOs (Return to Origin).
- **Problem 3 — Non-responsive impulse buyers:** Cute, affordable items like anime journals, badges, and bookmarks attract younger impulse buyers on Instagram who place COD orders and then ignore confirmation messages.

## 5. Communication Challenges
- **Languages encountered:** English (~45%), Hinglish (~45%), occasional Hindi in Devanagari (~10%).
- **Code-mixed messages:** e.g., *"Bhai confirm hai order, bas gift hamper pe 'Happy Birthday Riya' likh dena aur address mein Sector 15 ke saamne wali lane daalna."*
- **Ambiguous responses:** *"👍"*, *"Ok"*, *"Hold pe rakho shaam tak batata hu"*, or replying *"change"* without specifying whether they want to change the journal design, Spotify song, or delivery address.
- **Missing information:** Missing flat/hostel room number, vague landmarks, forgetting to mention the song name for a Spotify Song Card, or wrong pincode.
- **No-response scenarios:** Roughly 15–20% of COD orders receive no reply after the first WhatsApp message, holding up dispatch decisions during peak gifting days.

## 6. Time and Operational Measurements
- **Orders observed:** 20 COD orders in a single daily verification batch.
- **Verification time per order:** ~2–3 minutes for straightforward confirmations.
- **Time spent handling unclear responses:** ~5–7 minutes per order when a customer mixes confirmation with a gift note, Spotify card detail, or address tweak.
- **Current manual process:** ~50–65 minutes for a 20-order batch (~1.5–2 hours/day on normal days, higher during festive spikes).

## 7. Safety and Business Requirements
- **Dispatch approver:** Saurabh (or the operations lead handling packing) gives final sign-off before any label is printed.
- **Required checks:** Order ID, exact product/variant (e.g., anime journal design, diary type), gifting/custom note (if any), full address + landmark + pincode, and active phone number.
- **Must never be automated:** Auto-cancelling a real order without human check, silently overwriting an address without showing old vs. new side-by-side, or sending robotic messages that ruin AOPC's warm, quirky brand vibe.
- **Protected customer data:** Phone numbers, recipient/shipping addresses (especially for gift orders), and personal gift notes/chat messages.

## 8. Evidence Collected
- **Workflow observed:** `aopc.in` storefront → Google Sheet → WhatsApp confirmation → packing/dispatch decision flow.
- **Anonymised customer examples:**
  - *Clear confirmation:* `"Yes confirmed, please pack it nicely it's a gift"` → `Confirmed`
  - *Edit/Note mixed in:* `"Haan bhej do, bas Spotify card pe 'Kun Faya Kun' rakhna aur landmark near Shiv Mandir"` → `Needs Review / Edit`
  - *Ambiguous:* `"Wait checking with my friend"` → `Hold`
  - *Cancel:* `"Cancel kar do bhai, galti se book ho gaya"` → `Cancel Requested`
- **Measurements:** Baseline ~2.5–3 min/order (~55 min for 20 orders).

## 9. Initial Findings
AOPC doesn't just need a generic Yes/No bot—because they sell gifting, eco-diaries, and quirky stationery, customer replies frequently combine **order confirmation + address tweaks + gifting/customization notes** in Hinglish. Manually reading, extracting, and syncing those notes eats up ~1.5–2 hours a day and risks avoidable dispatch errors.

