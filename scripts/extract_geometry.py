"""Extract physical geometry from verified SPIDER reference segmentation masks.

Canal slab volume / length is a geometric proxy, not thecal sac axial CSA.
Report only aggregated features; no patient identifiers leave the runner.
"""
import csv
import json
import re
import tempfile
from collections import defaultdict
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

import numpy as np
import SimpleITK as sitk
from download_data import ROOT, md5

def measure(image):
    a = sitk.GetArrayViewFromImage(image)
    spacing = np.asarray(image.GetSpacing())
    direction = np.asarray(image.GetDirection()).reshape(3, 3)
    origin = np.asarray(image.GetOrigin())
    voxel = abs(np.linalg.det(direction @ np.diag(spacing)))
    if not np.isfinite(voxel) or voxel <= 0:
        raise ValueError('Invalid physical geometry')
    def physical(label):
        idx = np.argwhere(a == label)[:, ::-1]
        return (idx * spacing) @ direction.T + origin
    canal = physical(100)
    if not len(canal):
        return {}
    # Physical LPS superior-inferior coordinate, millimetres.
    cz = canal[:, 2]
    # Project voxel support onto SI axis; use whole-centre voxel counting.
    support = float(np.abs(direction[2, :] * spacing).sum())
    result = {}
    for label in range(201, 206):
        pts = physical(label)
        if not len(pts):
            continue
        z = float(np.median(pts[:, 2]))
        d = {'disc_volume_mm3': float(len(pts)*voxel),
             'disc_si_extent_mm': float(np.ptp(pts[:, 2])+support)}
        # 10-mm SI slab fully inside observed canal centre range.
        if cz.min() <= z-5 and cz.max() >= z+5:
            d['canal_si_slab_area_proxy_mm2'] = float(np.count_nonzero((cz >= z-5)&(cz < z+5))*voxel/10)
        result[label-200] = d
    return result

def summary(x):
    x = np.array(x, dtype=float)
    return {'n': len(x), 'median': float(np.median(x)),
            'q1': float(np.quantile(x,.25)), 'q3': float(np.quantile(x,.75)),
            'mean': float(np.mean(x)), 'sd': float(np.std(x,ddof=1)) if len(x)>1 else None}

def main():
    base=ROOT/'data'/'raw'/'spider'
    manifest=json.loads((ROOT/'data'/'sources.json').read_text())
    for name in ['masks.zip','radiological_gradings.csv']:
        if md5(base/name)!=manifest['files'][name]:
            raise ValueError('Unverified '+name)
    with (base/'radiological_gradings.csv').open(encoding='utf-8-sig',newline='') as f:
        sample=f.read(4096); f.seek(0)
        grade={(int(r['Patient']),int(r['IVD label'])):r for r in csv.DictReader(f,dialect=csv.Sniffer().sniff(sample,delimiters=',;\t'))}
    # Multiple series per subject: median of available measurements per disc.
    features=defaultdict(lambda:defaultdict(list))
    n=0; unmatched=0; failed=0; errors=defaultdict(int)
    with ZipFile(base/'masks.zip') as archive, tempfile.TemporaryDirectory() as temp:
        for name in sorted(archive.namelist()):
            if not name.lower().endswith('.mha'):
                continue
            stem=PurePosixPath(name).stem
            match=re.match(r'^(\d+)_',stem)
            if not match:
                unmatched+=1; continue
            patient=int(match.group(1))
            path=Path(temp)/'mask.mha'
            path.write_bytes(archive.read(name))
            try:
                measures=measure(sitk.ReadImage(str(path)))
            except (RuntimeError,ValueError) as e:
                failed+=1; errors[type(e).__name__]+=1; continue
            n+=1
            for level,values in measures.items():
                if (patient,level) not in grade:
                    continue
                for key,v in values.items():
                    features[(patient,level)][key].append(v)
    if unmatched or failed or not features:
        raise RuntimeError(f'Unmatched filenames={unmatched}, failed masks={failed}, matched discs={len(features)}')
    aggregate=defaultdict(list); joined=0; local_rows=[]
    for (patient,level),fields in features.items():
        g=grade[patient,level]
        joined+=1
        local_rows.append({'patient':patient,'level':level,'herniation':g['Disc herniation'].strip(),**{k:float(np.median(v)) for k,v in fields.items()}})
        for k,v in fields.items():
            val=float(np.median(v))
            aggregate[(str(level),k,'all')].append(val)
            if g['Disc herniation'].strip() in ('0','1'):
                aggregate[(str(level),k,'herniation_'+g['Disc herniation'].strip())].append(val)
    local = ROOT/'data'/'processed'/'geometry.csv'
    local.parent.mkdir(parents=True,exist_ok=True)
    columns=['patient','level','herniation','disc_volume_mm3','disc_si_extent_mm','canal_si_slab_area_proxy_mm2']
    with local.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=columns)
        w.writeheader(); w.writerows(local_rows)
    # Suppress small clinical subgroups (<5). Source label numbers retained.
    report={'dataset_doi':manifest['doi'],'masks_read':n,
            'matched_patient_disc_pairs':joined,'matched_patients':len({p for p,l in features}),
            'level_definition':'relative caudal-to-cranial SPIDER labels 1–5; transitional anatomy possible',
            'measurements':'median across available series; SI extent is not perpendicular disc height; SI slab proxy is not clinical axial thecal sac CSA',
            'groups':{ '|'.join(k):summary(v) for k,v in sorted(aggregate.items()) if len(v)>=5}}
    out=ROOT/'results'/'geometry_summary.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,separators=(',',':')))

if __name__=='__main__':
    main()
