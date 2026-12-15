"""Build a self-contained HTML explorer from the two verified Mac releases."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from fields import index, MEMBER

root = Path(__file__).resolve().parents[1]


def collect(path, expected):
    with ZipFile(path) as z:
        data = z.read(MEMBER)
    if sha256(data).hexdigest() != expected['sha256']:
        raise ValueError(f'Unexpected executable in {path}')
    records = index(data)
    if len(records) != expected['resolved']:
        raise ValueError('Unexpected descriptor count')
    groups = defaultdict(list)
    for r in records:
        groups[r['type'], tuple(r['fields'])].append(r)
    return groups


def rows(old, new):
    # Match the published multiset definition. Prefer equal contexts within ties.
    for k in sorted(old.keys() | new.keys()):
        left, right = old.get(k, [])[:], new.get(k, [])[:]
        for r in left[:]:
            match = next((x for x in right if (r['context'], r['kind']) ==
                          (x['context'], x['kind'])), None)
            if match:
                yield r, match
                left.remove(r)
                right.remove(match)
        while left or right:
            yield left.pop(0) if left else None, right.pop(0) if right else None


def render(first, second):
    report = json.loads((root/'evidence/builds.json').read_text())
    pairs = list(rows(collect(first, report['earlier']), collect(second, report['later'])))
    result = []
    for a, b in pairs:
        item = a or b
        as_entry = lambda r: [r['context'], r['kind'], r['offset']] if r else None
        result.append([item['type'], item['fields'], as_entry(a), as_entry(b)])
    for pos, key in [(2, 'later_only'), (3, 'earlier_only')]:
        assert sum(r[pos] is None for r in result) == report[key]
    assert sum(bool(r[2] and r[3]) for r in result) == report['common']
    payload = json.dumps(result, separators=(',', ':')).replace('<', r'\u003c')
    return (root/'tools/explorer.template.html').read_text().replace('/*INVENTORY*/', payload)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('Usage: python3 tools/explorer.py old.zip new.zip > evidence/explorer.html')
    sys.stdout.write(render(*map(Path, sys.argv[1:])))
