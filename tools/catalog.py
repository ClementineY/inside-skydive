"""Render the selected descriptors and compare both releases. No binary needed."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
report = json.loads((root / 'evidence/builds.json').read_text())
a, b = report['earlier'], report['later']


def key(record):
    return record['context'], record['kind'], tuple(record['fields'])


def inventory(build):
    result = {key(r): r['offset'] for r in build['selected']}
    if len(result) != len(build['selected']):
        raise ValueError('ambiguous selected descriptor')
    return result


left, right = inventory(a), inventory(b)
print('# Mac client field index\n')
print('[Architecture](../research/03-execution-and-review/01-command-dispatch-and-recovery.md) · '
      '[Method](README.md) · [Raw report](builds.json)\n')
print('![The index records context, byte offsets and ordered members.](../assets/index.svg)\n')
print('[Transceiver](#skydivetransceiver) · [Session](#skydive) · [Desktop](#desktopcontrol) · [Other](#other) · [SQL](#sqlite-declarations)\n')
print('Offsets are hexadecimal byte positions in the nested executable. '
      'A dash means this exact signature was absent from the selection. '
      'Short names have unresolved parents. Numbers in parentheses count reflected members.\n')
for prefix in ['SkydiveTransceiver', 'Skydive', 'DesktopControl', 'Other']:
    print('## ' + prefix + '\n')
    print('| Type | 1002518 | 1002552 | Members in descriptor order |')
    print('| --- | --- | --- | --- |')
    for k in sorted(left.keys() | right.keys()):
        name, kind, fields = k
        group = name.partition('.')[0]
        if group not in ('SkydiveTransceiver', 'Skydive', 'DesktopControl'):
            group = 'Other'
        if group == prefix:
            print(f'| `{name}` · {kind} ({len(fields)}) | {left.get(k,"—")} | '
                  f'{right.get(k,"—")} | {", ".join(fields)} |')
    print()
print('## SQLite declarations\n')
print('| Table | 1002518 | 1002552 | Declared columns |')
print('| --- | --- | --- | --- |')
if a['schema'].keys() != b['schema'].keys():
    raise ValueError('schema tables changed')
for table, record in a['schema'].items():
    other = b['schema'][table]
    if record['columns'] != other['columns']:
        raise ValueError(f'schema columns changed in {table}')
    print(f'| `{table}` | {record["offset"]} | {other["offset"]} | {", ".join(record["columns"])} |')
