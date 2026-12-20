#!/usr/bin/env python3
"""Build a human-review workbook by joining source examples, Gemini outputs and review queue."""
import argparse, csv, json, random
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"evaluation/raw/orders_expanded_v0.3.json"
PRED=ROOT/"evaluation/ai_predictions/gemini_annotations_v1.jsonl"
QUEUE=ROOT/"evaluation/ai_predictions/review_queue_v1.csv"
OUTDIR=ROOT/"evaluation/review_workbooks"

def load_predictions():
    result={}
    for line in PRED.read_text(encoding="utf-8").splitlines():
        if line.strip():
            obj=json.loads(line)
            result[obj["example_id"]]=obj
    return result

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--sample-size",type=int,default=20)
    ap.add_argument("--seed",type=int,default=42)
    args=ap.parse_args()
    for p in [RAW,PRED,QUEUE]:
        if not p.exists(): raise SystemExit(f"Required input missing: {p}")
    source=json.loads(RAW.read_text(encoding="utf-8"))["records"]
    by_id={r["example_id"]:r for r in source}
    predictions=load_predictions()
    with QUEUE.open(encoding="utf-8-sig",newline="") as f:
        queue_rows=list(csv.DictReader(f))
    flagged_ids={r["example_id"] for r in queue_rows}
    fields=[
      "example_id","source_type","language_code","language_name",
      "conversation_context","customer_message","order_context",
      "predicted_intent","confidence","confirmation_status","cancellation_status",
      "ambiguity_level","missing_information","contradiction","risk_level",
      "human_review_required","language_quality","review_decision_from_model",
      "review_flags","model_rationale","review_reasons",
      "human_review_status","human_final_intent","human_decision","language_understood",
      "human_notes"
    ]
    def build_row(eid, reasons):
        src=by_id[eid]; pred=predictions[eid]; p=pred["prediction"]
        return {
          "example_id":eid,"source_type":src.get("source_type",""),
          "language_code":src.get("language",{}).get("code",""),
          "language_name":src.get("language",{}).get("name",""),
          "conversation_context":src.get("conversation_context",""),
          "customer_message":src.get("customer_message",""),
          "order_context":json.dumps(src.get("order_context",{}),ensure_ascii=False),
          "predicted_intent":p.get("primary_intent",""),
          "confidence":p.get("confidence",""),
          "confirmation_status":p.get("confirmation_status",""),
          "cancellation_status":p.get("cancellation_status",""),
          "ambiguity_level":p.get("ambiguity_level",""),
          "missing_information":";".join(p.get("missing_information",[])),
          "contradiction":p.get("contradiction",""),
          "risk_level":p.get("risk_level",""),
          "human_review_required":p.get("human_review_required",""),
          "language_quality":p.get("language_quality",""),
          "review_decision_from_model":p.get("review_decision",""),
          "review_flags":";".join(p.get("review_flags",[])),
          "model_rationale":p.get("rationale",""),
          "review_reasons":reasons,
          "human_review_status":"PENDING","human_final_intent":"",
          "human_decision":"","language_understood":"","human_notes":""
        }
    OUTDIR.mkdir(parents=True,exist_ok=True)
    # High priority first: high risk, contradiction, or confidence below 0.75.
    def priority(row):
        p=predictions[row["example_id"]]["prediction"]
        return (0 if p.get("risk_level")=="HIGH" or p.get("contradiction") not in ("NONE",None) else
                1 if float(p.get("confidence",0))<0.75 or p.get("ambiguity_level")=="HIGH" else
                2 if p.get("language_quality")=="NEEDS_NATIVE_REVIEW" else 3,
                float(p.get("confidence",0)))
    queue_by_id={r["example_id"]:r for r in queue_rows}
    review_rows=[build_row(eid,queue_by_id[eid].get("review_reasons","")) for eid in flagged_ids if eid in by_id and eid in predictions]
    review_rows.sort(key=priority)
    review_path=OUTDIR/"human_review_workbook_v1.csv"
    with review_path.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(review_rows)

    unflagged=[r["example_id"] for r in source if r["example_id"] in predictions and r["example_id"] not in flagged_ids]
    rng=random.Random(args.seed); rng.shuffle(unflagged)
    sample_ids=unflagged[:max(0,args.sample_size)]
    sample_rows=[build_row(eid,"RANDOM_SPOT_CHECK") for eid in sample_ids]
    sample_path=OUTDIR/"unflagged_random_spot_check_v1.csv"
    with sample_path.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(sample_rows)
    print(f"Flagged review workbook: {review_path} ({len(review_rows)} records)")
    print(f"Random spot-check workbook: {sample_path} ({len(sample_rows)} records)")
    print("Review fields to complete: human_review_status, human_final_intent, human_decision, language_understood, human_notes")

if __name__=="__main__": main()
