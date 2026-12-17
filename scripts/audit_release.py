"""Structural audit; does not independently validate scholarly interpretation."""
from pathlib import Path
import csv,json,hashlib,collections,re
R=Path(__file__).resolve().parent.parent
rows=list(csv.DictReader((R/'references/final-bibliography.csv').open()))
read=json.loads((R/'evidence/source-reading-register.json').read_text())
assert len(rows)==len(read)==28
ids={r['source_id'] for r in rows};assert len(ids)==28 and ids=={r['source_id'] for r in read}
assert all(r['disposition']=='retain' and r['review_unit'] and r['appraisal'] for r in read)
assert sum(r['source_type']=='academic report' for r in read)==19
claims=list(csv.DictReader((R/'evidence/claim-register.csv').open()))
assert ids==set(';'.join(r['source_ids'] for r in claims).split(';'))
md=(R/'manuscript/chapter34.md').read_text();assert md.splitlines()[0]=='# From Data Ownership to Data Sovereignty in Digital Agriculture'
assert len([x for x in md.split('## References\n')[1].splitlines() if x.strip()])==28
assert not re.search(r'\b(TODO|TBD|INSERT HERE)\b',md)
assert (R/'references/final-bibliography.ris').read_text().count('ER  -')==28
nodes=list(csv.DictReader((R/'analysis/vosviewer/pilot_author_keywords_map.txt').open(encoding='utf-8-sig'),delimiter='\t'))
nids={x['id'] for x in nodes};edges=[];adj=collections.defaultdict(set)
for line in (R/'analysis/vosviewer/pilot_author_keywords_network.txt').read_text(encoding='utf-8-sig').splitlines():
 a,b,w=line.split('\t');assert a in nids and b in nids and a!=b and float(w)>0
 edges.append(tuple(sorted([a,b])));adj[a].add(b);adj[b].add(a)
assert len(nodes)==402 and len(edges)==len(set(edges))==5366
assert len({n['cluster'] for n in nodes})==11
seen=set();todo=[next(iter(nids))]
while todo:
 a=todo.pop()
 if a not in seen:seen.add(a);todo.extend(adj[a]-seen)
assert seen==nids
manifest=json.loads((R/'SHA256SUMS.json').read_text())
files={str(p.relative_to(R)) for p in R.rglob('*') if p.is_file() and p!=R/'SHA256SUMS.json'}
assert files==set(manifest),'Manifest/file mismatch'
for name,sha in manifest.items():assert hashlib.sha256((R/name).read_bytes()).hexdigest()==sha,name
print(json.dumps({'result':'PASS','retained_sources':len(rows),'academic_reports':19,'claim_contexts':len(claims),'native_nodes':402,'native_links':5366,'clusters':11,'manifest_files':len(manifest),'scope':'Structural integrity; no independent human appraisal or exhaustive candidate screening claimed'},indent=2))
