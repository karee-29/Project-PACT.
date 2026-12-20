import json, hashlib, re, unicodedata
from collections import Counter
from pathlib import Path
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"evaluation/raw/orders_expanded_v0.3.json"
LABELS=ROOT/"evaluation/labels/intent_label_suggestions_v0.3.json"
SCHEMA=ROOT/"evaluation/schemas/pact-expanded-record.schema.json"
OUT=ROOT/"evaluation/reports/dataset_quality_report.json"
MD=ROOT/"evaluation/reports/dataset_quality_report.md"
LANGS={"en":"English","hi":"Hindi","ta":"Tamil","te":"Telugu","kn":"Kannada","ml":"Malayalam","bn":"Bengali","mr":"Marathi","hi-Latn-en":"Hinglish","ta-Latn-en":"Tanglish"}
def norm(s):
 s=unicodedata.normalize("NFC",s); s=re.sub(r"[\u200B-\u200D\uFEFF]","",s)
 return re.sub(r"\s+"," ",s).strip().casefold()
def main():
 p=json.loads(DATA.read_text(encoding="utf-8")); labs=json.loads(LABELS.read_text(encoding="utf-8"))
 v=Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8")))
 errors=[]; ids=set(); seen={}; dup=[]; lc=Counter(); sc=Counter(); ic=Counter()
 lm={x["example_id"]:x for x in labs["records"]}
 for i,r in enumerate(p["records"]):
  for e in v.iter_errors(r): errors.append(f"record[{i}] {list(e.absolute_path)}: {e.message}")
  eid=r.get("example_id")
  if eid in ids: errors.append(f"duplicate ID {eid}")
  ids.add(eid); code=r.get("language",{}).get("code")
  if LANGS.get(code)!=r.get("language",{}).get("name"): errors.append(f"{eid}: language metadata mismatch")
  if not r.get("customer_message","").strip() or not r.get("conversation_context","").strip(): errors.append(f"{eid}: empty message/context")
  fp=hashlib.sha256((str(code)+"|"+norm(r.get("conversation_context",""))+"|"+norm(r.get("customer_message",""))).encode()).hexdigest()
  if fp in seen: dup.append({"duplicate":eid,"matches":seen[fp]})
  else: seen[fp]=eid
  lc[code]+=1; sc[r.get("source_type")]+=1; ic[lm.get(eid,{}).get("primary_intent_suggestion","UNLABELLED")]+=1
 if len(lm)!=len(p["records"]): errors.append("label count differs from dataset count")
 report={"records":len(p["records"]),"unique_ids":len(ids),"source_counts":dict(sc),"language_counts":dict(lc),
 "intent_suggestion_counts":dict(ic),"exact_duplicate_pairs":dup,"integrity_errors":errors,"human_reviewed_labels":0,
 "warnings":["All examples are synthetic; no real merchant data supplied yet.","All label suggestions are pending human review.",
 "Exact duplicate checking does not detect semantic or translated duplicates.","Fluent reviewers must verify language naturalness and intent, especially edge cases.",
 "Do not split into development/validation/holdout until review and leakage checks are complete."]}
 OUT.parent.mkdir(parents=True,exist_ok=True); OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
 lines=["# PACT Dataset Quality Report","",f"- Records: **{len(p['records'])}**",f"- Unique IDs: **{len(ids)}**",
 f"- Sources: `{dict(sc)}`",f"- Exact duplicate pairs: **{len(dup)}**",f"- Integrity errors: **{len(errors)}**",
 "- Human-reviewed labels: **0 (all pending)**","","## Language counts","","| Language | Count |","|---|---:|"]
 lines += [f"| {k} | {v} |" for k,v in sorted(lc.items())]
 lines += ["","## Intent suggestion counts","","| Intent | Count |","|---|---:|"]
 lines += [f"| {k} | {v} |" for k,v in sorted(ic.items())]
 lines += ["","## Warnings",""]+[f"- {x}" for x in report["warnings"]]
 if dup: lines += ["","## Exact duplicate candidates",""]+[f"- {x['duplicate']} matches {x['matches']}" for x in dup]
 if errors: lines += ["","## Integrity errors",""]+[f"- {x}" for x in errors]
 MD.write_text("\n".join(lines)+"\n",encoding="utf-8")
 print("Records:",len(p["records"])); print("Unique IDs:",len(ids)); print("Sources:",dict(sc))
 print("Exact duplicate pairs:",len(dup)); print("Integrity errors:",len(errors))
 print("Human-reviewed labels: 0 (pending review)"); print("Report:",MD.relative_to(ROOT))
 return 1 if errors else 0
if __name__=="__main__": raise SystemExit(main())
