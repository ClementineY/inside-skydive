"""Rebuild both published artifacts from the two release ZIPs without launching them."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile

from compare import compare
from explorer import render
from fields import MEMBER

ROOT = Path(__file__).resolve().parents[1] / 'evidence'


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def verify(path, expected_zip, build):
    if digest(path) != expected_zip:
        raise ValueError(f'{path.name}: archive digest mismatch, check release and order')
    with ZipFile(path) as z:
        data = z.read(MEMBER)
    if hashlib.sha256(data).hexdigest() != build['sha256']:
        raise ValueError(f'{path.name}: nested executable digest mismatch')
    count = 0
    for group in build['substring_offsets'].values():
        for literal, offset in group.items():
            raw = literal.encode('utf-8')
            start = int(offset, 16)
            if start < 0 or data[start:start+len(raw)] != raw or data.find(raw) != start:
                raise ValueError(f'{path.name}: wrong first byte match at {offset}')
            count += 1
    print(f'{path.name}: both digests and {count} literal offsets verified')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('earlier', type=Path)
    parser.add_argument('later', type=Path)
    args = parser.parse_args()
    paths = args.earlier, args.later
    metadata = (ROOT / 'README.md').read_text()
    hashes = re.findall(r'^\| [^|]+ \| (?:41015|41890) \| `([a-f0-9]{64})` \|$', metadata, re.M)
    if len(hashes) != 2:
        raise ValueError('Expected two ZIP digests in the archive provenance table')
    expected = (ROOT / 'builds.json').read_bytes()
    report = json.loads(expected)
    for i, side in enumerate(('earlier', 'later')):
        verify(paths[i], hashes[i], report[side])
    if (json.dumps(compare(*paths), indent=2) + '\n').encode() != expected:
        raise ValueError('Regenerated descriptor or SQL report differs')
    if render(*paths).encode() != (ROOT / 'explorer.html').read_bytes():
        raise ValueError('Regenerated explorer differs')
    print('Both builds.json and explorer.html match byte for byte')


if __name__ == '__main__':
    main()
