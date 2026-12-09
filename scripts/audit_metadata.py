"""Inventory verified CSVs without publishing patient-level rows."""
import csv
import json
from download_data import ROOT, md5

def main():
    manifest = json.loads((ROOT / 'data' / 'sources.json').read_text())
    reports = {}
    for name in ('overview.csv', 'radiological_gradings.csv'):
        path = ROOT / 'data' / 'raw' / 'spider' / name
        if md5(path) != manifest['files'][name]:
            raise ValueError(f'Invalid checksum: {name}')
        with path.open(encoding='utf-8-sig', newline='') as f:
            sample = f.read(4096)
            f.seek(0)
            dialect = csv.Sniffer().sniff(sample, delimiters=',;\t')
            reader = csv.DictReader(f, dialect=dialect)
            fields = reader.fieldnames or []
            missing = dict.fromkeys(fields, 0)
            n = 0
            for row in reader:
                n += 1
                for field in fields:
                    missing[field] += int(row.get(field) is None or not row[field].strip())
        reports[name] = {'rows': n, 'columns': fields, 'blank_counts': missing}
    out = ROOT / 'results' / 'metadata_audit.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(reports, indent=2), encoding='utf-8')
    print(out)

if __name__ == '__main__':
    main()
