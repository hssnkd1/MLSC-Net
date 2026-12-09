"""Aggregate clinical grade distributions from verified SPIDER v4 data."""
import csv
import json
from collections import Counter, defaultdict
from zipfile import ZipFile
from download_data import ROOT, md5

FIELDS = ['Modic', 'UP endplate', 'LOW endplate', 'Spondylolisthesis',
          'Disc herniation', 'Disc narrowing', 'Disc bulging', 'Pfirrman grade']

def main():
    base = ROOT / 'data' / 'raw' / 'spider'
    manifest = json.loads((ROOT / 'data' / 'sources.json').read_text())
    path = base / 'radiological_gradings.csv'
    if md5(path) != manifest['files'][path.name]:
        raise ValueError('Unverified clinical grades')
    with path.open(encoding='utf-8-sig', newline='') as f:
        sample = f.read(4096); f.seek(0)
        rows = list(csv.DictReader(f, dialect=csv.Sniffer().sniff(sample, delimiters=',;\t')))
    keys = [(r['Patient'].strip(), r['IVD label'].strip()) for r in rows]
    if any(not p or not l for p,l in keys) or len(set(keys)) != len(keys):
        raise ValueError('Missing or duplicate patient-level keys')
    patients = defaultdict(list)
    levels = defaultdict(list)
    for r in rows:
        patients[r['Patient'].strip()].append(r)
        levels[r['IVD label'].strip()].append(r)
    counts = lambda rs, field: dict(sorted(Counter(r[field].strip() for r in rs).items()))
    report = {'dataset_doi': manifest['doi'], 'n_rows': len(rows),
              'n_patients': len(patients), 'n_unique_patient_level_keys': len(set(keys)),
              'levels_per_patient': dict(sorted(Counter(map(len, patients.values())).items())),
              'raw_grade_distributions': {field: counts(rows, field) for field in FIELDS},
              'by_source_level': {level: {'n': len(rs), **{field: counts(rs, field) for field in FIELDS}}
                                  for level,rs in sorted(levels.items())}}
    # Only interpret unequivocal 0/1 labels; do not silently recode other values.
    if set(report['raw_grade_distributions']['Disc herniation']) == {'0','1'}:
        h = Counter(sum(r['Disc herniation'].strip() == '1' for r in rs) for rs in patients.values())
        report['herniated_levels_per_patient'] = dict(sorted(h.items()))
    mask = base / 'masks.zip'
    if mask.exists():
        if md5(mask) != manifest['files'][mask.name]:
            raise ValueError('Unverified mask archive')
        with ZipFile(mask) as z:
            files = [i for i in z.infolist() if not i.is_dir()]
            report['mask_archive'] = {'n_files': len(files), 'total_uncompressed_bytes': sum(i.file_size for i in files),
                'extensions': dict(Counter(i.filename.rsplit('.',1)[-1].lower() for i in files))}
    out = ROOT / 'results' / 'clinical_inventory.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, indent=2, sort_keys=True)+'\n', encoding='utf-8')

if __name__ == '__main__':
    main()
