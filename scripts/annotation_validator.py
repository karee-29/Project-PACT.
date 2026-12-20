#!/usr/bin/env python3
"""Validate Gemini prediction JSONL and build a human review queue."""
import argparse, csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRED = ROOT / "evaluation/ai_predictions/gemini_annotations_v1.jsonl"
QUEUE = ROOT / "evaluation/ai_predictions/review_queue_v1.csv"
REPORT = ROOT / "evaluation/reports/gemini_annotation_validation_v1.json"
INTENTS = {"CONFIRMATION","CANCELLATION","DEFERRED","MODIFICATION","CONDITIONAL","INFORMATIONAL","UNKNOWN"}
FIELDS = ["primary_intent","confirmation_status","cancellation_status","ambiguity_level","missing_information","contradiction","risk_level","human_review_required","language_quality","review_decision","confidence","review_flags","rationale"]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",default=str(PRED))
    args=ap.parse_args()
    path=Path(args.input)
    if not path.exists(): raise SystemExit(f"Prediction file not found: {path}")
    rows=[]; errors=[]; seen=set(); queue=[]
    for n,line in enumerate(path.read_text(encoding="utf-8").splitlines(),1):
        if not line.strip(): continue
        try: row=json.loads(line)
        except Exception as e:
            errors.append(f"Line {n}: invalid JSON: {e}"); continue
        eid=row.get("example_id")
        if not eid: errors.append(f"Line {n}: missing example_id"); continue
        if eid in seen: errors.append(f"Line {n}: duplicate example_id {eid}")
        seen.add(eid)
        p=row.get("prediction",{})
        missing=[k for k in FIELDS if k not in p]
        if missing: errors.append(f"{eid}: missing prediction fields {missing}")
        if p.get("primary_intent") not in INTENTS: errors.append(f"{eid}: invalid primary_intent")
        try: conf=float(p.get("confidence"))
        except Exception: conf=-1
        if not 0 <= conf <= 1: errors.append(f"{eid}: confidence outside 0..1")
        flags=p.get("review_flags") or []
        reasons=[]
        if conf < 0.75: reasons.append("LOW_CONFIDENCE")
        if p.get("human_review_required"): reasons.append("MODEL_REQUESTED_REVIEW")
        if p.get("ambiguity_level") in {"MEDIUM","HIGH"}: reasons.append("AMBIGUITY")
        if p.get("contradiction") not in {None,"NONE"}: reasons.append("CONTRADICTION")
        if p.get("risk_level") == "HIGH": reasons.append("HIGH_RISK")
        if p.get("language_quality") == "NEEDS_NATIVE_REVIEW": reasons.append("LANGUAGE_REVIEW")
        reasons.extend(str(x) for x in flags)
        needs=bool(reasons) or p.get("review_decision") != "ACCEPT"
        if needs:
            queue.append({"example_id":eid,"language_code":row.get("language_code",""),"predicted_intent":p.get("primary_intent",""),"confidence":conf,"risk_level":p.get("risk_level",""),"ambiguity_level":p.get("ambiguity_level",""),"review_reasons":";".join(sorted(set(reasons)))})
        rows.append(row)
    QUEUE.parent.mkdir(parents=True,exist_ok=True)
    with QUEUE.open("w",newline="",encoding="utf-8-sig") as f:
        fields=["example_id","language_code","predicted_intent","confidence","risk_level","ambiguity_level","review_reasons"]
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(queue)
    report={"prediction_file":str(path),"records_read":len(rows),"unique_ids":len(seen),"validation_errors":errors,"review_queue_count":len(queue),"review_queue_file":str(QUEUE),"warning":"Gemini predictions are provisional model outputs, not human ground truth. Confidence is self-reported and uncalibrated."}
    REPORT.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(f"Records read: {len(rows)}")
    print(f"Validation errors: {len(errors)}")
    print(f"Review queue: {len(queue)}")
    print(f"Report: {REPORT}")
    print(f"Queue: {QUEUE}")
    if errors:
        print("\nFirst errors:")
        for e in errors[:20]: print("-",e)
        raise SystemExit(1)

if __name__=="__main__": main()
