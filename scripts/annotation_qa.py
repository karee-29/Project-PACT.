#!/usr/bin/env python3
"""PACT Step 6: single annotator + delayed self-audit QA and gated freeze."""
import argparse,csv,json,hashlib,re,unicodedata
from pathlib import Path
from collections import Counter
from difflib import SequenceMatcher
ROOT=Path(__file__).resolve().parents[1]
ANN=ROOT/'evaluation/annotations/annotation_workspace_v1.json'
RAW=ROOT/'evaluation/raw/orders_expanded_v0.3.json'
CSV=ROOT/'evaluation/annotations/single_annotator_workbook.csv'
REPORT=ROOT/'evaluation/reports/annotation_qa_report.json'
INTENTS=['CONFIRMATION','CANCELLATION','DEFERRED','MODIFICATION','CONDITIONAL','INFORMATIONAL','UNKNOWN']
ENUMS={
'confirmation_status':['EXPLICIT_YES','EXPLICIT_NO','CONDITIONAL_YES','NOT_CONFIRMED','CONFLICTING','NOT_APPLICABLE'],
'cancellation_status':['CANCEL_REQUESTED','NO_CANCELLATION','CANCELLATION_UNCLEAR','NOT_APPLICABLE'],
'ambiguity_level':['NONE','LOW','MEDIUM','HIGH'],
'contradiction':['NONE','WITHIN_MESSAGE','WITH_CONTEXT','CROSS_MESSAGE','POSSIBLE'],
'risk_level':['LOW','MEDIUM','HIGH'],
'language_quality':['NATIVE_NATURAL','ACCEPTABLE_CODE_MIX','AWKWARD_OR_UNNATURAL','INCORRECT_LANGUAGE','NEEDS_NATIVE_REVIEW'],
'review_decision':['ACCEPT','CHANGE_LABEL','ESCALATE','REJECT_EXAMPLE']}
MISSING=['NONE','ADDRESS','PHONE','PINCODE','PRODUCT_VARIANT','QUANTITY','DELIVERY_DATE','PAYMENT_AMOUNT','OTHER']
def norm(s):
 s=unicodedata.normalize('NFC',s).casefold(); s=re.sub(r'[\u200b-\u200d\ufeff]','',s); return re.sub(r'\s+',' ',s).strip()
def load(): return json.loads(ANN.read_text(encoding='utf-8'))
def export_csv():
 d=load(); raw=json.loads(RAW.read_text(encoding='utf-8')); by={x['example_id']:x for x in raw['records']}
 fields=['example_id','language_code','conversation_context','customer_message','suggested_primary_intent','annotator_id','primary_intent','confirmation_status','cancellation_status','ambiguity_level','missing_information','contradiction','risk_level','human_review_required','language_quality','review_decision','rationale','completed_at','self_audit_status','self_audit_primary_intent','self_audit_confirmation_status','self_audit_cancellation_status','self_audit_ambiguity_level','self_audit_missing_information','self_audit_contradiction','self_audit_risk_level','self_audit_human_review_required','self_audit_language_quality','self_audit_review_decision','self_audit_rationale','audited_at','disagreement_found','change_reason','final_primary_intent','final_confirmation_status','final_cancellation_status','final_ambiguity_level','final_missing_information','final_contradiction','final_risk_level','final_human_review_required','final_language_quality','eligibility','exclusion_reason']
 with CSV.open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
  for r in d['records']:
   src=by[r['example_id']]; p=r['primary_annotation']; a=r['self_audit']; q=r['final_review']
   row={'example_id':r['example_id'],'language_code':src['language']['code'],'conversation_context':src['conversation_context'],'customer_message':src['customer_message'],'suggested_primary_intent':r.get('suggested_primary_intent','')}
   row['annotator_id']=p.get('annotator_id') or '';
   for k in ['primary_intent','confirmation_status','cancellation_status','ambiguity_level','missing_information','contradiction','risk_level','human_review_required','language_quality','review_decision','rationale','completed_at']:
    v=p.get(k); row[k]=(';'.join(v) if isinstance(v,list) else (str(v).lower() if isinstance(v,bool) else v or ''))
   row.update({'self_audit_status':a['status'],'self_audit_primary_intent':a['primary_intent'] or '', 'self_audit_confirmation_status':a['confirmation_status'] or '', 'self_audit_cancellation_status':a['cancellation_status'] or '', 'self_audit_ambiguity_level':a['ambiguity_level'] or '', 'self_audit_missing_information':';'.join(a['missing_information']), 'self_audit_contradiction':a['contradiction'] or '', 'self_audit_risk_level':a['risk_level'] or '', 'self_audit_human_review_required':'' if a['human_review_required'] is None else str(a['human_review_required']).lower(), 'self_audit_language_quality':a['language_quality'] or '', 'self_audit_review_decision':a['review_decision'] or '', 'self_audit_rationale':a['rationale'] or '', 'audited_at':a['audited_at'] or '', 'disagreement_found':'' if a['disagreement_found'] is None else str(a['disagreement_found']).lower(), 'change_reason':a['change_reason'] or ''})
   for k,v in q.items():
    if k!='status': row[k]=(';'.join(v) if isinstance(v,list) else (str(v).lower() if isinstance(v,bool) else v or ''))
   w.writerow(row)
 print('CSV exported:',CSV)
def import_csv():
 d=load(); rows={r['example_id']:r for r in d['records']}; count=0
 with CSV.open(newline='',encoding='utf-8-sig') as f:
  for row in csv.DictReader(f):
   if row['example_id'] not in rows: raise ValueError('Unknown example_id: '+row['example_id'])
   r=rows[row['example_id']]; p=r['primary_annotation']; a=r['self_audit']; q=r['final_review']
   for key in ['primary_intent','confirmation_status','cancellation_status','ambiguity_level','contradiction','risk_level','language_quality','review_decision','rationale','completed_at']:
    p[key]=row.get(key,'').strip() or None
   p['annotator_id']=row.get('annotator_id','').strip() or p.get('annotator_id') or 'ANNOTATOR_01'
   p['missing_information']=[x for x in row.get('missing_information','').split(';') if x]
   h=row.get('human_review_required','').strip().lower(); p['human_review_required']=True if h=='true' else False if h=='false' else None
   a['status']=row.get('self_audit_status','').strip() or 'PENDING'
   for key in ['primary_intent','confirmation_status','cancellation_status','ambiguity_level','contradiction','risk_level','language_quality','review_decision','rationale','audited_at','disagreement_found','change_reason']:
    col='self_audit_'+key if key not in ['audited_at','disagreement_found','change_reason'] else key
    val=row.get(col,'').strip(); a[key]= (val.lower()=='true' if key=='disagreement_found' and val else val or None)
   a['missing_information']=[x for x in row.get('self_audit_missing_information','').split(';') if x]
   h=row.get('self_audit_human_review_required','').strip().lower(); a['human_review_required']=True if h=='true' else False if h=='false' else None
   for key in ['final_primary_intent','final_confirmation_status','final_cancellation_status','final_ambiguity_level','final_contradiction','final_risk_level','final_language_quality','eligibility','exclusion_reason']:
    q[key]=row.get(key,'').strip() or None
   q['final_missing_information']=[x for x in row.get('final_missing_information','').split(';') if x]
   h=row.get('final_human_review_required','').strip().lower(); q['final_human_review_required']=True if h=='true' else False if h=='false' else None
   count+=1
 ANN.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8'); print('Imported rows:',count)
def qa(freeze=False):
 d=load(); raw=json.loads(RAW.read_text(encoding='utf-8')); rawrows=raw['records']; errs=[]; pending=[]; audit_mismatch=[]; eligible=[]; review=[]
 for r in d['records']:
  eid=r['example_id']; p=r['primary_annotation']; a=r['self_audit']; q=r['final_review']
  required=['primary_intent','confirmation_status','cancellation_status','ambiguity_level','contradiction','risk_level','human_review_required','language_quality','review_decision','rationale','completed_at']
  miss=[k for k in required if p.get(k) in (None,'')]
  if miss: pending.append(eid+':primary:'+','.join(miss))
  if p.get('primary_intent') and p['primary_intent'] not in INTENTS: errs.append(eid+': invalid primary_intent')
  for k,vals in ENUMS.items():
   if p.get(k) and p[k] not in vals: errs.append(eid+': invalid '+k)
  if any(x not in MISSING for x in p.get('missing_information',[])): errs.append(eid+': invalid missing_information')
  if a.get('status')!='COMPLETED': pending.append(eid+':self_audit_pending')
  else:
   amiss=[k for k in ['primary_intent','confirmation_status','cancellation_status','ambiguity_level','contradiction','risk_level','human_review_required','language_quality','review_decision','audited_at'] if a.get(k) in (None,'')]
   if amiss: pending.append(eid+':self_audit:'+','.join(amiss))
   if a.get('primary_intent') and p.get('primary_intent')!=a.get('primary_intent') and not a.get('change_reason'): audit_mismatch.append(eid+': intent changed without reason')
  if q.get('eligibility') not in ['ELIGIBLE','REVIEW_REQUIRED']: pending.append(eid+':final_review_pending')
  if q.get('eligibility')=='ELIGIBLE':
   if p.get('primary_intent')!=a.get('primary_intent') and not q.get('final_primary_intent'): errs.append(eid+': changed intent requires explicit final intent')
   if p.get('language_quality')=='NEEDS_NATIVE_REVIEW' or a.get('language_quality')=='NEEDS_NATIVE_REVIEW': review.append(eid+': native language review required')
   elif q.get('final_primary_intent') in INTENTS: eligible.append(eid)
   else: errs.append(eid+': eligible record missing final intent')
  else: review.append(eid+': '+(q.get('exclusion_reason') or 'marked review required'))
 # duplicates are candidates only, never automatic exclusions
 dup=[]
 for i,x in enumerate(rawrows):
  sx=norm(x['customer_message'])
  for y in rawrows[i+1:]:
   if x['language']['code']!=y['language']['code']: continue
   sy=norm(y['customer_message'])
   if sx==sy: dup.append({'type':'exact_message','ids':[x['example_id'],y['example_id']]})
   elif min(len(sx),len(sy))>=12 and SequenceMatcher(None,sx,sy).ratio()>=.90: dup.append({'type':'near_duplicate_candidate','ids':[x['example_id'],y['example_id']]})
 ready=not pending and not errs and not audit_mismatch and len(eligible)>0
 report={'workflow':'single_annotator_with_delayed_self_audit','annotator_count':1,'independent_double_annotation':False,'inter_annotator_agreement':None,'regional_language_reviewers':0,'native_language_validation':'not_performed','total_records':len(d['records']),'primary_annotations_complete':len(d['records'])-sum(':primary:' in x for x in pending),'self_audits_completed':sum(r['self_audit']['status']=='COMPLETED' for r in d['records']),'evaluation_eligible_count':len(eligible),'review_required_count':len(d['records'])-len(eligible),'pending_items':pending[:200],'audit_mismatches_without_reason':audit_mismatch,'integrity_errors':errs,'native_review_flags':review[:200],'duplicate_candidates':dup,'freeze_eligible':ready,'notes':['No Cohen\'s Kappa: only one annotator was available.','Delayed self-audit is not independent annotation.','Regional language naturalness has not been validated by native reviewers.','Synthetic examples must not be represented as real merchant conversations.']}
 REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print('Records:',report['total_records']); print('Primary annotations completed:',report['primary_annotations_complete']); print('Self-audits completed:',report['self_audits_completed']); print('Evaluation eligible:',len(eligible)); print('Review required:',report['review_required_count']); print('Pending items:',len(pending)); print('Integrity errors:',len(errs)); print('Freeze eligible:',ready)
 if freeze:
  if not ready: print('FREEZE BLOCKED. Complete annotations, self-audit, final eligibility decisions and resolve errors.'); return 2
  frozen=ROOT/'evaluation/frozen'; frozen.mkdir(parents=True,exist_ok=True)
  by={r['example_id']:r for r in rawrows}; selected=[by[x] for x in eligible]
  (frozen/'orders_evaluation_frozen_v1.json').write_text(json.dumps({'dataset_version':'v1-single-annotator','record_count':len(selected),'records':selected},ensure_ascii=False,indent=2),encoding='utf-8')
  anncopy=[r for r in d['records'] if r['example_id'] in set(eligible)]
  (frozen/'annotation_workspace_v1.json').write_text(json.dumps({'workflow':report['workflow'],'records':anncopy},ensure_ascii=False,indent=2),encoding='utf-8')
  manifest={'record_count':len(selected),'annotation_method':report['workflow'],'annotator_count':1,'independent_double_annotation':False,'inter_annotator_agreement':None,'regional_language_reviewers':0,'native_language_validation':'not_performed','dataset_sha256':hashlib.sha256((frozen/'orders_evaluation_frozen_v1.json').read_bytes()).hexdigest(),'frozen':True}
  (frozen/'freeze_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8'); print('Frozen eligible records:',len(selected))
 return 0
if __name__=='__main__':
 p=argparse.ArgumentParser(); p.add_argument('--export-csv',action='store_true'); p.add_argument('--import-csv',action='store_true'); p.add_argument('--freeze',action='store_true'); a=p.parse_args()
 if a.export_csv: export_csv()
 elif a.import_csv: import_csv()
 else: raise SystemExit(qa(a.freeze))
