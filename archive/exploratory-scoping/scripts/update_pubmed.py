"""Execute and archive the agreed PubMed update. Raw XML stays outside the public repo.

Usage: python scripts/update_pubmed.py --output /private/research/update --cutoff 2026-12-16
No third-party packages or API key required. Does not screen retrieved records.
"""
import argparse
import datetime as dt
import hashlib
import json
import subprocess
import time
import urllib.parse
import urllib.request
from pathlib import Path

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);ap.add_argument('--cutoff',required=True);ap.add_argument('--transport',choices=['urllib','curl'],default='urllib')
    args=ap.parse_args();cutoff=dt.date.fromisoformat(args.cutoff);out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    ag='(agricultur*[Title/Abstract] OR farming[Title/Abstract] OR farmer*[Title/Abstract] OR agriomic*[Title/Abstract] OR agriomics[Title/Abstract] OR "smart farm*"[Title/Abstract] OR "digital farm*"[Title/Abstract] OR "precision agricultur*"[Title/Abstract] OR ((crop*[Title/Abstract] OR soil[Title/Abstract] OR microbiom*[Title/Abstract] OR genomic*[Title/Abstract] OR phenomic*[Title/Abstract]) AND (agricultur*[Title/Abstract] OR farm*[Title/Abstract] OR breeding[Title/Abstract])))'
    gov='('+' OR '.join('"'+s+'"[Title/Abstract]' for s in ['data ownership','data sovereignt*','data governance','data privacy','data protection','farmer control','data stewardship','data sharing','benefit sharing','benefit-sharing','indigenous data'])+')'
    query=ag+' AND '+gov+' AND ("2000/01/01"[Date - Publication] : "'+cutoff.strftime('%Y/%m/%d')+'"[Date - Publication])'
    def get(endpoint,params):
        url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'+endpoint+'?'+urllib.parse.urlencode(params)
        for attempt in range(3):
            try:
                if args.transport=='curl':
                    return subprocess.run(['curl','--fail','--silent','--show-error','--max-time','45',url],check=True,capture_output=True).stdout
                with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Chapter34Reproducibility/0.1'}),timeout=45) as f:return f.read()
            except Exception:
                if attempt==2:raise
                time.sleep(1+attempt)
    raw=get('esearch.fcgi',{'db':'pubmed','term':query,'retmax':9999,'retmode':'json'});(out/'esearch.json').write_bytes(raw)
    res=json.loads(raw)['esearchresult'];ids=res['idlist'];assert len(ids)==int(res['count']), 'Incomplete result set; batch retrieval required'
    hashes={'esearch.json':hashlib.sha256(raw).hexdigest()}
    for start in range(0,len(ids),150):
        time.sleep(0.4)
        data=get('efetch.fcgi',{'db':'pubmed','id':','.join(ids[start:start+150]),'retmode':'xml'})
        name=f'efetch-{start:05d}.xml';(out/name).write_bytes(data);hashes[name]=hashlib.sha256(data).hexdigest()
    log={'id':'PUBMED-UPDATE-A2','execution_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'transport':args.transport,'cutoff':cutoff.isoformat(),'query':query,'query_translation':res.get('querytranslation'),'warnings':res.get('warninglist'),'count':int(res['count']),'retrieved_ids':ids,'sha256':hashes,'change_from_pilot':'Replaces unsupported quoted agri-omic wildcard with explicit agriomics; retains agriomic wildcard. Update cutoff changed. An intermediate agri omics quoted phrase was also rejected by PubMed and removed before this run. This is not a pure date-only rerun.','screening_completed':False}
    (out/'search-log.json').write_text(json.dumps(log,indent=2));print(json.dumps({'count':len(ids),'output':str(out),'warnings':res.get('warninglist')},indent=2))

if __name__=='__main__':main()
