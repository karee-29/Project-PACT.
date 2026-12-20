import argparse, json, math, csv
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime, timezone

CLASSES=["CONFIRMATION","CANCELLATION","DEFERRED","MODIFICATION","CONDITIONAL","INFORMATIONAL","UNKNOWN"]

def load_json(path):
    with open(path,encoding="utf-8") as f: return json.load(f)

def load_gold(path):
    obj=load_json(path)
    # Accept frozen annotation workspace, or a compact gold-label file.
    rows=obj.get("records",[])
    gold={}
    for r in rows:
        eid=r.get("example_id")
        adj=r.get("adjudication",{})
        label=adj.get("final_primary_intent") or r.get("final_primary_intent") or r.get("gold_intent")
        status=adj.get("status","")
        if label and label in CLASSES and (status=="ADJUDICATED" or r.get("gold_intent")):
            gold[eid]={"intent":label,"language":r.get("language_code") or r.get("language",{}).get("code") or adj.get("final_language_detected"),
                       "human_review_required":adj.get("final_human_review_required")}
    return gold

def metrics(gold_labels,pred_labels):
    n=len(gold_labels)
    if not n: return {"support":0,"accuracy":None,"macro_precision":None,"macro_recall":None,"macro_f1":None,"per_class":{}}
    correct=sum(g==p for g,p in zip(gold_labels,pred_labels))
    per={}
    for c in CLASSES:
        tp=sum(g==c and p==c for g,p in zip(gold_labels,pred_labels))
        fp=sum(g!=c and p==c for g,p in zip(gold_labels,pred_labels))
        fn=sum(g==c and p!=c for g,p in zip(gold_labels,pred_labels))
        support=sum(g==c for g in gold_labels)
        precision=tp/(tp+fp) if tp+fp else 0.0
        recall=tp/(tp+fn) if tp+fn else 0.0
        f1=2*precision*recall/(precision+recall) if precision+recall else 0.0
        per[c]={"support":support,"precision":precision,"recall":recall,"f1":f1}
    return {"support":n,"accuracy":correct/n,
      "macro_precision":sum(x["precision"] for x in per.values())/len(CLASSES),
      "macro_recall":sum(x["recall"] for x in per.values())/len(CLASSES),
      "macro_f1":sum(x["f1"] for x in per.values())/len(CLASSES),"per_class":per}

def main():
    ap=argparse.ArgumentParser(description="Generate PACT Gemini baseline evaluation reports.")
    ap.add_argument("--gold",required=True,help="Frozen annotation workspace JSON")
    ap.add_argument("--predictions",required=True,help="Gemini predictions JSON")
    ap.add_argument("--out-dir",default="evaluation/reports/gemini_baseline")
    args=ap.parse_args()
    gold=load_gold(args.gold)
    pred_obj=load_json(args.predictions)
    preds=pred_obj.get("records",[])
    errors=[]; seen=set(); matched=[]
    for p in preds:
        eid=p.get("example_id")
        if not eid: errors.append("Prediction missing example_id"); continue
        if eid in seen: errors.append(f"Duplicate prediction: {eid}"); continue
        seen.add(eid)
        if eid not in gold: errors.append(f"No adjudicated gold label for {eid}"); continue
        if p.get("predicted_intent") not in CLASSES: errors.append(f"Invalid predicted intent for {eid}"); continue
        conf=p.get("confidence")
        if conf is not None and (not isinstance(conf,(int,float)) or not 0<=conf<=1):
            errors.append(f"Invalid confidence for {eid}"); continue
        matched.append((eid,gold[eid],p))
    missing=sorted(set(gold)-seen)
    gl=[x[1]["intent"] for x in matched]; pl=[x[2]["predicted_intent"] for x in matched]
    overall=metrics(gl,pl)
    cm={g:{p:0 for p in CLASSES} for g in CLASSES}
    for g,p in zip(gl,pl): cm[g][p]+=1
    by_lang=defaultdict(lambda:{"gold":[],"pred":[]})
    for _,g,p in matched:
        by_lang[g["language"] or "unknown"]["gold"].append(g["intent"])
        by_lang[g["language"] or "unknown"]["pred"].append(p["predicted_intent"])
    language_metrics={k:metrics(v["gold"],v["pred"]) for k,v in sorted(by_lang.items())}
    confs=[x[2]["confidence"] for x in matched if isinstance(x[2].get("confidence"),(int,float))]
    correct_conf=[(x[2]["confidence"],x[1]["intent"]==x[2]["predicted_intent"]) for x in matched if isinstance(x[2].get("confidence"),(int,float))]
    bins=[]
    for lo,hi in [(0,.5),(.5,.7),(.7,.8),(.8,.9),(.9,1.0000001)]:
        items=[(c,ok) for c,ok in correct_conf if lo<=c<hi]
        bins.append({"range":f"{lo:.1f}-{min(hi,1):.1f}","count":len(items),
                     "mean_confidence":sum(c for c,_ in items)/len(items) if items else None,
                     "accuracy":sum(ok for _,ok in items)/len(items) if items else None})
    wrong=[]
    for eid,g,p in matched:
        if g["intent"]!=p["predicted_intent"]:
            wrong.append({"example_id":eid,"language":g["language"],"gold":g["intent"],
                          "predicted":p["predicted_intent"],"confidence":p.get("confidence"),
                          "reason_code":p.get("reason_code")})
    out=Path(args.out_dir); out.mkdir(parents=True,exist_ok=True)
    report={"generated_at":datetime.now(timezone.utc).isoformat(),"run_metadata":pred_obj.get("run_metadata",{}),
      "gold_records_available":len(gold),"prediction_records_received":len(preds),"evaluated_records":len(matched),
      "missing_predictions":missing,"input_errors":errors,"overall":overall,"confusion_matrix":cm,
      "language_metrics":language_metrics,"confidence_buckets":bins,"errors":wrong,
      "limitations":["Only adjudicated gold labels are scored.","Confidence is model-reported and is not automatically calibrated.",
      "Language-wise metrics require adequate reviewed examples per language.","This report does not establish real-world RTO reduction or business impact."]}
    (out/"evaluation_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    lines=["# PACT Gemini Baseline Evaluation Report","",f"- Run: `{report['run_metadata'].get('run_id','not supplied')}`",
      f"- Model: `{report['run_metadata'].get('model_name','not supplied')}`",
      f"- Evaluated records: **{len(matched)}**",f"- Missing predictions: **{len(missing)}**",
      f"- Input errors: **{len(errors)}**","","## Overall metrics","",
      f"- Accuracy: {overall['accuracy']}",f"- Macro precision: {overall['macro_precision']}",
      f"- Macro recall: {overall['macro_recall']}",f"- Macro F1: {overall['macro_f1']}","","## Per-class metrics","","| Intent | Support | Precision | Recall | F1 |","|---|---:|---:|---:|---:|"]
    for c,m in overall["per_class"].items(): lines.append(f"| {c} | {m['support']} | {m['precision']:.3f} | {m['recall']:.3f} | {m['f1']:.3f} |")
    lines += ["","## Confusion matrix","","Rows = gold; columns = prediction.","","| Gold \\\\ Predicted | "+" | ".join(CLASSES)+" |","|"+"---|"*(len(CLASSES)+1)]
    for g in CLASSES: lines.append("| "+g+" | "+" | ".join(str(cm[g][p]) for p in CLASSES)+" |")
    lines += ["","## Language-wise metrics","","| Language | N | Accuracy | Macro F1 |","|---|---:|---:|---:|"]
    for lang,m in language_metrics.items(): lines.append(f"| {lang} | {m['support']} | {m['accuracy']:.3f} | {m['macro_f1']:.3f} |" if m["support"] else f"| {lang} | 0 | N/A | N/A |")
    lines += ["","## Confidence buckets","","| Confidence | N | Mean confidence | Accuracy |","|---|---:|---:|---:|"]
    for b in bins: lines.append(f"| {b['range']} | {b['count']} | {b['mean_confidence']} | {b['accuracy']} |")
    lines += ["","## Limitations"]+[f"- {x}" for x in report["limitations"]]
    (out/"evaluation_report.md").write_text("\\n".join(lines)+"\\n",encoding="utf-8")
    with (out/"misclassified_examples.csv").open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=["example_id","language","gold","predicted","confidence","reason_code"]); w.writeheader(); w.writerows(wrong)
    print("Adjudicated gold records:",len(gold)); print("Evaluated:",len(matched)); print("Missing predictions:",len(missing))
    print("Input errors:",len(errors)); print("Accuracy:",overall["accuracy"]); print("Macro F1:",overall["macro_f1"])
    print("Reports:",out)
    return 1 if errors else 0
if __name__=="__main__": raise SystemExit(main())
