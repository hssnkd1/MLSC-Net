"""Download unaltered CC BY clinical reference panels from publisher."""
import json,urllib.request,io
from pathlib import Path
from PIL import Image
out=Path('reference_figures');out.mkdir(exist_ok=True)
report=[]
for i,topic in [(2,'disc herniation'),(3,'central canal stenosis'),(4,'nerve root compromise')]:
    url=f'https://www.frontiersin.org/files/Articles/890371/xml-images/fendo-13-890371-g{i:03d}.webp'
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=25) as r:raw=r.read()
        im=Image.open(io.BytesIO(raw)).convert('RGB')
        if im.width<600:raise ValueError('Unexpected image dimensions')
        fn=f'clinical_{i}.png';im.save(out/fn)
        report.append({'file':fn,'source_url':url,'doi':'10.3389/fendo.2022.890371','original_figure':i,'topic':topic,'license':'CC BY','size':list(im.size)})
    except Exception as e:report.append({'topic':topic,'error':str(e)})
(out/'provenance.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
