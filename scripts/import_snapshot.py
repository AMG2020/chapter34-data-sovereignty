"""Create a public audit from the private, immutable baseline inputs.

python scripts/import_snapshot.py --workspace /path/to/research/workspace

Expected inputs: work/rayyan-2026-11-30/records.json;
outputs/Chapter34_accelerated_screening/screening_proposals.json;
work/raw/scopus_pilot01_2026-11-08.csv; work/search-log.json;
work/chapter34-dec16-text.txt. This is a one-time BASELINE importer: it refuses
to overwrite an existing screening register. It does not perform screening.
"""
import argparse
import collections
import csv
import hashlib
import json
import re
import unicodedata
from pathlib import Path

def norm(s):return ' '.join(unicodedata.normalize('NFKC',s or '').casefold().split())
def doi(s):return re.sub(r'^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)','',s or '',flags=re.I).strip().casefold()
def writecsv(path,rows,fields):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--workspace',required=True);a=ap.parse_args()
    root=Path(a.workspace);out=Path(__file__).resolve().parent.parent
    target=out/'screening/screening-register.csv'
    if target.exists():raise SystemExit('Refusing to overwrite baseline screening register. Use a new output checkout or reconcile updates explicitly.')
    csv.field_size_limit(10000000)
    recpath=root/'work/rayyan-2026-11-30/records.json';records=json.loads(recpath.read_text())
    props={r['rayyan_id']:r for r in json.loads((root/'outputs/Chapter34_accelerated_screening/screening_proposals.json').read_text())}
    nativepath=root/'work/raw/scopus_pilot01_2026-11-08.csv'
    with nativepath.open(encoding='utf-8-sig',newline='') as f:native=list(csv.DictReader(f))
    refs=[];screen=[];flags=[];groups=collections.defaultdict(list);bib=[];ris=[]
    for i,r in enumerate(records,1):
        rid=f'CH34-{i:06d}';d=doi(r['doi']);match=None
        m=re.fullmatch(r'SC-(\d+)',r['source_id'])
        if m:
            n=int(m[1])-1
            if 0<=n<len(native) and norm(native[n]['Title'])==norm(r['title']):match=native[n]
        if d:groups[d].append(rid)
        url='https://doi.org/'+d if d else r['url']
        ref={'record_id':rid,'source_id':r['source_id'],'title':r['title'],'authors':'; '.join(r['authors']),'year':r['year'],'doi':d,'public_locator':url,'ris_type':r['type'],'native_type':match['Document Type'] if match else '', 'scopus_eid':match['EID'] if match else '', 'snapshot_date':'2026-11-30'}
        refs.append(ref);p=props[r['rayyan_id']]
        screen.append({'record_id':rid,'legacy_rayyan_vote':r['existing_decision'],'legacy_ai_proposal':p.get('proposal',''),'legacy_assessment_method':p.get('method',''),'legacy_assessment_date':p.get('reviewed_date',''),'ta_decision':'','ta_reason':'','ta_reviewer_1':'','ta_reviewer_2':'','ta_adjudicator':'','ta_date':'','full_text_outcome':'','full_text_reason':'','full_text_locator':'','full_text_read':'false','full_text_reviewer_1':'','full_text_reviewer_2':'','full_text_date':'','extraction_complete':'false','appraisal_complete':'false','study_id':'','criteria_version':'A2'})
        if match and (match['Document Type']=='Retracted' or re.search(r'\bretract(?:ion|ed)\b',r['title'],re.I)):
            flags.append({'record_id':rid,'title':r['title'],'doi':d,'native_type':match['Document Type'],'flag_basis':'Native export type or title signal; publisher verification required','verified_status':'unverified'})
        def clean(s):return re.sub(r'[\r\n]+',' ',s or '').strip()
        entry=['TY  - '+r['type'],'ID  - '+rid,'TI  - '+clean(r['title'])]+['AU  - '+clean(x) for x in r['authors']]+['PY  - '+clean(r['year'])]
        if d:entry+=['DO  - '+d]
        if url:entry+=['UR  - '+clean(url)]
        ris.append('\n'.join(entry+['ER  - ']))
        def esc(s):return clean(s).replace('\\','\\textbackslash{}').replace('{','\\{').replace('}','\\}').replace('&','\\&').replace('%','\\%').replace('_','\\_').replace('#','\\#')
        typ={'JOUR':'article','CPAPER':'inproceedings','CHAP':'incollection','BOOK':'book'}.get(r['type'],'misc')
        fields={'title':'{'+esc(r['title'])+'}','author':esc(' and '.join(r['authors'])),'year':esc(r['year']),'doi':esc(d),'url':esc(url)}
        bib.append('@'+typ+'{'+rid+',\n'+',\n'.join('  '+k+' = {'+v+'}' for k,v in fields.items() if v)+'\n}')
    writecsv(out/'references/reference-register.csv',refs,list(refs[0]))
    writecsv(target,screen,list(screen[0]));(out/'references/all-candidates.ris').write_text('\n\n'.join(ris)+'\n');(out/'references/all-candidates.bib').write_text('\n\n'.join(bib)+'\n')
    candidates=[{'doi':d,'record_ids':';'.join(ids),'action':'compare reports; no automatic deletion'} for d,ids in groups.items() if len(ids)>1]
    writecsv(out/'screening/duplicate-candidates.csv',candidates,['doi','record_ids','action'])
    writecsv(out/'screening/retraction-flags.csv',flags,['record_id','title','doi','native_type','flag_basis','verified_status'])
    queries=json.loads((root/'work/search-log.json').read_text())
    for q in queries:
        for k in ['url','results_url']:q.pop(k,None)
    (out/'methods/executed-searches-baseline.json').write_text(json.dumps(queries,ensure_ascii=False,indent=2)+'\n')
    text=(root/'work/chapter34-dec16-text.txt').read_text().splitlines();start=text.index('References');citations=[]
    for n,line in enumerate([x for x in text[start+1:] if x.strip()],1):
        dm=re.search(r'https?://doi.org/([^\s]+)',line);u=re.search(r'https?://[^\s]+',line)
        citations.append({'citation_id':f'CITE-{n:03d}','bibliographic_entry':line,'doi':dm[1] if dm else '', 'public_locator':u[0] if u else '', 'verification_state':'bibliography inventory; substantive source audit required'})
    writecsv(out/'references/chapter-citations.csv',citations,['citation_id','bibliographic_entry','doi','public_locator','verification_state'])
    writecsv(out/'evidence/extraction.csv',[],['record_id','study_id','source_type','study_context','data_type','lifecycle_stage','actors','mechanism','finding','finding_type','support_location','limitation','appraisal_judgement','appraisal_basis','extractor','verifier'])
    writecsv(out/'evidence/claim-register.csv',[],['claim_id','manuscript_section','claim','claim_type','record_ids','source_locations','support_judgement','limitations','verification_state'])
    manifest={'baseline_date':'2026-11-30','amendment_date':'2026-12-16','expected_record_count':len(records),'legacy_rayyan_counts':dict(collections.Counter(r['existing_decision'] for r in records)),'legacy_assessment_methods':dict(collections.Counter(p['method'] for p in props.values())),'native_scopus_records':len(native),'matched_by_stable_id_and_title':sum(bool(r['scopus_eid']) for r in refs),'within_active_snapshot_duplicate_doi_groups':len(candidates),'retraction_signals':len(flags),'final_searches_closed':False,'fresh_rayyan_reconciled':False,'human_screening_verified':False,'native_vosviewer_verified':False,'substantive_citations_verified':False,'source_inputs':[{'name':'Rayyan raw ZIP','sha256':sha(root/'work/rayyan-2026-11-30/raw-export.zip')},{'name':'Scopus native CSV','sha256':sha(nativepath)}]}
    (out/'analysis/status.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(manifest,indent=2))

if __name__=='__main__':main()
