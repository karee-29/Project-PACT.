import json,re,unicodedata,hashlib,argparse,shutil
from pathlib import Path
from collections import Counter
from difflib import SequenceMatcher
R=Path(__file__).resolve().parents[1]; A=R/"evaluation/annotations/annotation_workspace_v1.json"; D=R/"evaluation/raw/orders_expanded_v0.3.json"; O=R/"evaluation/reports/annotation_qa_report.json"
def norm(s):
 s=unicodedata.normalize("NFC",s).casefold(); s=re.sub(r"[\u200B-\u200D\uFEFF]","",s); return re.sub(r"\s+"," ",s).strip()
def kappa(a,b):
 n=len(a)
 if not n:return None
 c1=Counter(a); c2=Counter(b); labels=set(a)|set(b); po=sum(x==y for x,y in zip(a,b))/n; pe=sum(c1[x]*c2[x] for x in labels)/(n*n)
 return 1.0 if pe==1 and po==1 else (0.0 if pe==1 else (po-pe)/(1-pe))
def main():
 p=argparse.ArgumentParser(); p.add_argument("--freeze",action="store_true"); args=p.parse_args()
 ann=json.loads(A.read_text(encoding="utf-8")); data=json.loads(D.read_text(encoding="utf-8")); rows=ann["records"]
 pending=[]; errs=[]; disagreements=[]; a1=[]; a2=[]
 for r in rows:
  for who in ("annotator_1","annotator_2"):
   x=r[who]
   if not x["annotator_id"] or not x["completed_at"] or not x["primary_intent"] or not x["review_decision"]: pending.append(r["example_id"]+":"+who)
   elif x["primary_intent"] not in ann["taxonomy"]["primary_intent"]: errs.append(r["example_id"]+": invalid intent")
  x,y=r["annotator_1"],r["annotator_2"]
  if x["primary_intent"] and y["primary_intent"]:
   a1.append(x["primary_intent"]); a2.append(y["primary_intent"])
   if x["primary_intent"]!=y["primary_intent"] and r["adjudication"]["status"]!="ADJUDICATED": disagreements.append(r["example_id"])
  z=r["adjudication"]
  if z["status"]!="ADJUDICATED" or not z["adjudicator_id"] or not z["final_primary_intent"] or z["final_language_quality"] not in ["NATIVE_NATURAL","ACCEPTABLE_CODE_MIX","AWKWARD_OR_UNNATURAL","INCORRECT_LANGUAGE"]: pending.append(r["example_id"]+":adjudication/languageQA")
 dup=[]; rec=data["records"]
 for i,x in enumerate(rec):
  sx=norm(x["customer_message"])
  for y in rec[i+1:]:
   if x["language"]["code"]!=y["language"]["code"]: continue
   sy=norm(y["customer_message"])
   if sx==sy: dup.append({"type":"exact_message","ids":[x["example_id"],y["example_id"]]})
   elif min(len(sx),len(sy))>=12 and SequenceMatcher(None,sx,sy).ratio()>=.90: dup.append({"type":"near_duplicate_candidate","ids":[x["example_id"],y["example_id"]]})
 agreement={"n":len(a1),"observed_agreement":sum(x==y for x,y in zip(a1,a2))/len(a1) if a1 else None,"cohens_kappa":kappa(a1,a2)}
 eligible=not pending and not errs and not disagreements
 report={"records":len(rows),"pending_items":len(pending),"pending_examples":pending[:100],"unadjudicated_disagreements":disagreements,"agreement_primary_intent":agreement,"duplicate_candidates":dup,"integrity_errors":errs,"freeze_eligible":eligible,"human_reviewed_labels":len(a1),"notes":["Agreement is calculated only from completed independent human annotations.","Near-duplicate matches require human confirmation; no automatic deletion.","Language quality requires fluent human review."]}
 O.parent.mkdir(parents=True,exist_ok=True); O.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
 print("Records:",len(rows)); print("Pending items:",len(pending)); print("Completed independent pairs:",len(a1)); print("Agreement:",agreement if a1 else "not calculable yet"); print("Duplicate candidates:",len(dup)); print("Freeze eligible:",eligible)
 if args.freeze:
  if not eligible: print("FREEZE BLOCKED: finish annotation, adjudication and language QA."); return 2
  f=R/"evaluation/frozen"; f.mkdir(parents=True,exist_ok=True)
  shutil.copy2(D,f/"orders_evaluation_frozen_v1.json"); shutil.copy2(A,f/"annotation_workspace_v1.json")
  manifest={"record_count":len(rows),"dataset_sha256":hashlib.sha256((f/"orders_evaluation_frozen_v1.json").read_bytes()).hexdigest(),"annotation_sha256":hashlib.sha256((f/"annotation_workspace_v1.json").read_bytes()).hexdigest(),"frozen":True}
  (f/"freeze_manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8"); print("Frozen.")
 return 0
if __name__=="__main__": raise SystemExit(main())
