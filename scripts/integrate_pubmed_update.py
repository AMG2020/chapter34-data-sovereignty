"""Append previously unidentified PubMed update records, preserving existing IDs.

python scripts/integrate_pubmed_update.py --xml-directory /path/pubmed-final-update
The input directory contains the complete ESearch log and EFetch XML batches.
Abstracts are not written into the public repository. DOI/title matches are
reported for manual reconciliation, not automatically deleted.
"""
import argparse,csv,hashlib,json,re,xml.etree.ElementTree as E
from pathlib import Path

def read(p):
    with p.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def write(p,rows,fields):
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--xml-directory',type=Path,required=True);a=ap.parse_args();root=Path(__file__).resolve().parent.parent
    refs=read(root/'references/reference-register.csv');screen=read(root/'screening/screening-register.csv');log=json.loads((a.xml_directory/'search-log.json').read_text())
    bydoi={r['doi'].lower():r for r in refs if r['doi']};bytitle={re.sub(r'\W+','',r['title']).casefold():r for r in refs};sourceids={r['source_id'] for r in refs};seen=set();matches=[];added=[]
    newstart=max(int(r['record_id'].split('-')[1]) for r in refs)+1
    for f in sorted(a.xml_directory.glob('efetch-*.xml')):
        for article in E.parse(f).getroot():
            pmid=article.findtext('MedlineCitation/PMID') if article.tag=='PubmedArticle' else article.findtext('BookDocument/PMID');assert pmid and pmid not in seen;seen.add(pmid)
            # Baseline source identifiers for PubMed are source-row IDs, so DOI/title
            # linkage remains explicit instead of assuming PM-source-id equals PMID.
            idpath='PubmedData/ArticleIdList/ArticleId' if article.tag=='PubmedArticle' else 'BookDocument/ArticleIdList/ArticleId'
            ids={x.attrib.get('IdType'):x.text for x in article.findall(idpath)};d=(ids.get('doi') or '').lower();t=article.find('.//ArticleTitle');title=''.join(t.itertext()) if t is not None else ''
            prior=bydoi.get(d) if d else None
            if not prior:prior=bytitle.get(re.sub(r'\W+','',title).casefold())
            if prior:
                matches.append({'pmid':pmid,'record_id':prior['record_id'],'basis':'exact DOI' if d and d==prior['doi'].lower() else 'normalised title','title_consistent':str(re.sub(r'\W+','',title).casefold()==re.sub(r'\W+','',prior['title']).casefold()).lower()});continue
            source='PMID-'+pmid
            if source in sourceids:continue
            rid=f'CH34-{newstart:06d}';newstart+=1;authors=[]
            for author in article.findall('.//AuthorList/Author'):
                collective=author.findtext('CollectiveName');authors.append(collective or ', '.join(filter(None,[author.findtext('LastName'),author.findtext('ForeName') or author.findtext('Initials')])))
            date=article.find('.//Journal/JournalIssue/PubDate');year=date.findtext('Year') if date is not None else ''
            if not year and date is not None:year=(re.search(r'\d{4}',date.findtext('MedlineDate') or '') or [''])[0]
            row={k:'' for k in refs[0]};row.update(record_id=rid,source_id=source,title=title,authors='; '.join(authors),year=year or '',doi=d,public_locator='https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/',ris_type='JOUR' if article.tag=='PubmedArticle' else 'CHAP',snapshot_date='2026-12-16');refs.append(row)
            s={k:'' for k in screen[0]};s.update(record_id=rid,legacy_rayyan_vote='Not in baseline',legacy_assessment_method='New PubMed candidate; no final adjudication',full_text_read='false',extraction_complete='false',appraisal_complete='false',criteria_version='A2');screen.append(s);added.append({'record_id':rid,'pmid':pmid,'doi':d,'title':title})
    assert seen==set(log['retrieved_ids']), 'Downloaded XML PMID set differs from ESearch set'
    write(root/'references/reference-register.csv',refs,list(refs[0]));write(root/'screening/screening-register.csv',screen,list(screen[0]))
    write(root/'screening/pubmed-update-matches.csv',matches,['pmid','record_id','basis','title_consistent']);write(root/'screening/pubmed-update-additions.csv',added,['record_id','pmid','doi','title'])
    status=json.loads((root/'analysis/status.json').read_text());status['baseline_record_count']=status.get('baseline_record_count',status['expected_record_count']);status['expected_record_count']=len(refs);status['pubmed_update']={'retrieved':len(seen),'new_candidates':len(added),'matched_to_baseline':len(matches),'cutoff':log['cutoff'],'query_warnings':log['warnings']};(root/'analysis/status.json').write_text(json.dumps(status,indent=2)+'\n')
    (root/'methods/executed-pubmed-update.json').write_text(json.dumps(log,indent=2)+'\n');print(json.dumps(status['pubmed_update'],indent=2))

if __name__=='__main__':main()
