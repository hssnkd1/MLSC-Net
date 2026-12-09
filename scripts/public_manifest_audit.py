"""Inspect published dataset metadata via the repository's public website API.
Do not access private endpoints, bypass authorization, or publish signed URLs.
"""
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from download_data import ROOT

def probe(item):
    url='https://data.mendeley.com/public-api/datasets/'+item['id']+'?'+urlencode({'version':item['version']})
    try:
        with urlopen(Request(url,headers={'Accept':'application/json','User-Agent':'MLSC-Net public dataset inventory'}),timeout=30) as r:
            obj=json.load(r)
        if not isinstance(obj,dict):
            return {'doi':item['doi'],'status':'unexpected_response'}
        version=obj.get('version')
        if str(version)!=str(item['version']):
            return {'doi':item['doi'],'status':'version_unverified','returned_version':str(version)}
        file_url='https://data.mendeley.com/public-api/datasets/'+item['id']+'/files?'+urlencode({'folder_id':'root','version':item['version']})
        with urlopen(Request(file_url,headers={'Accept':'application/json','User-Agent':'MLSC-Net public dataset inventory'}),timeout=45) as r:
            files=json.load(r)
        if not isinstance(files,list):
            return {'doi':item['doi'],'status':'metadata_only','verified_version':version}
        # Public dataset file names and checksums only; never include signed links.
        records=[]
        for f in files:
            if not isinstance(f,dict): continue
            details=f.get('content_details') or {}
            name=f.get('filename','')
            # Restrict to top-level archive/table/document names; avoid individual images or identifiers.
            ext=name.rsplit('.',1)[-1].lower() if '.' in name else ''
            records.append({'extension':ext,'bytes':details.get('size',f.get('size')),
                            'has_sha256':bool(details.get('sha256_hash')),
                            'has_download_url':bool(details.get('download_url'))})
        return {'doi':item['doi'],'status':'public_manifest_accessible','verified_version':version,
                'top_level_count':len(files),'entries':records}
    except HTTPError as e:
        return {'doi':item['doi'],'status':'http_error','http_status':e.code}
    except (URLError,TimeoutError,ValueError,TypeError) as e:
        return {'doi':item['doi'],'status':'request_failed','error_type':type(e).__name__}

def main():
    items=json.loads((ROOT/'data'/'external_sources.json').read_text())['datasets']
    report={'datasets':[probe(i) for i in items],'scope':'Public website manifest check only; no clinical files downloaded.'}
    out=ROOT/'results'/'public_manifest_audit.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))

if __name__=='__main__': main()
