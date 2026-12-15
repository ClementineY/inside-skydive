"""Read selected reflected member types in two digest-pinned Mac executables."""
from hashlib import sha256
import json
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from fields import index, MEMBER
from crosscheck_types import sections

ROOT = Path(__file__).resolve().parents[1]
NAMES = """
SkydiveTransceiver.SkydiveAppBootstrap
SkydiveTransceiver.SkydiveAppBootstrap.Answer
SkydiveTransceiver.SkydiveAppBootstrap.Answer.Session
SkydiveTransceiver.SkydiveAppBootstrap.Answer.Transport
SkydiveTransceiver.SkydiveAppEvent
SkydiveTransceiver.SkydiveAppEvent.Update
SkydiveTransceiver.SkydiveAppEvent.Command
SkydiveTransceiver.SkydiveAppEvent.FrameTelemetry
SkydiveTransceiver.SkydiveAppEvent.FrameTelemetry.Metrics
SkydiveTransceiver.SkydiveAppEvent.FrameTokenTotals
SkydiveTransceiver.CommandCompletionTiming
SkydiveTransceiver.ExternalScreenFrame
SkydiveTransceiver.ExternalScreenFrame.Output
SkydiveTransceiver.TransceiverPeer.EncodedFrame
SkydiveTransceiver.TaskStateCheckpoint
SkydiveTransceiver.HistoryAttachmentRequest
SkydiveTransceiver.HistoryAttachmentChunk
SkydiveTransceiver.HistoryAttachmentAssembler
SkydiveTransceiver.TaskStateMutationAssembler
Skydive.SkydiveAppSession
Skydive.SkydiveAppSession.Picture
Skydive.SkydiveAppSession.Inspection
Skydive.AppEventQueues
Skydive.AppEventQueues.Action
Skydive.AppEventQueues.Write
Skydive.UserInputInterruption.Observation
Skydive.AVASTiming.FrameKey
Skydive.AVASTiming.Command
Skydive.AVASTiming.Frames
Skydive.PointerState.Snapshot
DesktopControl.DesktopInput
DesktopControl.DesktopInput.State
DesktopControl.DesktopInput.InputGuard
DesktopControl.DesktopInput.ReplyProgress
DesktopControl.DesktopInput.HeldKey
DesktopControl.DesktopInput.HeldButton
DesktopControl.DesktopAction
Review LiveTyping CommandTiming FrameMetadata
""".split()


def demangle(names):
    items = sorted(set(names))
    out = subprocess.check_output(['xcrun', 'swift-demangle', '--compact', *items], text=True)
    lines = out.splitlines()
    if len(lines) != len(items):
        raise ValueError('unexpected demangler output')
    return dict(zip(items, lines))


def extract(path, expected):
    with ZipFile(path) as z:
        data = z.read(MEMBER)
    if sha256(data).hexdigest() != expected:
        raise ValueError('expected the documented executable digest')
    with tempfile.TemporaryDirectory() as tmp:
        app = Path(tmp) / 'Skydive'
        app.write_bytes(data)
        sec = sections(app)
        listing = subprocess.check_output(['dyld_info', '-fixups', app], text=True)
    bias = sec['__text'][0] - sec['__text'][1]
    if bias != 0x100000000:
        raise ValueError("unexpected image base")
    fixups = {}
    for line in listing.splitlines():
        match = re.search(r'\s(0x[0-9A-Fa-f]+)\s+(bind|rebase)\s+(\S+)', line)
        if match:
            fixups[int(match[1], 16) - bias] = match[2], match[3]

    def relative(p):
        return p + struct.unpack_from('<i', data, p)[0]

    names = {}
    selected = {}
    for r in index(data):
        offset = int(r['offset'], 16)
        names[relative(relative(offset)+1)] = r['context']
        if r['context'] in NAMES:
            if r['context'] in selected:
                raise ValueError('ambiguous context ' + r['context'])
            selected[r['context']] = r
    if set(NAMES) != selected.keys():
        raise ValueError(set(NAMES) - selected.keys())

    def resolve(marker, p):
        dest = relative(p)
        trace = dict(at=hex(p-1), target=hex(dest))
        if marker == 2:
            mode, value = fixups[dest]
            trace[mode] = value
            if mode == 'bind':
                return value.split('/')[-1].lstrip('_'), trace
            dest = int(value, 16) - bias
        if dest not in names and data[dest] & 31 in (3, 16, 17, 18):
            start = relative(dest + 8)
            if 0 < start < len(data):
                trace['short_only'] = True
                return data[start:data.index(b'\0', start)].decode(), trace
        return names.get(dest), trace

    # Accept a deliberately small grammar. Avoid splicing arbitrary symbolic
    # references into Swift substitutions, which depend on their original context.
    _, lo, size = sec['__swift5_typeref']
    result = {}
    symbols = set()
    for context in NAMES:
        r = selected[context]
        base = int(r['offset'], 16)
        stride, count = struct.unpack_from('<HI', data, base+10)
        if len(r['fields']) != count:
            raise ValueError('missing field name')
        group = result[context] = {}
        for i, field in enumerate(r['fields']):
            ptr = base + 20 + stride*i
            cur = relative(ptr)
            if cur == ptr:
                continue
            if not lo <= cur < lo+size:
                raise ValueError('type reference outside section')
            start = cur
            refs, pattern = [], ''
            while cur < lo+size and data[cur]:
                marker = data[cur]
                if marker in (1, 2):
                    symbol, trace = resolve(marker, cur+1)
                    trace['symbol'] = symbol
                    refs.append(trace)
                    if symbol and symbol.startswith('$s'):
                        symbols.add(symbol)
                    pattern += '@'
                    cur += 5
                elif 32 <= marker < 127:
                    pattern += chr(marker)
                    cur += 1
                else:
                    if marker != 12:
                        raise ValueError('unsupported reference encoding')
                    # Preserve marker 0x0c and its displacement as opaque bytes.
                    pattern += '!'
                    cur += 5
            if not refs and '!' not in pattern:
                symbols.add('$s'+pattern)
            group[field] = dict(field_type_at=hex(ptr), slot_bytes=data[ptr:ptr+4].hex(),
                                typeref=hex(start),
                                pattern=pattern, refs=refs, raw=data[start:cur+1].hex())
    # Ask the toolchain to read tuple labels, optionality and function
    # attributes. Use standard substitutions so no new words enter the
    # demangler's identifier dictionary. Restrict to shapes without Si/Su
    # literals or dependent substitutions. Restore the two actual atoms last.
    allowed = """
        @ @Sg Say@G Say@GSg Shy@G SDySS@G SDy@SdG SDy@@G @_Say@Gt
        Sb@Ybc @SgyYbc y@YbcSg @7capture_@8deadlinetSg
        SS2id_@Sg9startedAttSg SS2id_@Sg11submittedAttSg
        y@Kc y@KcSg @yc @_@t @_SS4namet @_Sd8durationSS6actiont @5until_t
        @5value_Sb9relativeXSb0B1YSdSg5speedt @_@Sg16frameTokenTotalst
        SS7checkID_@7outcomeSSSg11explanationt
    """.split()
    probes = {p: '$s'+p.replace('@', 'Si', 1).replace('@', 'Su') for p in allowed}
    # AA reuses the first symbolic reference in these two exact shapes.
    probes['@2dy_AA2dxt'] = '$sSi2dy_Si2dxt'
    stream = 'ScSy@G6stream_@yAA_G12continuationt'
    probes[stream] = '$sScSySiG6stream_ScS12ContinuationVySi_G12continuationt'
    pretty = demangle(symbols.union(probes.values()))
    for group in result.values():
        for row in group.values():
            pattern, refs = row['pattern'], row['refs']
            if '!' in pattern:
                continue
            if not refs:
                value = pretty['$s'+pattern]
                if not value.startswith('$s'):
                    row['type'] = value
                continue
            if pattern not in probes:
                continue
            args = []
            for ref in refs:
                name = ref['symbol']
                if name in pretty:
                    name = pretty[name].removeprefix('nominal type descriptor for ')
                if not name or name.startswith('$') or 'descriptor' in name:
                    break
                args.append(name)
            if len(args) != len(refs):
                continue
            if pattern == stream and args[1] != 'Swift.AsyncStream.Continuation':
                raise ValueError('unknown continuation')
            shape = pretty[probes[pattern]]
            if shape.startswith('$s') or 'Swift.Int' not in shape:
                raise ValueError(pattern)
            row['type'] = re.sub(r'Swift\.(U?)Int\b', lambda m: args[int(bool(m[1]))], shape)
    return result


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('Usage: python3 tools/member_types.py old.zip new.zip')
    report = json.loads((ROOT/'evidence/builds.json').read_text())
    both = {side: extract(path, report[side]['sha256'])
            for path, side in zip(sys.argv[1:], ('earlier', 'later'))}
    print(json.dumps(both, indent=2))
