"""Audit reference integrity and refuse an unfinished final release.

python scripts/audit_release.py             # integrity/status audit
python scripts/audit_release.py --final     # final-release gate (nonzero if incomplete)
"""
import argparse
import collections
import csv
import json
from pathlib import Path

def read(p):
    with p.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def audit(root):
    refs=read(root/'references/reference-register.csv');screen=read(root/'screening/screening-register.csv');status=json.loads((root/'analysis/status.json').read_text())
    ids=[r['record_id'] for r in refs];sids=[r['record_id'] for r in screen];errors=[];blocks=[]
    if len(ids)!=len(set(ids)):errors.append('Duplicate reference record IDs')
    if len(sids)!=len(set(sids)):errors.append('Duplicate screening record IDs')
    if set(ids)!=set(sids):errors.append('Reference/screening record ID mismatch')
    if len(refs)!=status['expected_record_count']:errors.append('Reference count differs from manifest')
    unresolved=sum(not r['title'] or not r['authors'] for r in refs)
    if unresolved:blocks.append(f'{unresolved} public reference records lack title or author metadata')
    included=[]
    for r in screen:
        rid=r['record_id'];ta=r['ta_decision'];ft=r['full_text_outcome']
        if ta not in ('advance','exclude'):blocks.append(rid+': title/abstract disposition unclosed');continue
        if not r['ta_reviewer_1'] or not r['ta_reviewer_2'] or not r['ta_date']:blocks.append(rid+': human title/abstract verification absent')
        if r['ta_reviewer_1'] and r['ta_reviewer_1']==r['ta_reviewer_2']:blocks.append(rid+': title/abstract reviewers are not independent identities')
        if ta=='exclude':
            if not r['ta_reason']:blocks.append(rid+': missing title/abstract exclusion reason')
            if ft!='not_applicable':blocks.append(rid+': excluded record needs not_applicable full-text state')
        else:
            if ft not in ('include','exclude','not_retrieved'):blocks.append(rid+': full-text disposition unclosed')
            if not r['full_text_locator'] or not r['full_text_date']:blocks.append(rid+': retrieval/assessment provenance absent')
            if ft in ('include','exclude'):
                if r['full_text_read']!='true':blocks.append(rid+': eligibility claimed without full-text reading')
                if not r['full_text_reviewer_1'] or not r['full_text_reviewer_2']:blocks.append(rid+': human full-text verification absent')
                if r['full_text_reviewer_1'] and r['full_text_reviewer_1']==r['full_text_reviewer_2']:blocks.append(rid+': full-text reviewers are not independent identities')
            if ft=='exclude' and not r['full_text_reason']:blocks.append(rid+': full-text exclusion reason absent')
            if ft=='not_retrieved' and not r['full_text_reason']:blocks.append(rid+': retrieval attempts unrecorded')
            if ft=='include':
                included.append(rid)
                for field in ('extraction_complete','appraisal_complete'):
                    if r[field]!='true':blocks.append(rid+': '+field+' is false')
                if not r['study_id']:blocks.append(rid+': underlying study linkage absent')
    for key in ('final_searches_closed','fresh_rayyan_reconciled','human_screening_verified','native_vosviewer_verified','substantive_citations_verified'):
        if status.get(key) is not True:blocks.append('Release gate: '+key)
    ext=read(root/'evidence/extraction.csv');claims=read(root/'evidence/claim-register.csv');byid={r['record_id']:r for r in ext}
    for rid in included:
        e=byid.get(rid)
        if not e or any(not e.get(k) for k in ('finding','finding_type','support_location','appraisal_judgement','appraisal_basis','extractor','verifier')):blocks.append(rid+': extraction/appraisal row missing required evidence')
    if not included:blocks.append('No final included reports')
    if not claims:blocks.append('Claim-to-source register empty')
    for c in claims:
        if c['verification_state']!='verified' or not c['support_judgement']:blocks.append(c['claim_id']+': claim verification incomplete')
        linked=set(c['record_ids'].split(';'))-{''}
        if not linked.issubset(set(ids)):errors.append(c['claim_id']+': unknown supporting record ID')
    return {'integrity_ok':not errors,'errors':errors,'record_count':len(refs),'ta_closed':sum(r['ta_decision'] in ('advance','exclude') for r in screen),'full_text_included':len(included),'closure_block_count':len(blocks),'closure_block_examples':blocks[:12],'final_release_ready':not errors and not blocks}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--final',action='store_true');ap.add_argument('--root',type=Path,default=Path(__file__).resolve().parent.parent);a=ap.parse_args();r=audit(a.root);print(json.dumps(r,indent=2));raise SystemExit(1 if not r['integrity_ok'] or a.final and not r['final_release_ready'] else 0)
