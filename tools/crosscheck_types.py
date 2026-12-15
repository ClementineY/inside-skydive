"""Check selected Swift records via the type list, independently of fields.py."""
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import unpack_from
import subprocess
import sys
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def sections(path):
    listing = subprocess.check_output(['otool', '-l', str(path)], text=True)
    found = {}
    for block in re.split(r'^Section\s*$', listing, flags=re.M)[1:]:
        info = dict(re.findall(r'^\s*(sectname|segname|addr|offset|size)\s+(\S+)', block, re.M)[:5])
        if info.get('segname') == '__TEXT':
            found[info['sectname']] = tuple(int(info[k], 0) for k in ('addr', 'offset', 'size'))
    if len({a - o for a, o, n in found.values() if o and n}) != 1:
        raise ValueError('Expected a common file bias for __TEXT')
    return found


def verify(path, report):
    with ZipFile(path) as archive:
        data = archive.read('ChatGPT.app/Contents/Resources/Skydive.app/Contents/MacOS/Skydive')
    if sha256(data).hexdigest() != report['sha256']:
        raise ValueError('Wrong nested executable or release order')
    with tempfile.TemporaryDirectory() as tmp:
        executable = Path(tmp) / 'Skydive'
        executable.write_bytes(data)
        sec = sections(executable)

    def delta(p):
        return unpack_from('<i', data, p)[0]

    def name(p):
        start = p + delta(p)
        if not 0 <= start < len(data):
            raise ValueError('String outside file')
        return data[start:data.index(b'\0', start)].decode()

    expected = {int(x['offset'], 16): x for x in report['selected']}
    hits = {}
    slots = {}
    _, start, size = sec['__swift5_types']
    for slot in range(start, start + size, 4):
        distance = delta(slot)
        if not distance or distance & 3:
            continue  # Direct nominal references only.
        slots[slot + distance] = slot
    # A direct type-list entry is not guaranteed. Scan aligned candidate
    # nominal descriptors in the Swift constants section as a second route.
    _, first, length = sec['__constg_swiftt']
    for desc in sorted(set(slots).union(range(first, first + length - 19, 4))):
        slot = slots.get(desc)
        kind = data[desc] & 31
        if kind not in (16, 17, 18):
            continue
        field = desc + 16 + delta(desc + 16)
        if field not in expected:
            continue
        record = expected[field]
        stride, count = unpack_from('<HI', data, field + 10)
        if stride < 12 or field + 16 + count * stride > len(data):
            raise ValueError('Invalid field record extent')
        members = [name(field + 24 + i * stride) for i in range(count)]
        if name(desc + 8) != record['type'] or members != record['fields']:
            raise ValueError(f"Disagreement at {hex(field)}")
        if record['offset'] in hits:
            raise ValueError(f'Ambiguous nominal record for {hex(field)}')
        hits[record['offset']] = dict(type=record['type'], type_slot=hex(slot) if slot else None,
                                      nominal=hex(desc), members=len(members))
    missing = sorted(set(map(hex, expected)) - hits.keys())
    if missing:
        raise ValueError(f'Unmatched selected offsets: {missing}')
    return hits


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('Usage: python3 tools/crosscheck_types.py old.zip new.zip')
    report = json.loads((ROOT / 'evidence/builds.json').read_text())
    print(json.dumps({key: verify(path, report[key]) for key, path in
                      zip(('earlier', 'later'), sys.argv[1:])}, indent=2))
