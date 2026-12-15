"""Check publication claims against the committed Mac report, without a Mac."""
import json
import re
from pathlib import Path
from subprocess import check_output
import sys
import xml.etree.ElementTree as ET

if not __debug__:
    sys.exit('Run without -O so verification assertions remain active.')

root = Path(__file__).resolve().parents[1]
report = json.loads((root / 'evidence/builds.json').read_text())
article = (root / 'research/03-execution-and-review/01-command-dispatch-and-recovery.md').read_text()
table = article.split('### 3.1')[1].split('**Why')[0]
commands = re.findall(r'`(\w+)`', '\n'.join(x for x in table.splitlines() if x.startswith('|')))
assert len(commands) == len(set(commands)) == 33
guide = (root / 'research/README.md').read_text()
for page in (root / 'research').glob('*/*.md'):
    assert f"({page.relative_to(root / 'research')})" in guide, page
performance = (root / 'research/01-performance/01-response-time-and-task-speed.md').read_text()
for side in ('earlier', 'later'):
    build = report[side]
    fields = {r['context']: r['fields'] for r in build['selected']}
    offsets = {r['context']: r['offset'] for r in build['selected']}
    assert offsets['LiveTyping'] in article and offsets['CommandTiming'] in performance
    event = 'SkydiveTransceiver.SkydiveAppEvent.'
    assert set(commands) == set(fields[event + 'Command.Kind'])
    assert fields[event + 'Update.Operation'] == ['begin', 'delta', 'ready', 'cancelled']
    assert fields[event + 'SafetyOutcome'] == ['allowed', 'blocked', 'cancelled', 'unavailable']
    assert len(fields['DesktopControl.DesktopAction']) == 19
    assert len(fields['DesktopControl.DesktopActionKind']) == 7
    assert fields['DesktopControl.ClickPacing.Phase'] == ['reviewing', 'elapsed', 'continued']
    assert len(build['schema']) == 9
    assert len(build['substring_offsets']['execution_and_storage']) == 12
    assert len(build['substring_offsets']['transport_and_context']) == 3
    assert report['common'] + report[side + '_only'] == build['resolved']
    print(side, build['resolved'], 'resolved,', len(build['selected']), 'selected')
assert check_output([sys.executable, str(root/'tools/member_catalog.py')]) == (root/'evidence/member-types.md').read_bytes()
print('Member types, raw symbolic references and nominal joins checked')
assert check_output([sys.executable, str(root/'tools/catalog.py')]) == (root/'evidence/index.md').read_bytes()
print(check_output([sys.executable, str(root/'tools/check_contract.py')], text=True), end='')
print(check_output([sys.executable, str(root/'tools/check_sources.py')], text=True), end='')
chapter = root / 'research/05-reference-design/03-tile-scaling-and-sei-parsing.md'
snippet = chapter.read_text().split('```swift\n', 1)[1].split('```', 1)[0]
assert snippet.strip() and snippet in (root / 'examples/Frame.swift').read_text()
# Check the saved unit reports without importing PyTorch or rerunning training.
unit = (root / 'research/06-validation/README.md').read_text()
for run, device, steps in [('mps', 'mps', 400), ('cpu', 'cpu', 400), ('negative', 'cpu', 0)]:
    record = json.loads((root / 'experiments/duplex' / (run + '.json')).read_text())
    assert (record['device'], record['steps'], record['seed']) == (device, steps, 7)
    assert [r['branch'] for r in record['results']] == ['A', 'B']
    for r in record['results']:
        assert r['total_pairs'] == 240 and r['future_max'] == 0
        assert 0 <= r['cache_max'] < 1e-5
        counts = [r[key + '_pairs'] for key in ('instruction', 'visual', 'interruption')]
        assert counts == ([240] * 3 if steps else [0] * 3)
        assert r['passed'] == bool(steps)
        if steps:
            row = f"| {r['branch']} | {r['parameters']:,} | 0 | {r['cache_max'] * 1e6:.2f} × 10⁻⁶ |"
            assert row + ' 240/240 |' * 3 in unit
        if device == 'mps':
            assert f"{r['seconds']:.2f} seconds for {r['branch']}" in unit
print('Saved duplex reports checked against the results table (no training)')
cross = json.loads((root / 'evidence/type-crosscheck.json').read_text())
for side, count in [('earlier', 743), ('later', 756)]:
    selected = report[side]['selected']
    rows = cross[side]
    assert set(rows) == {r['offset'] for r in selected}
    assert sum(x['members'] for x in rows.values()) == count
    for r in selected:
        x = rows[r['offset']]
        assert (x['type'], x['members']) == (r['type'], len(r['fields']))
        assert (x['type_slot'] is None) == (r['context'] == 'Skydive.VirtualInputRouter.InputScope')
stress = json.loads((root / 'experiments/duplex/stress.json').read_text())
assert stress['order'] == ['instruction', 'vision', 'interruption']
runs = stress['runs']
assert len(runs) == 6 and stress['pairs'] == 240
for seed in (7, 17, 27):
    cells = []
    for branch in ('A', 'B'):
        r, = [x for x in runs if (x['seed'], x['branch']) == (seed, branch)]
        assert r['baseline'] == r['no_pointer'] == [240] * 3
        assert r['no_receipt'] == [240, 240, 0]
        for color in ('red', 'blue'):
            assert len(r[color]) == 8 and all(0 <= n <= 240 for n in r[color])
            cells.append(f"{r[color][-1]}/240")
    assert f"| {seed} | " + ' | '.join(cells) + ' |' in unit
print('Selected type cross-check and six saved stress runs verified')
figures = set()
html = (root / 'evidence/explorer.html').read_text()
template = (root / 'tools/explorer.template.html').read_text()
prefix, suffix = template.split('/*INVENTORY*/')
assert html.startswith(prefix) and html.endswith(suffix)
rows = json.loads(html[len(prefix):-len(suffix)])
assert sum(bool(a and b) for _, _, a, b in rows) == report['common']
for pos, side in enumerate(('earlier', 'later'), 2):
    inventory = {row[pos][2]: (row[0], row[1], *row[pos][:2]) for row in rows if row[pos]}
    assert len(inventory) == report[side]['resolved'] == sum(bool(row[pos]) for row in rows)
    assert sum(row[5-pos] is None for row in rows) == report[side + '_only']
    for r in report[side]['selected']:
        assert inventory[r['offset']] == (r['type'], r['fields'], r['context'], r['kind'])
print(len(rows), 'explorer rows checked against build totals and selected records')

links = 0
for path in root.rglob('*.md'):
    source = path.read_text()
    assert '![' in source, f'No illustration in {path}'
    for ref in re.findall(r'!\[[^\]]*\]\(([^)]+\.svg)\)', source):
        fig = (path.parent / ref).resolve()
        assert ET.parse(fig).getroot().tag.endswith('}svg'), fig
        figures.add(fig)
    assert source.count('```') % 2 == 0, path
    for url in re.findall(r'\]\(([^)]+)\)', source):
        if '://' in url:
            continue
        file, _, fragment = url.partition('#')
        dest = path.parent / file if file else path
        assert dest.exists(), (path, url)
        if fragment:
            text = dest.read_text()
            headings = re.findall(r'^#+ (.*)$', text, re.M)
            ids = [re.sub(r'[^\w -]', '', h.lower()).replace(' ', '-') for h in headings]
            assert fragment in ids or f'id="{fragment}"' in text, (path, url)
        links += 1
print(links, 'internal links checked')

assert figures == set((root / 'assets').glob('*.svg'))
print(len(figures), 'referenced SVG figures parsed')
