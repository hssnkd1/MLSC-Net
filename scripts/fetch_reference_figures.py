"""Retrieve openly licensed published reference figures, not cohort predictions."""
import io,json,zipfile,urllib.request,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
out=Path('reference_figures');out.mkdir(exist_ok=True)
articles=[('clinical','PMC9207332',[2,3,4]),('roots','PMC11480038',[3]),('spider','PMC10908840',[1])]
# DOI is verified against expected publication before extracting any figure.
expected={'clinical':'10.3389/fendo.2022.890371','roots':'10.1038/s41597-024-03919-4','spider':'10.1038/s41597-024-03090-w'}
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'MLSC-Net research figure retrieval'}),timeout=40) as r:return r.read()
report=[]
for name,pmc,nums in articles:
    try:
        base='https://www.ebi.ac.uk/europepmc/webservices/rest/'+pmc
        root=ET.fromstring(get(base+'/fullTextXML'))
        doi=next((x.text for x in root.findall('.//article-id') if x.get('pub-id-type')=='doi'),None)
        if doi!=expected[name]:raise ValueError('DOI mismatch: '+str(doi))
        license_text=' '.join(' '.join(x.itertext())+' '+str(x.attrib) for x in root.findall('.//license'))
        if not ('creativecommons.org/licenses/by/' in license_text.lower() or 'creative commons attribution license (cc by)' in license_text.lower() or 'creative commons attribution 4.0' in license_text.lower()):raise ValueError('CC BY not confirmed')
        z=zipfile.ZipFile(io.BytesIO(get(base+'/supplementaryFiles')))
        for fig in root.findall('.//fig'):
            label=''.join(fig.find('label').itertext()) if fig.find('label') is not None else ''
            if not any(label.strip().rstrip('.').lower() in ('fig. '+str(i),'figure '+str(i),'fig '+str(i)) for i in nums):continue
            num=int(''.join(c for c in label if c.isdigit()))
            gr=fig.find('graphic')
            if gr is None:continue
            href=gr.get('{http://www.w3.org/1999/xlink}href','')
            matches=[n for n in z.namelist() if Path(n).stem==Path(href).stem and Path(n).suffix.lower() in ('.jpg','.jpeg','.png','.tif','.gif')]
            if not matches:continue
            cap=' '.join(' '.join(fig.find('caption').itertext()).split())
            if 'reproduced with permission' in cap.lower() or 'adapted from' in cap.lower():continue
            candidates=[]
            for n in matches:
                im=Image.open(io.BytesIO(z.read(n)));candidates.append((im.width*im.height,n))
            _,n=max(candidates)
            im=Image.open(io.BytesIO(z.read(n))).convert('RGB')
            fn=f'{name}_{num}.png';im.save(out/fn)
            report.append({'file':fn,'doi':doi,'original_figure':label,'caption':cap,'size':list(im.size),'license':license_text[:600]})
    except Exception as e:report.append({'article':name,'error':str(e)})
(out/'provenance.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
