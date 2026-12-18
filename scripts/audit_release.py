"""Structural and reproducibility checks, not validation of scholarly interpretation."""
from pathlib import Path
import csv,json,re,hashlib,collections,zipfile
R=Path(__file__).resolve().parent.parent
b=list(csv.DictReader((R/'references/final-bibliography.csv').open()));rr=json.loads((R/'evidence/source-reading-register.json').read_text());idx=json.loads((R/'evidence/source-index.json').read_text());matrix=list(csv.DictReader((R/'evidence/whole-corpus-evidence-matrix.csv').open()));claims=list(csv.DictReader((R/'evidence/claim-register.csv').open()))
assert len(b)==len(rr)==len(idx)==len(matrix)==len(claims)==70
ids={x['source_id'] for x in b};assert len(ids)==70
for group in [rr,matrix]:assert {x['source_id'] for x in group}==ids
assert {x['source_ids'] for x in claims}==ids
assert all(x['disposition']=='retain' and x['review_unit'] and x['appraisal'] and x['finding'] for x in rr)
assert collections.Counter(x['source_type'] for x in rr)=={'academic report':35,'primary instrument or guidance':34,'primary software documentation':1}
assert all(x['recommendation_ids'] and x['chapter_sections'] for x in matrix)
recs=list(csv.DictReader((R/'evidence/recommendation-register.csv').open()));assert {x['recommendation_id'] for x in recs}=={f'R{i}' for i in range(1,8)}
md=(R/'manuscript/chapter34.md').read_text();assert md.splitlines()[0]=='# From Data Ownership to Data Sovereignty in Digital Agriculture and Agri-Omics: A Multilevel Governance Framework'
refs=[x for x in md.split('## References\n')[1].splitlines() if x.strip()];assert len(refs)==70 and set(refs)=={x['bibliographic_entry'] for x in b}
assert len(re.findall(r'^Figure 34\.\d+\.',md,re.M))==4
assert len(re.findall(r'^Table 34\.\d+\.',md,re.M))==3
assert not re.search(r'\b(TODO|TBD|INSERT HERE)\b|\[@',md)
assert (R/'references/final-bibliography.ris').read_text().count('ER  -')==70
assert (R/'references/final-bibliography.bib').read_text().count('@misc{')==70
n=list(csv.DictReader((R/'analysis/vosviewer-clean/clean_map.txt').open(encoding='utf-8-sig'),delimiter='\t'));ni={x['id'] for x in n};edges=set();adj=collections.defaultdict(set)
for line in (R/'analysis/vosviewer-clean/clean_network.txt').read_text(encoding='utf-8-sig').splitlines():
 a,b,w=line.split('\t');assert a in ni and b in ni and a!=b and float(w)>0;p=tuple(sorted([a,b]));assert p not in edges;edges.add(p);adj[a].add(b);adj[b].add(a)
assert len(n)==395 and len(edges)==5058 and len({x['cluster'] for x in n})==12
remaining=ni.copy();components=[]
while remaining:
 seen=set();todo=[next(iter(remaining))]
 while todo:
  x=todo.pop()
  if x not in seen:seen.add(x);todo.extend(adj[x]-seen)
 remaining-=seen;components.append(len(seen))
assert sum(components)==395
for name in ['vosviewer-landscape','agriomics-governance-chain','accountable-sovereignty-architecture','crop-genomics-decision-flow']:
 for ext in ['svg','pdf','png']:assert (R/'figures'/(name+'.'+ext)).stat().st_size>1000
with zipfile.ZipFile(R/'manuscript/chapter34.docx') as z:
 xml=z.read('word/document.xml').decode();assert ':::box' not in xml and '[@' not in xml;assert xml.count('<pic:pic>')==4
manifest=json.loads((R/'SHA256SUMS.json').read_text());files={str(p.relative_to(R)) for p in R.rglob('*') if p.is_file() and p!=R/'SHA256SUMS.json' and '__pycache__' not in p.parts};assert files==set(manifest),'manifest inventory differs'
for name,sha in manifest.items():assert hashlib.sha256((R/name).read_bytes()).hexdigest()==sha,name
print(json.dumps({'result':'PASS','retained_sources':70,'academic_reports':35,'primary_or_practice_sources':34,'software_manuals':1,'matrix_rows':70,'recommendations':7,'publication_figures':4,'native_nodes':395,'native_links':5058,'native_clusters':12,'component_sizes':sorted(components,reverse=True),'manifest_files':len(manifest),'scope':'Structural integrity only; no independent human appraisal or exhaustive candidate screening implied'},indent=2))
