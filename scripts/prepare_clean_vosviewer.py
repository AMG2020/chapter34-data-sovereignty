"""Apply a conservative keyword thesaurus, then build a fractional network for VOSviewer.
Raw Scopus export requires lawful database access and is not distributed.
"""
from pathlib import Path
import csv,collections,itertools,json,hashlib,argparse
R=Path(__file__).resolve().parent.parent
ALIASES={'iot':'internet of things','internet of things (iot)':'internet of things','internet of things(iot)':'internet of things','artificial intelligence (ai)':'artificial intelligence','artificial intelligence(ai)':'artificial intelligence','benefit-sharing':'benefit sharing','smart contracts':'smart contract','machine-learning':'machine learning','deep-learning':'deep learning','big-data':'big data','data-sharing':'data sharing','data-governance':'data governance','data-ownership':'data ownership','data-sovereignty':'data sovereignty','digital farming':'digital agriculture','federated learning (fl)':'federated learning','federated-learning':'federated learning','internet-of-things':'internet of things'}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--scopus-csv',type=Path,required=True);args=ap.parse_args();csv.field_size_limit(10000000)
 rows=list(csv.DictReader(args.scopus_csv.open(encoding='utf-8-sig')));docs=[];changes=collections.Counter()
 for row in rows:
  labels={x.strip().casefold() for x in row['Author Keywords'].split(';') if x.strip()};clean=set()
  for label in labels:
   target=ALIASES.get(label,label);clean.add(target)
   if target!=label:changes[label]+=1
  docs.append(clean)
 freq=collections.Counter(x for d in docs for x in d);labels=sorted((x for x,n in freq.items() if n>=5),key=lambda x:(-freq[x],x));ids={x:i+1 for i,x in enumerate(labels)};edges=collections.defaultdict(float)
 for d in docs:
  kept=sorted(ids[x] for x in d if x in ids)
  if len(kept)>1:
   for pair in itertools.combinations(kept,2):edges[pair]+=1/(len(kept)-1)
 out=R/'analysis/vosviewer-clean';out.mkdir(exist_ok=True,parents=True)
 with (out/'thesaurus.txt').open('w',newline='') as f:
  w=csv.writer(f,delimiter='\t');w.writerow(['label','replace by']);w.writerows(sorted(ALIASES.items()))
 with (out/'input_map.txt').open('w',newline='') as f:
  w=csv.writer(f,delimiter='\t');w.writerow(['id','label','weight<Occurrences>']);w.writerows((ids[x],x,freq[x]) for x in labels)
 with (out/'input_network.txt').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows((a,b,format(w,'.12g')) for (a,b),w in sorted(edges.items()))
 log={'source_records':len(rows),'source_sha256':hashlib.sha256(args.scopus_csv.read_bytes()).hexdigest(),'with_keywords':sum(bool(d) for d in docs),'without_keywords':sum(not d for d in docs),'unique_clean_labels':len(freq),'minimum_occurrences':5,'nodes':len(labels),'edges':len(edges),'counting':'For each record with m selected unique canonical keywords, assign 1/(m-1) to every unordered pair; occurrence weights are document counts. Three unchanged native pair weights independently reproduce this formula.','thesaurus_stage':'Explicit Python preprocessing before native VOSviewer graph import; not a claim of a new native bibliographic CSV import.','no_semantic_merging':'Broad labels such as smart farming and precision agriculture remain separate. Bare ai and fl are retained because they can be ambiguous.','changed_document_counts':dict(changes),'native_layout_requested':{'attraction':2,'repulsion':1,'resolution':1,'min_cluster_size':5,'merge_small_clusters':True},'source_is_eligible_corpus':False}
 (out/'preprocessing.json').write_text(json.dumps(log,indent=2)+'\n');print(json.dumps({k:log[k] for k in ['source_records','unique_clean_labels','nodes','edges']}))
if __name__=='__main__':main()
