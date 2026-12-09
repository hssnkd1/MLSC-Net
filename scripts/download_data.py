"""Download official SPIDER v4 files and verify publisher-provided MD5."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen, Request
import shutil

ROOT = Path(__file__).resolve().parents[1]

def md5(path):
    h = hashlib.md5()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def download(name, expected, base, dest):
    target = dest / name
    if target.exists() and md5(target) == expected:
        print(f'Verified existing: {name}')
        return
    temp = target.with_suffix(target.suffix + '.part')
    try:
        with urlopen(Request(base + name, headers={'User-Agent': 'MLSC-Net research downloader/0.1'}), timeout=120) as response, temp.open('wb') as out:
            shutil.copyfileobj(response, out, length=1024 * 1024)
        if md5(temp) != expected:
            raise ValueError(f'Checksum mismatch: {name}')
        temp.replace(target)
        print(f'Downloaded and verified: {name}')
    finally:
        temp.unlink(missing_ok=True)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mode', choices=['metadata', 'masks', 'all'], default='metadata')
    p.add_argument('--destination', type=Path, default=ROOT / 'data' / 'raw' / 'spider')
    a = p.parse_args()
    manifest = json.loads((ROOT / 'data' / 'sources.json').read_text())
    names = ['overview.csv', 'radiological_gradings.csv']
    if a.mode in ('masks', 'all'):
        names.append('masks.zip')
    if a.mode == 'all':
        names.append('images.zip')
    a.destination.mkdir(parents=True, exist_ok=True)
    for name in names:
        download(name, manifest['files'][name], manifest['base_url'], a.destination)

if __name__ == '__main__':
    main()
