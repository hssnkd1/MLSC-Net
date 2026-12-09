"""Acquire open anatomical reference files from the official Figshare API.
No restricted files, credentials, or patient-level output are committed.
"""
import hashlib,json,shutil
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
from download_data import ROOT

ARTICLES=(26403565,26403262,26403442)
MAX_FILE=150*1024*1024
def get(url):
    return urlopen(Request(url,headers={'User-Agent':'MLSC-Net open research acquisition'}),timeout=60)

def main():
    dest=ROOT/'data'/'raw'/'figshare';dest.mkdir(parents=True,exist_ok=True)
    records=[]
    for article in ARTICLES:
        result={'article':article,'files':[]}
        try:
            with get(f'https://api.figshare.com/v2/articles/{article}') as r:
                meta=json.load(r)
            if not meta.get('is_public',False) or meta.get('is_embargoed') or meta.get('is_confidential'):
                result['status']='not_confirmed_open';records.append(result);continue
            result['doi']=meta.get('doi')
            result['license']=meta.get('license')
            for f in meta.get('files',[]):
                entry={'id':f['id'],'size':f.get('size'),'extension':Path(f['name']).suffix.lower()}
                if f.get('size',MAX_FILE+1)>MAX_FILE:
                    entry['status']='size_limit';result['files'].append(entry);continue
                if not f.get('downloadUrl') or not f.get('supplied_md5'):
                    entry['status']='missing_public_link_or_checksum';result['files'].append(entry);continue
                target=dest/(str(f['id'])+Path(f['name']).suffix)
                try:
                    with get(f['downloadUrl']) as r,target.open('wb') as out:
                        shutil.copyfileobj(r,out)
                    h=hashlib.md5()
                    with target.open('rb') as inp:
                        for chunk in iter(lambda:inp.read(1024*1024),b''):h.update(chunk)
                    if h.hexdigest()!=f['supplied_md5'].lower() or target.stat().st_size!=f['size']:
                        target.unlink(missing_ok=True);entry['status']='integrity_failure'
                    else:entry['status']='download_verified'
                except (HTTPError,URLError,TimeoutError,OSError) as e:
                    target.unlink(missing_ok=True);entry['status']='download_failed';entry['error']=type(e).__name__
                result['files'].append(entry)
            result['status']='manifest_accessible'
        except (HTTPError,URLError,TimeoutError,ValueError) as e:
            result['status']='request_failed';result['error']=type(e).__name__
            if isinstance(e,HTTPError):result['http_status']=e.code
        records.append(result)
    report={'collection':'10.6084/m9.figshare.c.7372564','articles':records,
            'scope':'Healthy anatomical reference cohort, not clinical compression. Verified downloads remain on runner; only aggregate acquisition report retained.'}
    out=ROOT/'results'/'figshare_acquisition.json';out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))

if __name__=='__main__':main()
