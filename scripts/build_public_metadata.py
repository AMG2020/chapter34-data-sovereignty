"""Replace private-export citation fields with independently retrieved metadata.

python scripts/build_public_metadata.py --openalex /path/batches --pubmed /path/xml
Run after the private baseline import and PubMed integration. A private copy of
the original full reference register must be retained outside the public repo.
Unresolved titles/authors are left blank; they are not silently reconstructed
from an export with unverified redistribution rights. No abstracts published.
"""
import argparse,csv,json,re,xml.etree.ElementTree as E
from pathlib import Path

def doi(s):return re.sub(r'^https?://(?:dx\.)?doi\.org/','',s or '',flags=re.I).strip().lower()
def title(s):return re.sub(r'\W+','',s or '').casefold().removeprefix('retracted')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--openalex',type=Path,required=True);ap.add_argument('--pubmed',type=Path,required=True);a=ap.parse_args();root=Path(__file__).resolve().parent.parent
    oa={};pmdoi={};pmtitle={};oa_public=[]
    for p in sorted(a.openalex.glob('batch-*.json')):
        for r in json.loads(p.read_text())['results']:
            d=doi(r['doi'])
            if d:oa[d]=r
    for p in sorted(a.pubmed.glob('efetch-*.xml')):
        for art in E.parse(p).getroot():
            pmid=art.findtext('MedlineCitation/PMID') if art.tag=='PubmedArticle' else art.findtext('BookDocument/PMID');path='PubmedData/ArticleIdList/ArticleId' if art.tag=='PubmedArticle' else 'BookDocument/ArticleIdList/ArticleId';ids={x.attrib.get('IdType'):x.text for x in art.findall(path)};d=doi(ids.get('doi'));t=art.find('.//ArticleTitle');t=''.join(t.itertext()) if t is not None else ''
            authors=[]
            for author in art.findall('.//AuthorList/Author'):authors.append(author.findtext('CollectiveName') or ' '.join(filter(None,[author.findtext('ForeName') or author.findtext('Initials'),author.findtext('LastName')])))
            y=art.findtext('.//Journal/JournalIssue/PubDate/Year') or '';m={'title':t,'authors':'; '.join(authors),'year':y,'locator':'https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/','source':'NCBI PubMed EFetch','type':'; '.join(x.text or '' for x in art.findall('.//PublicationType'))}
            if d:pmdoi[d]=m
            pmtitle[title(t)]=m
    path=root/'references/reference-register.csv'
    with path.open(encoding='utf-8',newline='') as f:refs=list(csv.DictReader(f))
    counts={};conflicts=[]
    for r in refs:
        d=doi(r['doi']);oldtitle=r['title'];m=pmdoi.get(d) or pmtitle.get(title(oldtitle));x=oa.get(d)
        if m and title(oldtitle)==title(m['title']):
            vals=(m['title'],m['authors'],m['year'],m['locator'],m['source'],m['type'],'')
        elif x and title(oldtitle)==title(x['title']):
            vals=(x['title'],'; '.join(z['author']['display_name'] for z in x['authorships']),str(x['publication_year']),'https://doi.org/'+d,'OpenAlex CC0 exact DOI and normalised title',x['type'],x['id'])
            oa_public.append({'record_id':r['record_id'],'openalex_id':x['id'],'doi':d,'publication_date':x.get('publication_date'),'is_retracted':x.get('is_retracted'),'oa_url':(x.get('best_oa_location') or {}).get('landing_page_url'),'pdf_url':(x.get('best_oa_location') or {}).get('pdf_url'),'oa_license':(x.get('best_oa_location') or {}).get('license'),'referenced_works':x.get('referenced_works',[])})
        else:
            vals=('','','','https://doi.org/'+d if d else '', 'unresolved public metadata','','')
            if x or m:conflicts.append({'record_id':r['record_id'],'doi':d,'reason':'Identifier match returned a different title; manual report/version check required','candidate_openalex_id':x['id'] if x else ''})
        r['title'],r['authors'],r['year'],r['public_locator'],r['public_metadata_source'],r['public_report_type'],r['openalex_id']=vals
        # Some open author-name fields contain malformed contact-address tokens.
        # Remove those tokens rather than publishing contact details as authors.
        email=re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
        if email.search(r['authors']):
            r['authors']='; '.join(z for z in r['authors'].split('; ') if not email.search(z))
            conflicts.append({'record_id':r['record_id'],'doi':d,'reason':'Malformed email token removed from public author field; verify complete author list against publisher','candidate_openalex_id':r['openalex_id']})
        # Source ID, DOI and EID are identifier crosswalks; native type is not
        # redistributed from the controlled database snapshot.
        r['native_type']='';r['ris_type']='';counts[vals[4]]=counts.get(vals[4],0)+1
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(refs[0]));w.writeheader();w.writerows(refs)
    with (root/'references/metadata-conflicts.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['record_id','doi','reason','candidate_openalex_id']);w.writeheader();w.writerows(conflicts)
    (root/'references/openalex-evidence-links.json').write_text(json.dumps(oa_public,ensure_ascii=False,indent=2)+'\n')
    # A candidate with unresolved metadata remains represented by its ID and DOI.
    ris=[];bib=[]
    def clean(s):return re.sub(r'[\r\n]+',' ',s or '').strip()
    def esc(s):return clean(s).replace('\\','\\textbackslash{}').replace('{','\\{').replace('}','\\}').replace('&','\\&').replace('%','\\%').replace('_','\\_').replace('#','\\#')
    for r in refs:
        fields=['TY  - GEN','ID  - '+r['record_id']]
        for k,tag in [('title','TI'),('year','PY'),('doi','DO'),('public_locator','UR')]:
            if r[k]:fields.append(tag+'  - '+clean(r[k]))
        for author in filter(None,r['authors'].split('; ')):fields.append('AU  - '+clean(author))
        fields.append('N1  - Candidate reference; eligibility not established. Metadata source: '+r['public_metadata_source']);ris.append('\n'.join(fields+['ER  - ']))
        fs={'title':('{'+esc(r['title'])+'}') if r['title'] else '', 'author':esc(r['authors'].replace('; ',' and ')),'year':esc(r['year']),'doi':esc(r['doi']),'url':esc(r['public_locator']),'note':'Candidate; '+esc(r['public_metadata_source'])};bib.append('@misc{'+r['record_id']+',\n'+',\n'.join('  '+k+' = {'+v+'}' for k,v in fs.items() if v)+'\n}')
    (root/'references/all-candidates.ris').write_text('\n\n'.join(ris)+'\n');(root/'references/all-candidates.bib').write_text('\n\n'.join(bib)+'\n')
    (root/'analysis/public-metadata-audit.json').write_text(json.dumps({'counts':counts,'title_conflicts':len(conflicts),'raw_openalex_provenance':json.loads((a.openalex/'provenance.json').read_text()),'note':'OpenAlex and PubMed bibliographic enrichment does not constitute source reading or eligibility review.'},indent=2)+'\n');print(json.dumps({'counts':counts,'title_conflicts':len(conflicts)},indent=2))

if __name__=='__main__':main()
