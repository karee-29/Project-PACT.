# Success Metrics & Pilot Evaluation

## Primary Metric
**Merchant processing time to dispatch decision** — measured from order/reply review start to final status assignment (`Approved` / `Hold` / `Cancelled`).

## Baseline vs. Target
| Metric | Current Baseline (Manual) | Pilot Target (PACT v1) |
|---|---|---|
| Avg. processing time per order | ~2.7 minutes | ~1.2–1.3 minutes (~50% reduction) |
| Time for a 20-order batch | ~55 minutes | ~25 minutes |
| Address / gift-note edit flagging | Manual (error-prone) | Automated extraction + side-by-side review |

## Measurement Method
A stopwatch-timed comparison across the same 20-order test batch:
1. **Baseline run:** Manual Google Sheet + WhatsApp message triage.
2. **PACT run:** Order queue + Gemini-assisted intent classification + one-click merchant approval.