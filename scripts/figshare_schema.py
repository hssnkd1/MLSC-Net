"""Inspect the verified healthy anatomical reference data, without exposing subject IDs.
Report headers and aggregate shapes, not patient-level records.
"""
import json,csv,io
from collections import Counter
from zipfile import ZipFile
from pathlib import Path
import openpyxl
from download_data import ROOT

def main():
    root=ROOT/'data'/'raw'/'figshare'
    audit=json.loads((ROOT/'results'/'figshare_acquisition.json').read_text())
    statuses={x['id']:x['status'] for a in audit['articles'] for x in a['files']}
    for fid in (48012544,48012541,48111607):
        if statuses.get(fid)!='download_verified':
            raise ValueError('Publisher checksum not verified for '+str(fid))
    headers=Counter(); row_counts=Counter(); widths=Counter(); invalid=0
    with ZipFile(root/'48012544.zip') as z:
        for n in z.namelist():
            if not n.lower().endswith('.csv'):continue
            raw=z.read(n).decode('utf-8-sig')
            rows=list(csv.reader(io.StringIO(raw)))
            if not rows:invalid+=1;continue
            # Header may be absent; retain field names only if all tokens are simple alphabetic identifiers.
            first=rows[0]
            def numeric(t):
                try:float(t);return True
                except ValueError:return False
            if first and all(numeric(x) for x in first):
                key='numeric_no_header'; count=len(rows)
            else:
                key='|'.join(x.strip() if x.strip().replace('_','').replace(' ','').isalpha() else '[nonstandard]' for x in first)
                count=len(rows)-1
            headers[key]+=1;row_counts[count]+=1;widths[len(first)]+=1
    structures=Counter(); coordinate_keys=Counter()
    with ZipFile(root/'48012541.zip') as z:
        for n in z.namelist():
            if not n.lower().endswith('.json'):continue
            obj=json.loads(z.read(n))
            if isinstance(obj,dict):
                structures['|'.join(sorted(obj.keys()))]+=1
                if isinstance(obj.get('markups'),list):
                    for m in obj['markups']:
                        if isinstance(m,dict):
                            coordinate_keys[str(m.get('coordinateSystem','unspecified'))]+=1
            else:structures[type(obj).__name__]+=1
    wb=openpyxl.load_workbook(root/'48111607.xlsx',read_only=True,data_only=True)
    sheets=[]
    for s in wb:
        # Describe sheet shape and headers only; avoid individual subject records.
        sheets.append({'rows':s.max_row,'columns':s.max_column,
                       'first_row_types':[type(x).__name__ for x in next(s.values,())]})
    wb.close()
    report={'dataset':'10.6084/m9.figshare.c.7372564','csv_header_patterns':dict(headers),
      'csv_data_row_count_distribution':dict(row_counts),'csv_width_distribution':dict(widths),'empty_csv':invalid,
      'json_top_level_key_patterns':dict(structures),'coordinate_system_counts':dict(coordinate_keys),
      'xlsx_sheet_shapes':sheets,'scope':'Healthy anatomical reference schema inspection only. No pathology, mechanical compression or clinical predictions.'}
    out=ROOT/'results'/'figshare_schema.json'
    out.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))

if __name__=='__main__':main()
