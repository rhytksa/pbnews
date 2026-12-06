#!/usr/bin/env python3
"""Fetch indexed pancreatobiliary literature using NCBI E-utilities. Never invent results."""
import json, os, re, time, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data/articles.json'
KST=timezone(timedelta(hours=9))
NOW=datetime.now(KST)
SEARCHES={
    'pancreatic': '"pancreatic cancer"[tiab] OR "pancreatic adenocarcinoma"[tiab] OR "PDAC"[tiab] OR "pancreatic neoplasm"[tiab] OR "pancreatic neuroendocrine tumor"[tiab]',
    'biliary': '"cholangiocarcinoma"[tiab] OR "biliary tract cancer"[tiab] OR "gallbladder cancer"[tiab] OR "ampullary cancer"[tiab]',
    'pancreatitis': '"pancreatitis"[tiab] OR "pancreatic necrosis"[tiab] OR "pancreatic exocrine insufficiency"[tiab] OR "pancreatic pseudocyst"[tiab]',
    'cyst': '"IPMN"[tiab] OR "intraductal papillary mucinous neoplasm"[tiab] OR "pancreatic cyst"[tiab] OR "mucinous cystic neoplasm"[tiab]',
    'stone': '"choledocholithiasis"[tiab] OR "cholelithiasis"[tiab] OR "gallstone"[tiab] OR "hepatolithiasis"[tiab] OR "pancreatic duct stone"[tiab]',
    'biliary_disease': '"cholangitis"[tiab] OR "cholecystitis"[tiab] OR "biliary stricture"[tiab] OR "primary sclerosing cholangitis"[tiab] OR "IgG4 cholangitis"[tiab]',
    'ercp': '"ERCP"[tiab] OR "endoscopic retrograde cholangiopancreatography"[tiab] OR "sphincterotomy"[tiab] OR "biliary cannulation"[tiab]',
    'eus': '"endoscopic ultrasound"[tiab] OR "endosonography"[tiab] OR "EUS-BD"[tiab] OR "EUS-GBD"[tiab] OR "EUS-FNB"[tiab] OR "EUS-FNA"[tiab] OR "lumen-apposing metal stent"[tiab]',
    'surgery': '"pancreatectomy"[tiab] OR "pancreaticoduodenectomy"[tiab] OR "cholecystectomy"[tiab] OR "bile duct surgery"[tiab]',
    'diagnostics': '("pancreatic"[tiab] OR "biliary"[tiab] OR "cholangiocarcinoma"[tiab]) AND ("radiomics"[tiab] OR "biomarker"[tiab] OR "liquid biopsy"[tiab] OR "diagnostic imaging"[tiab] OR "MRCP"[tiab])',
    'translational': '("pancreatic"[tiab] OR "biliary"[tiab] OR "cholangiocarcinoma"[tiab]) AND ("organoid"[tiab] OR "genomics"[tiab] OR "transcriptomics"[tiab] OR "animal model"[tiab])',
    'pharma': '("pancreatic"[tiab] OR "biliary"[tiab] OR "pancreatitis"[tiab] OR "cholangitis"[tiab] OR "ERCP"[tiab]) AND ("antibiotics"[tiab] OR "drug therapy"[tiab] OR "NSAIDs"[tiab] OR "ursodeoxycholic acid"[tiab] OR "enzyme replacement"[tiab] OR "chemotherapy"[tiab] OR "dose intensity"[tiab])',
    'guidelines': '("pancreatic"[tiab] OR "biliary"[tiab] OR "pancreatitis"[tiab] OR "ERCP"[tiab] OR "cholangitis"[tiab] OR "gallstone"[tiab]) AND ("guideline"[tiab] OR "consensus"[tiab] OR "position statement"[tiab])'
}
def request(endpoint,params):
    params={**params,'tool':'pb_weekly'}
    if os.environ.get('NCBI_EMAIL'):params['email']=os.environ['NCBI_EMAIL']
    if os.environ.get('NCBI_API_KEY'):params['api_key']=os.environ['NCBI_API_KEY']
    url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'+endpoint+'?'+urllib.parse.urlencode(params)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'PBOncologyWeekly/1.0'}),timeout=25) as r:
                return r.read()
        except Exception:
            if attempt==2:raise
            time.sleep(2**attempt)
def value(node,path):
    child=node.find(path)
    return ''.join(child.itertext()).strip() if child is not None else ''
def parse(article,category):
    c=article.find('./MedlineCitation')
    if c is None:return None
    pmid=value(c,'./PMID')
    paper=c.find('./Article')
    if paper is None or not pmid:return None
    title=value(paper,'./ArticleTitle')
    abstract=' '.join(''.join(n.itertext()).strip() for n in paper.findall('./Abstract/AbstractText'))
    journal=value(paper,'./Journal/Title')
    ids=article.findall('./PubmedData/ArticleIdList/ArticleId')
    doi=next((n.text for n in ids if n.attrib.get('IdType')=='doi' and n.text),'')
    pubdate=value(paper,'./Journal/JournalIssue/PubDate/MedlineDate')
    if not pubdate:
        d=paper.find('./Journal/JournalIssue/PubDate')
        if d is not None:pubdate=' '.join(filter(None,[value(d,'./Year'),value(d,'./Month'),value(d,'./Day')]))
    types=[n.text or '' for n in paper.findall('./PublicationTypeList/PublicationType')]
    t=(title+' '+abstract).lower()
    priority=sum(3 for x in ['randomized','randomised','phase 3','phase iii'] if x in t)
    priority+=sum(2 for x in ['overall survival','progression-free survival','relative dose intensity','dose intensity','neutropenia','febrile neutropenia'] if x in t)
    priority+=sum(3 for x in ['practice guideline','guideline','systematic review','randomized controlled trial'] if x in t)
    priority+=sum(2 for x in ['technical success','clinical success','post-ercp pancreatitis','adverse events','recurrence','diagnostic accuracy'] if x in t)
    priority+=sum(1 for x in ['adverse event','toxicity','second-line','first-line','adjuvant','meta-analysis'] if x in t)
    return {'id':'pmid:'+pmid,'pmid':pmid,'doi':doi,'title':title,'journal':journal,
        'publication_date':pubdate,'category':category,'categories':[category],'abstract':abstract[:9000],
        'publication_types':types,'priority':priority,'pubmed_url':'https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/',
        'doi_url':'https://doi.org/'+doi if doi else '',
        'first_seen':NOW.date().isoformat(),'review':{'status':'unreviewed','design':'','population':'','regimen':'','results':'','limitations':'','clinical_implications':''}}
def main():
    data=json.loads(OUT.read_text(encoding='utf-8'))
    seen={a.get('pmid') for a in data['articles']}
    seen_titles={re.sub(r'[^a-z0-9]','',a.get('title','').lower()) for a in data['articles']}
    seen_doi={a.get('doi','').lower() for a in data['articles'] if a.get('doi')}
    collected=[]
    for category,query in SEARCHES.items():
        ids=json.loads(request('esearch.fcgi',{'db':'pubmed','term':query,'retmode':'json',
            'retmax':100,'sort':'pub date','datetype':'edat','reldate':21}).decode())['esearchresult']['idlist']
        time.sleep(.45)
        if not ids:continue
        root=ET.fromstring(request('efetch.fcgi',{'db':'pubmed','id':','.join(ids),'retmode':'xml'}))
        time.sleep(.45)
        for node in root.findall('./PubmedArticle'):
            a=parse(node,category)
            if not a:continue
            if a['pmid'] in seen or (a['doi'] and a['doi'].lower() in seen_doi):
                for existing in data['articles']+collected:
                    if existing.get('pmid')==a['pmid'] or (a['doi'] and existing.get('doi','').lower()==a['doi'].lower()):
                        tags=existing.setdefault('categories',[existing.get('category')])
                        if category not in tags:tags.append(category)
                        break
                continue
            key=re.sub(r'[^a-z0-9]','',a['title'].lower())
            if key in seen_titles:continue
            seen_titles.add(key)
            seen.add(a['pmid'])
            if a['doi']:seen_doi.add(a['doi'].lower())
            collected.append(a)
    collected.sort(key=lambda a:(a['priority'],a['first_seen']),reverse=True)
    if collected:
        data['articles']=collected+data['articles']
    data['updated_at']=NOW.isoformat(timespec='seconds')
    OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('New papers:',len(collected),'Total:',len(data['articles']))
if __name__=='__main__':main()
