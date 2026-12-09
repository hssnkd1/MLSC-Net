"""Normalize Pascal VOC stenosis annotations using an explicitly verified mapping.

A researcher must inspect source XML and supply a patient mapping and schema
before clinical execution. Reject unknown grades, invalid measurements and
conflicting patient-level annotations rather than assuming missing is normal.
"""
import argparse
import csv
import json
import math
from collections import Counter
from pathlib import Path
import xml.etree.ElementTree as ET

LEVELS=('L1-L2','L2-L3','L3-L4','L4-L5','L5-S1')
REGIONS=('CCS','LLS','RLS','LFS','RFS')
GRADES={'normal':0,'stenosis':1,'severe stenosis':2}

def value(obj,path):
    text=obj.findtext(path)
    if text is None or not text.strip():
        raise ValueError('Required field missing: '+path)
    return text.strip()

def parse(path, patient, schema):
    root=ET.parse(path).getroot()
    objects=root.findall(schema['objects'])
    if not objects: raise ValueError('No annotation objects')
    for obj in objects:
        level=value(obj,schema['level']).upper().replace('–','-').replace(' ','')
        region=value(obj,schema['region']).upper()
        grade=value(obj,schema['grade']).lower()
        diameter=float(value(obj,schema['diameter_mm']))
        if level not in LEVELS or region not in REGIONS or grade not in GRADES:
            raise ValueError('Unrecognized level, region or grade')
        if not math.isfinite(diameter) or diameter<=0:
            raise ValueError('Invalid AP diameter')
        yield {'patient':patient,'level':level,'region':region,
               'grade':GRADES[grade],'ap_mm':diameter}

def aggregate(rows):
    """Report slice-object counts only; no independence or patient-level label assumptions."""
    patients={r['patient'] for r in rows}
    counts=Counter((r['level'],r['region'],r['grade']) for r in rows)
    keys={(r['patient'],r['level'],r['region']) for r in rows}
    return {'n_patients':len(patients),'n_annotation_objects':len(rows),
            'n_patient_level_region_keys':len(keys),
            'grade_counts_by_level_region':{'|'.join(map(str,k)):v for k,v in sorted(counts.items())},
            'scope':'Slice-object counts, not independent patient-level outcomes. No aggregation of severity across slices or predictive validation performed.'}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--xml-root',type=Path,required=True)
    p.add_argument('--mapping',type=Path,required=True,help='Local CSV with xml_relative_path,patient columns')
    p.add_argument('--schema',type=Path,required=True,help='JSON with objects,level,region,grade,diameter_mm XML paths')
    p.add_argument('--out',type=Path,default=Path('results/axial_annotation_audit.json'))
    a=p.parse_args()
    schema=json.loads(a.schema.read_text())
    if set(schema)!={'objects','level','region','grade','diameter_mm'}: raise ValueError('Invalid schema')
    with a.mapping.open(newline='',encoding='utf-8-sig') as f:
        mapping=list(csv.DictReader(f))
    root=a.xml_root.resolve()
    paths={}
    for item in mapping:
        path=(root/item['xml_relative_path']).resolve()
        if not path.is_relative_to(root) or path.suffix.lower()!='.xml' or not path.is_file():
            raise ValueError('Invalid annotation path')
        patient=item['patient'].strip()
        if not patient or path in paths: raise ValueError('Empty patient or duplicate file mapping')
        paths[path]=patient
    actual={x.resolve() for x in root.rglob('*.xml')}
    if not paths or set(paths)!=actual: raise ValueError('Mapping must cover all XML files exactly')
    rows=[r for path,patient in paths.items() for r in parse(path,patient,schema)]
    report=aggregate(rows)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))

if __name__=='__main__': main()
