<div align="center">

# PROJECT - PACT
### AI-Powered COD Order Intelligence System for Small Indian E-Commerce Merchants

*Turning unstructured, multilingual Cash on Delivery confirmation replies into structured, confidence-scored, human-approved dispatch decisions.*

![Status](https://img.shields.io/badge/Status-Active%20Development-111111?style=flat-square)
![AI](https://img.shields.io/badge/AI-Google%20Gemini%20API-4285F4?style=flat-square)
![Stack](https://img.shields.io/badge/Stack-React%20%7C%20Node.js%20%7C%20MongoDB%20%7C%20Python-0F172A?style=flat-square)
![Languages](https://img.shields.io/badge/Languages-8%20Indian%20Languages%20%2B%20Code--Mixed-B91C1C?style=flat-square)
![Safety](https://img.shields.io/badge/Workflow-Human--in--the--Loop-15803D?style=flat-square)

</div>

---

## Executive Summary

Cash on Delivery (COD) remains one of the primary payment modes for small and medium-sized Indian D2C brands, frequently accounting for **~65–70% of retail order volume**. While COD lowers purchase friction for buyers, it creates a heavy daily operational bottleneck for lean merchant teams: **manually verifying real purchase intent before booking courier labels**.

In practice, verification is rarely a clean *Yes* or *No*. Indian consumers respond over WhatsApp and Instagram DMs in **unstructured English, regional languages, and code-mixed messages (Hinglish, Tanglish)**—often bundling order confirmations together with address corrections, hostel or landmark details, gifting notes, delivery timing requests, or ambiguous replies like thumbs-up emojis. Reading, interpreting, and cross-checking these messages across spreadsheets and storefronts typically consumes **~1.5–2 hours every day** on normal volumes and far more during festive spikes, while missed edits directly trigger failed deliveries and costly **Return to Origin (RTO)** losses.

**PACT** is an AI-powered COD Order Intelligence System built to solve this exact last-mile verification bottleneck. Instead of replacing merchants with a brittle auto-reply bot, PACT acts as a **structured, human-in-the-loop decision layer**: it analyzes unstructured customer messages alongside order context, classifies purchase intent across **8 Indian languages and code-mixed varieties**, extracts critical edits and gifting notes, flags ambiguity or missing information with confidence scores, and puts a clean one-click approval queue in front of the merchant before dispatch.

---

## The Core Problem

Lean Indian D2C merchants face four compounding operational challenges during COD verification:

1. **High Manual Triage Overhead** — Reading free-text WhatsApp replies, cross-referencing Order IDs, and syncing statuses across storefronts and Google Sheets takes roughly **~2–3 minutes for straightforward orders** and **~5–7 minutes for unclear or multi-part replies**.
2. **Code-Mixed & Regional Language Friction** — Customer responses span English, Hindi, Tamil, Telugu, Kannada, Malayalam, Bengali, and Marathi, frequently mixed with conversational Hinglish or Tanglish (*"Bhai confirm hai, bas address mein Sector 15 ke saamne wali lane daalna"*).
3. **Missed Edits & Gifting Instructions** — Address tweaks, landmarks, alternate phone numbers, and custom gift notes get lost between chat threads and shipping label generation, causing failed delivery attempts, RTO shipping losses, and poor customer experience.
4. **Silent & Ambiguous Impulse Orders** — Roughly **~15–20%** of retail COD orders receive no reply or vague responses (*"Ok"*, *"Hold pe rakho"*, *"Checking with my friend"*), stalling dispatch decisions before daily courier pickup cutoffs—where aggressive auto-cancellation risks losing legitimate sales.

---

## What PACT Does

PACT transforms raw order-and-reply pairs into an auditable dispatch workflow designed around speed, clarity, and merchant control:

- **Multilingual Intent Classification** — Interprets English, regional-script, and code-mixed customer replies using **Google Gemini**, categorizing each order into one of six structured operational intents:
  - `CONFIRMED` — Clear buyer intent to proceed with dispatch.
  - `CANCELLED` — Explicit request to cancel the order.
  - `ORDER_EDIT` — Confirmation combined with an address, landmark, variant, or gifting/customization change.
  - `UNCERTAIN` — Ambiguous, emoji-only, or indecisive replies requiring review or follow-up.
  - `CONTEXT_REQUIRED` — Missing critical information (e.g., flat/hostel number, pincode, or customization detail).
  - `CONDITIONAL` — Approval tied to a timing or external constraint (e.g., *"deliver after 6 PM"*).
- **Entity & Edit Extraction** — Automatically surfaces modified shipping details, landmarks, alternate contact numbers, delivery preferences, and custom gift notes so packing teams never miss a chat-level instruction.
- **Confidence-Scored Recommendations** — Every classification carries a confidence score and concise reasoning summary, automatically routing low-confidence or contradictory messages for human attention.
- **Human-in-the-Loop Approval Queue** — Merchants review AI recommendations and retain final authority over every **Approve**, **Hold**, or **Cancel** decision before any shipping label is created.
- **Traceability & Audit Logging** — Every approval, hold, and manual override records the order reference, AI-suggested intent, confidence level, and decision timestamp for operational accountability.

---

## Primary Success Metric

PACT is engineered and evaluated against a single, measurable operational outcome:

> **Merchant processing time to dispatch decision** — measured end-to-end from order/reply review start to final status assignment (`Approved` / `Hold` / `Cancelled`).

| Evaluation Stage | Typical Measurement |
| :--- | :--- |
| **Baseline (Manual Workflow)** | ~2.7 minutes per order (~55 minutes per 20-order batch) |
| **Pilot Target (PACT v1)** | ~1.2–1.3 minutes per order (~25 minutes per 20-order batch, ~50% reduction) |
| **Data Accuracy Focus** | Consistent flagging of address edits, landmarks, and gifting/customization notes |

Measurements are designed to run as a controlled, stopwatch-timed side-by-side comparison across the same 20-order batch before and after PACT-assisted triage.

---

## Language & Dataset Strategy

To ensure PACT handles real-world Indian e-commerce communication reliably, its evaluation pipeline separates **language metadata** from **purchase intent** across eight primary languages plus code-mixed forms:

- **Primary Languages:** English (`en`), Hindi (`hi`), Tamil (`ta`), Telugu (`te`), Kannada (`kn`), Malayalam (`ml`), Bengali (`bn`), and Marathi (`mr`).
- **Code-Mixed Varieties:** Hinglish and Tanglish conversational replies.
- **Disciplined Data Engineering:** A reproducible Python validation and cleaning pipeline handles JSON Schema validation, duplicate detection, malformed/empty record checks, language metadata verification, and non-destructive text normalization—producing cleaned datasets and automated data quality reports prior to running LLM evaluations.
- **Source Separation:** Synthetic seed data and approved, anonymized real merchant examples are strictly labeled and separated to keep benchmarks honest and defensible.

---

## Safety, Privacy & Guardrails

PACT is intentionally designed with conservative operational boundaries suitable for live D2C businesses:

- **No Automatic Dispatch** — AI outputs are strictly recommendations; a human merchant approves every order prior to dispatch.
- **No Silent Cancellations** — Cancellation requests always require explicit merchant sign-off so legitimate orders are protected.
- **No Silent Address Overwrites** — Detected address or landmark updates are surfaced side-by-side with the original value for review.
- **Low-Confidence Escalation** — Ambiguous, incomplete, or contradictory messages are flagged for `Needs Review / Hold` rather than guessed.
- **Workspace Isolation & Anonymization** — Merchant workspaces are protected behind JWT authentication, and evaluation datasets strip personally identifiable information (real names, exact house numbers, and phone numbers).

---

## Architecture & Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React, TypeScript / JavaScript, Vite, Tailwind CSS |
| **Backend & API** | Node.js, Express, JWT Authentication |
| **Database** | MongoDB, Mongoose |
| **AI / NLP Engine** | Google Gemini API (structured JSON classification & extraction) |
| **Data Engineering & Eval** | Python, `jsonschema` validation pipeline, reproducible quality reporting |

---

## Initial Scope & Non-Goals (v1)

**In Scope for v1**
- Single end-to-end COD verification workflow tailored to a D2C stationery and gifting merchant profile.
- Lightweight CSV/JSON order intake and reply analysis without disrupting existing storefronts.
- Multilingual intent classification, edit/note extraction, confidence scoring, and one-click merchant approval.

**Intentionally Excluded from v1**
- Live Meta WhatsApp Business API outbound messaging.
- Automated courier booking and AWB/label generation.
- Automated payment links or COD-to-prepaid conversion discounts.

---

## Project Philosophy

Most AI prototypes jump straight to prompt demos. **PACT** is built ground-up with disciplined product engineering: **real merchant discovery → reproducible dataset validation & cleaning → benchmarked multilingual evaluation → human-in-the-loop full-stack execution.**
