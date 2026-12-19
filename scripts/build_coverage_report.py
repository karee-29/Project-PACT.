#!/usr/bin/env python3
"""Build PACT dataset coverage report and expansion gap queue."""
import json
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"evaluation/raw/orders_raw.json"
LABELS=ROOT/"evaluation/labels/seed_labels_for_review.json"
TARGETS=ROOT/"evaluation/planning/coverage_targets.json"
REPORT=ROOT/"evaluation/reports/coverage_report.md"
JSON_REPORT=ROOT/"evaluation/reports/coverage_report.json"
LEGACY={"CONFIRMED":"CONFIRMATION","CANCELLED":"CANCELLATION","UNCERTAIN":"DEFERRED",
"ORDER_EDIT":"MODIFICATION","CONTEXT_REQUIRED":"UNKNOWN","CONDITIONAL":"CONDITIONAL"}
def main():
    raw=json.loads(RAW.read_text(encoding="utf-8"))
    labels=json.loads(LABELS.read_text(encoding="utf-8"))
    targets=json.loads(TARGETS.read_text(encoding="utf-8"))
    lm={x["example_id"]:LEGACY.get(x.get("expected_intent"),"UNKNOWN") for x in labels.get("records",[])}
    langs=targets["language_targets"]["base_languages"]; intents=targets["intent_taxonomy"]
    counts={l["code"]:{i:0 for i in intents} for l in langs}
    sources=Counter(); language_totals=Counter()
    for r in raw.get("records",[]):
        code=r.get("language",{}).get("code","missing")
        sources[r.get("source_type","missing")]+=1; language_totals[code]+=1
        if code in counts: counts[code][lm.get(r.get("example_id"),"UNKNOWN")]+=1
    gaps=[]
    target_per_cell=langs[0]["target_per_intent"]
    for l in langs:
        for intent in intents:
            cur=counts[l["code"]][intent]
            gaps.append({"language_code":l["code"],"intent":intent,"current":cur,"target":target_per_cell,"gap":max(0,target_per_cell-cur)})
    report={"current_records":len(raw.get("records",[])),"target_records":targets["target_total_records"],
    "records_to_target":max(0,targets["target_total_records"]-len(raw.get("records",[]))),
    "source_counts":dict(sources),"language_totals":dict(language_totals),"language_intent_counts":counts,
    "coverage_gaps":gaps,"warning":"Counts use provisional seed labels for planning only, not reviewed ground truth."}
    REPORT.parent.mkdir(parents=True,exist_ok=True)
    JSON_REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    lines=["# PACT Dataset Coverage Report","",f"- Current records: **{report['current_records']}**",
    f"- Target records: **{report['target_records']}**",f"- Remaining to target: **{report['records_to_target']}**",
    f"- Source counts: `{dict(sources)}`","","## Language × intent coverage","","| Language | Intent | Current | Target | Gap |","|---|---|---:|---:|---:|"]
    for g in gaps: lines.append(f"| {g['language_code']} | {g['intent']} | {g['current']} | {g['target']} | {g['gap']} |")
    lines += ["","## Limitations","",
    "- Step 1 labels are provisional; human review is still required.",
    "- A balanced count does not guarantee linguistic quality or representativeness.",
    "- Hinglish and Tanglish are tracked separately from the eight base languages.",
    "- Expansion backlog entries are tasks, not populated messages.",
    "- Assign development/validation/holdout splits only after review and deduplication.",
    "- CONDITIONAL remains distinct from INFORMATIONAL; update the Step 3 annotation schema accordingly."]
    REPORT.write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(f"Current records: {report['current_records']}")
    print(f"Target records: {report['target_records']}")
    print(f"Remaining to target: {report['records_to_target']}")
    print(f"Expansion tasks: {len(json.loads((ROOT/'evaluation/expansion_queue/expansion_backlog.json').read_text(encoding='utf-8'))['expansion_tasks'])}")
    print(f"Coverage report: {REPORT.relative_to(ROOT)}")
if __name__=="__main__": main()
