"""Quantify healthy nerve-root landmark geometry from official Slicer markups.
Only explicit LPS/RAS millimetre coordinates are accepted. Polyline length
is calculated only for Curve/Line markups; unordered point sets are not paths.
"""
import json,math,re,statistics,csv,io
from collections import defaultdict,Counter
from pathlib import PurePosixPath
from zipfile import ZipFile
from download_data import ROOT

def describe(a):
    a=sorted(a)
    return {'n':len(a),'median':statistics.median(a),'min':a[0],'max':a[-1]}

def measure(markup):
    if markup.get('coordinateSystem') not in ('LPS','RAS') or str(markup.get('coordinateUnits','')).lower()!='mm':
        raise ValueError('Unverified coordinate units or system')
    pts=[]
    for p in markup.get('controlPoints',[]):
        if p.get('positionStatus','defined')!='defined':continue
        xyz=p.get('position')
        if not isinstance(xyz,list) or len(xyz)!=3 or not all(isinstance(x,(int,float)) and math.isfinite(x) for x in xyz):
            raise ValueError('Invalid coordinate')
        pts.append(xyz)
    if len(pts)<2:raise ValueError('Too few points')
    d={'point_cloud_diameter_mm':max(math.dist(a,b) for i,a in enumerate(pts) for b in pts[i+1:]),
       'si_span_mm':max(p[2] for p in pts)-min(p[2] for p in pts)}
    if markup.get('type') in ('Curve','Line'):
        d['control_polygon_length_mm']=sum(math.dist(a,b) for a,b in zip(pts,pts[1:]))
    return d

def main():
    root=ROOT/'data'/'raw'/'figshare'
    audit=json.loads((ROOT/'results'/'figshare_acquisition.json').read_text())
    status={f['id']:f['status'] for a in audit['articles'] for f in a['files']}
    if any(status.get(i)!='download_verified' for i in (48012544,48012541)):
        raise ValueError('Reference archives not checksum-verified')
    values=defaultdict(list); counts=Counter(); types=Counter(); people=set(); roots=set()
    pattern=re.compile(r'^(sub-\d+)_nerveroots_([LS][1-5])_(left|right|l|r)(?:\.mrk)?\.json$',re.I)
    with ZipFile(root/'48012541.zip') as z:
        for n in z.namelist():
            if 'nerveroots_' not in PurePosixPath(n).name.lower():continue
            counts['root_files']+=1
            m=pattern.fullmatch(PurePosixPath(n).name)
            if not m:counts['unrecognized_filename']+=1;continue
            patient,level,side=m.groups();level=level.upper();side=side.lower()[0]
            if level not in ('L1','L2','L3','L4','L5','S1','S2'):
                counts['unrecognized_level']+=1;continue
            obj=json.loads(z.read(n))
            for mark in obj.get('markups',[]):
                types[str(mark.get('type'))]+=1
                try:d=measure(mark)
                except ValueError as e:counts[str(e)]+=1;continue
                people.add(patient);roots.add((patient,level,side))
                for k,v in d.items():values[(patient,level,side,k)].append(v)
    # Within-subject bilateral median before cohort summaries.
    subject=defaultdict(list)
    for (p,l,s,k),v in values.items():subject[(p,l,k)].append(statistics.median(v))
    cohort=defaultdict(list)
    for (p,l,k),v in subject.items():cohort[(l,k)].append(statistics.median(v))
    report={'dataset':'10.6084/m9.figshare.c.7372564','counts':dict(counts),'markup_types':dict(types),
            'n_subjects_with_valid_roots':len(people),'n_unique_subject_level_side_roots':len(roots),
            'by_level':{'|'.join(k):describe(v) for k,v in sorted(cohort.items()) if len(v)>=5},
            'scope':'Healthy reference geometry only. Point-cloud diameter and SI span are not root thickness or compression. Control polygon is not interpolated anatomical arc length. Bilateral median per subject before aggregation.'}
    (ROOT/'results'/'nerve_reference_geometry.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))

if __name__=='__main__':main()
