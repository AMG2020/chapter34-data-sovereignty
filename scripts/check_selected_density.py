from pathlib import Path
import sys,json,csv,re,collections,itertools,hashlib,argparse,os
release=Path(__file__).resolve().parent.parent
if os.environ.get('CH34_VENDOR'):sys.path.insert(0,os.environ['CH34_VENDOR'])
sys.path.insert(0,str(release/'scripts'))
ap=argparse.ArgumentParser();ap.add_argument('--scopus-csv',type=Path,required=True);args=ap.parse_args()
import networkx as nx
from prepare_clean_vosviewer import ALIASES
sources=json.loads((release/'evidence/source-index.json').read_text());csv.field_size_limit(10000000)
raw=args.scopus_csv;rows=list(csv.DictReader(raw.open(encoding='utf-8-sig')))
def doi(s):return re.sub(r'^https?://(?:dx\.)?doi.org/','',s.strip().lower()).rstrip('.')
read=json.loads((release/'evidence/source-reading-register.json').read_text());academic={r['citation_key'] for r in read if r['source_type']=='academic report'}
bydoi={doi(s['doi']):s for k,s in sources.items() if s.get('doi') and k in academic};matched=[]
for row in rows:
 if doi(row.get('DOI','')) in bydoi:
  s=bydoi[doi(row['DOI'])];keys={ALIASES.get(k.strip().casefold(),k.strip().casefold()) for k in row['Author Keywords'].split(';') if k.strip()};matched.append((s,row,keys))
freq=collections.Counter(k for _,_,ks in matched for k in ks);kept={k for k,n in freq.items() if n>=2};g=nx.Graph();g.add_nodes_from(kept)
for _,_,ks in matched:
 for a,b in itertools.combinations(sorted(ks & kept),2):g.add_edge(a,b)
components=sorted((len(c) for c in nx.connected_components(g)),reverse=True)
report={'status':'coverage diagnostic for the completed70-source corpus; metadata incomplete for a complete academic-subset map','academic_reports':len(academic),'registered_sources':len(sources),'matched_by_exact_doi_in_existing_scopus_export':len(matched),'matched_with_author_keywords':sum(bool(ks) for _,_,ks in matched),'minimum_occurrences':2,'nodes':len(g),'edges':g.number_of_edges(),'component_sizes':components,'isolates':len(list(nx.isolates(g))),'density':nx.density(g),'not_a_final_subset_test':'Sources absent from the broad export require verified author-keyword metadata before final testing; absence is not zero keywords. No author-created keywords substituted.','figure_decision':'Use cleaned broad Scopus map for orientation and the whole-corpus matrix for synthesis; the available metadata do not support a complete selected-literature map. Node and cluster counts are descriptive diagnostics, not targets for tuning.','raw_scopus_sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'keyword_counts':dict(freq.most_common()),'matched_sources':[{'source_id':s['source_id'],'doi':row['DOI'],'author_keywords_present':bool(ks)} for s,row,ks in matched]}
out=release/'analysis/selected-corpus-density';out.mkdir(exist_ok=True);(out/'coverage-density.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:report[k] for k in ['registered_sources','matched_by_exact_doi_in_existing_scopus_export','matched_with_author_keywords','nodes','edges','component_sizes','isolates','figure_decision']},indent=2))
