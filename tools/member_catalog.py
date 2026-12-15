"""Check retained type-reference bytes and nominal joins, then render both builds."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'evidence'
EVENT = 'SkydiveTransceiver.SkydiveAppEvent'
QUEUE = 'Skydive.AppEventQueues'
SESSION = 'Skydive.SkydiveAppSession'
INPUT = 'DesktopControl.DesktopInput'


def check(groups, selected, cross):
    records = {r['context']: r for r in selected}
    for name, fields in groups.items():
        for field, row in fields.items():
            if name in records:
                rec = records[name]
                slot = int(rec['offset'], 16) + 20 + 12 * rec['fields'].index(field)
                assert row['field_type_at'] == hex(slot), (name, field)
            raw = bytes.fromhex(row['raw'])
            base = int(row['typeref'], 16)
            displacement = bytes.fromhex(row['slot_bytes'])
            assert len(displacement) == 4
            assert base == int(row['field_type_at'], 16) + int.from_bytes(displacement, 'little', signed=True)
            i = 0
            refs = iter(row['refs'])
            for ch in row['pattern']:
                if ch == '!':
                    assert raw[i] == 12
                    i += 5
                    continue
                if ch != '@':
                    assert raw[i] == ord(ch)
                    i += 1
                    continue
                ref = next(refs)
                indirect = 'bind' in ref or 'rebase' in ref
                assert raw[i] == (2 if indirect else 1)
                assert ref['at'] == hex(base+i)
                target = base+i+1+int.from_bytes(raw[i+1:i+5], 'little', signed=True)
                assert hex(target) == ref['target']
                if ref['symbol'] in records:
                    nominal = cross[records[ref['symbol']]['offset']]['nominal']
                    resolved = int(ref['rebase'], 16)-0x100000000 if indirect else target
                    assert hex(resolved) == nominal, (name, field)
                i += 5
            assert raw[i:] == b'\0' and next(refs, None) is None

    def join(left, right, expected):
        a, b = [groups[k][f]['refs'][i] for k, f, i in (left, right)]
        assert a['symbol'] == b['symbol'] == expected
        assert 'rebase' not in a and 'bind' not in a
        assert int(a['target'], 16) == int(b['rebase'], 16)-0x100000000

    join((EVENT, 'commands', 1), (QUEUE+'.Action', 'update', 0), EVENT+'.Update')
    join((EVENT, 'attachmentChunk', 0), (QUEUE+'.Write', 'attachment', 0),
         'SkydiveTransceiver.HistoryAttachmentChunk')
    join((SESSION+'.Picture', 'observation', 0), (QUEUE+'.Action', 'observation', 0),
         'Skydive.UserInputInterruption.Observation')
    stamp = 'inputVideoCaptureNTPMilliseconds'
    for suffix, optional in [('Update', True), ('FrameTelemetry', False)]:
        row = groups[EVENT+'.'+suffix][stamp]
        assert row['refs'][0]['bind'].endswith('/_$ss5Int64VMn')
        assert row['pattern'] == ('@Sg' if optional else '@')
        assert row['type'] == ('Swift.Int64?' if optional else 'Swift.Int64')
    assert groups[EVENT]['commands']['type'] == f'(Swift.UInt64, [{EVENT}.Update])'
    assert groups['LiveTyping']['begin']['type'] == QUEUE+'.Action'
    assert groups['LiveTyping']['progress']['type'] == INPUT+'.ReplyProgress'
    assert groups[INPUT+'.ReplyProgress']['inputGuard']['type'] == INPUT+'.InputGuard'
    members = set(groups[EVENT+'.Update'])
    keys = set(records[EVENT+'.Update.Keys']['fields'])
    assert members - keys == {'beginsTyping', 'inkPreview', 'points'}
    assert keys - members == {'field', 'commandType'}


def main():
    report, cross, data = [json.loads((ROOT/p).read_text()) for p in
                           ('builds.json', 'type-crosscheck.json', 'member-types.json')]
    for side, groups in data.items():
        check(groups, report[side]['selected'], cross[side])
    a, b = data['earlier'], data['later']
    assert a.keys() == b.keys()
    total = sum(map(len, a.values()))
    count = sum('type' in r for g in a.values() for r in g.values())
    assert count == sum('type' in r for g in b.values() for r in g.values())
    assert (len(a), total, count) == (41, 279, 266)
    print("""[Inside Skydive](../README.md) / [Evidence](README.md) / Member types

# Swift field types and enum payloads

![Two paths to the Update descriptor](../assets/update-paths.svg)

[Read the reconstruction](../research/02-capture-and-inference/03-session-and-update-protocol.md) · [Method](README.md#reading-member-types) · [Raw bytes and fixups](member-types.json)

Each build has 279 non-null type references in 41 selected contexts. We decoded 266. A dash marks an unresolved shape. Cases without a payload reference are omitted. The offsets point to the four-byte type slots in field records. They are file offsets, independent of the memory layout of a live instance.

Types apply to both builds except where an arrow separates earlier and later spellings. The three differences concern the qualification of CGPoint. A short name alone cannot establish module identity. The raw report flags fallback names with `short_only`.""")
    for name, rows in a.items():
        assert rows.keys() == b[name].keys()
        print(f'\n## {name}\n')
        print('| Member | Type | 1002518 | 1002552 |\n| --- | --- | --- | --- |')
        for field, x in rows.items():
            y = b[name][field]
            t, u = x.get('type'), y.get('type')
            if t != u:
                assert (t, u) == ('CGPoint?', '__C.CGPoint?')
            label = f'`{t}` → `{u}`' if t != u else (f'`{t}`' if t else '—')
            print(f"| `{field}` | {label} | {x['field_type_at']} | {y['field_type_at']} |")


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O')
    main()
