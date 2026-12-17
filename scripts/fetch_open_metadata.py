"""Retrieve an independent CC0 OpenAlex metadata snapshot by exact DOI batches.

python scripts/fetch_open_metadata.py --references references/reference-register.csv --output /path/openalex
API authentication, if needed, uses OPENALEX_API_KEY from the environment; keys
are not written to provenance or printed. Requires curl with HTTPS verification.
This enriches identified candidates; it is not a discovery search or screening.
"""
import argparse,csv,json,os,subprocess,time,urllib.parse,hashlib,datetime
from pathlib import Path

def main():
    a=argparse.ArgumentParser();a.add_argument('--references',type=Path,required=True);a.add_argument('--output',type=Path,required=True);args=a.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    with args.references.open(encoding='utf-8',newline='') as f:ds=sorted({r['doi'].strip().lower() for r in csv.DictReader(f) if r['doi']})
    log=[]
    for n,start in enumerate(range(0,len(ds),50)):
        batch=ds[start:start+50];name=f'batch-{n:03d}.json';p=args.output/name
        params={'filter':'doi:'+'|'.join(batch),'per_page':100,'select':'id,doi,title,publication_year,publication_date,type,authorships,open_access,best_oa_location,is_retracted,referenced_works'}
        if os.environ.get('OPENALEX_API_KEY'):params['api_key']=os.environ['OPENALEX_API_KEY']
        if not p.exists():
            url='https://api.openalex.org/works?'+urllib.parse.urlencode(params)
            for attempt in range(3):
                run=subprocess.run(['curl','--fail','--silent','--show-error','--max-time','45',url],capture_output=True)
                if run.returncode==0:break
                if attempt==2:raise SystemExit('OpenAlex retrieval failed for batch '+str(n)+'; inspect access/rate limits, no insecure fallback used.')
                time.sleep(2+attempt)
            data=json.loads(run.stdout);assert data['meta']['count']<=100,'Pagination needed';p.write_bytes(run.stdout);time.sleep(.25)
        data=json.loads(p.read_bytes());log.append({'file':name,'requested_dois':batch,'returned':len(data['results']),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
        if n%10==0:print('Completed batch',n,flush=True)
    (args.output/'provenance.json').write_text(json.dumps({'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':'OpenAlex exact DOI lookups','license':'CC0','documentation':'https://help.openalex.org/api/filtering/','note':'Candidate enrichment only; exact own DOI must be checked because OpenAlex may return secondary DOI matches. No credentials stored. Cached batches retain their original content.','batches':log},indent=2));print('Batches completed',len(log))

if __name__=='__main__':main()
