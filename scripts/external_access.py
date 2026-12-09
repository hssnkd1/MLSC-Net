"""Probe public dataset file manifests without downloading clinical images.
Never bypass access controls or log authorization tokens / signed download URLs.
"""
import json
import os
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from download_data import ROOT

def probe(item):
    params=urlencode({'version':item['version'],'$limit':100,'$start':0})
    url='https://api.data.mendeley.com/datasets/publics/'+item['id']+'/files?'+params
    headers={'Accept':'application/json','User-Agent':'MLSC-Net research metadata audit'}
    token=os.getenv('MENDELEY_ACCESS_TOKEN')
    if token:
        headers['Authorization']='Bearer '+token
    try:
        with urlopen(Request(url,headers=headers),timeout=30) as r:
            obj=json.load(r)
        files=obj if isinstance(obj,list) else obj.get('files',obj.get('items'))
        if not isinstance(files,list):
            return {'doi':item['doi'],'status':'unexpected_response'}
        # Only aggregate file types and sizes, no identifying filenames.
        types={}
        for f in files:
            name=f.get('filename','')
            ext=name.rsplit('.',1)[-1].lower() if '.' in name else 'unknown'
            types[ext]=types.get(ext,0)+1
        return {'doi':item['doi'],'status':'manifest_accessible','first_page_files':len(files),'extensions':types,'complete_inventory':False}
    except HTTPError as e:
        return {'doi':item['doi'],'status':'http_error','http_status':e.code}
    except (URLError,TimeoutError,ValueError,TypeError) as e:
        return {'doi':item['doi'],'status':'request_failed','error_type':type(e).__name__}

def main():
    items=json.loads((ROOT/'data'/'external_sources.json').read_text())['datasets']
    report={'datasets':[probe(i) for i in items],
            'scope':'Manifest access check only. No clinical data downloaded, no cross-dataset validation.'}
    out=ROOT/'results'/'external_access.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))

if __name__=='__main__': main()
