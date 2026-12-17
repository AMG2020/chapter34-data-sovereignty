"""Reconcile a fresh private Rayyan RIS export without overwriting final reviews.

python scripts/reconcile_rayyan.py --baseline-json /private/baseline/records.json \
    --current-ris /private/current/articles.ris --raw-zip /private/current/raw-export.zip \
    --date 2026-12-17

Original notes and reviewer contact details stay private. This command verifies
record IDs/metadata, adds current vote fields and records changes. It never turns
an owner vote into independent human adjudication or full-text inclusion.
"""
import argparse,collections,csv,hashlib,json,re
from pathlib import Path

def readcsv(p):
    with p.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def writecsv(p,rs,fields):
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rs)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--baseline-json',type=Path,required=True);ap.add_argument('--current-ris',type=Path,required=True);ap.add_argument('--raw-zip',type=Path,required=True);ap.add_argument('--date',required=True);a=ap.parse_args();root=Path(__file__).resolve().parent.parent
    old=json.loads(a.baseline_json.read_text());oldby={r['rayyan_id']:r for r in old};new={}
    for block in re.split(r'\n\s*\n',a.current_ris.read_text().strip()):
        fields=collections.defaultdict(list);tag=None
        for line in block.splitlines():
            m=re.match(r'^([A-Z0-9]{2})  -\s?(.*)$',line)
            if m:tag=m[1];fields[tag].append(m[2])
            elif tag and line.strip():fields[tag][-1]+=' '+line.strip()
        val=lambda k:' '.join(fields[k]);rid=val('AN').removeprefix('rayyan-');note=val('N1');v=re.search(r'RAYYAN-INCLUSION: (.*?)(?: \| |$)',note);votes=dict(re.findall(r'"([^"]+)"=>"([^"]+)"',v[1])) if v else {}
        assert rid and rid not in new,'Duplicate/missing Rayyan ID'
        new[rid]={'title':val('TI'),'doi':val('DO'),'abstract':val('AB'),'votes':votes}
    assert set(new)==set(oldby),'Record IDs changed: explicit additions/removals reconciliation required before update'
    assert all(all(new[k][field]==oldby[k][field] for field in ('title','doi','abstract')) for k in new),'Bibliographic text changed: inspect before updating'
    counts=collections.Counter();changes=[];vote_counts=collections.Counter();public={}
    for n,oldrow in enumerate(old,1):
        rid=oldrow['rayyan_id'];record_id=f'CH34-{n:06d}';votes=new[rid]['votes'];values=set(votes.values());vote_counts[len(votes)]+=1
        current=next(iter(values)) if len(values)==1 else 'Conflict' if len(values)>1 else 'Undecided';counts[current]+=1
        public[record_id]={'current_rayyan_vote':current,'current_rayyan_snapshot':a.date,'current_rayyan_vote_count':str(len(votes))}
        if current!=oldrow['existing_decision']:changes.append({'record_id':record_id,'baseline_vote':oldrow['existing_decision'],'current_vote':current,'snapshot_date':a.date})
    p=root/'screening/screening-register.csv';screen=readcsv(p)
    for row in screen:row.update(public.get(row['record_id'],{'current_rayyan_vote':'Not in Rayyan baseline','current_rayyan_snapshot':a.date,'current_rayyan_vote_count':'0'}))
    writecsv(p,screen,list(screen[0]));writecsv(root/'screening/rayyan-decision-changes.csv',changes,['record_id','baseline_vote','current_vote','snapshot_date'])
    audit={'snapshot_date':a.date,'active_records':len(new),'identifier_sets_equal':True,'bibliographic_changes':0,'current_vote_counts':dict(counts),'additional_decisions':len(changes),'records_by_number_of_reviewer_votes':dict(vote_counts),'raw_export_sha256':hashlib.sha256(a.raw_zip.read_bytes()).hexdigest(),'independent_human_screening_established':False,'full_text_eligibility_established':False,'cloud_writeback':False}
    (root/'analysis/rayyan-reconciliation.json').write_text(json.dumps(audit,indent=2)+'\n');s=json.loads((root/'analysis/status.json').read_text());s['fresh_rayyan_reconciled']=True;s['current_rayyan_snapshot']=a.date;s['current_rayyan_counts']=dict(counts);(root/'analysis/status.json').write_text(json.dumps(s,indent=2)+'\n');print(json.dumps(audit,indent=2))

if __name__=='__main__':main()
