"""Index named Swift field descriptors in a thin arm64 Mac executable."""
import hashlib
import json
import struct
import sys
from pathlib import Path
from zipfile import ZipFile

MEMBER = 'ChatGPT.app/Contents/Resources/Skydive.app/Contents/MacOS/Skydive'


def index(data):
    def read(fmt, pos):
        return struct.unpack_from('<' + fmt, data, pos)

    magic, cpu, _, _, count, size = read('6I', 0)
    if (magic, cpu) != (0xfeedfacf, 0x100000c):
        raise ValueError('expected thin arm64 Mach-O')
    sections = {}
    pos = 32
    for _ in range(count):
        cmd, length = read('II', pos)
        if length < 8 or pos + length > 32 + size:
            raise ValueError('invalid load command')
        if cmd == 0x19:
            for i in range(read('I', pos + 64)[0]):
                name, seg, addr, n, start = read('16s16sQQI', pos + 72 + 80*i)
                if seg.rstrip(b'\0') == b'__TEXT':
                    sections[name.rstrip(b'\0').decode()] = (addr, n, start)
        pos += length
    base, length, start = sections['__swift5_fieldmd']

    # Direct nominal references below use differences of file offsets.
    # Confirm all file-backed text sections share a single address bias.
    if len({addr - off for addr, n, off in sections.values() if n and off}) != 1:
        raise ValueError('nonuniform __TEXT mapping')

    def relative(offset, section):
        address = base + offset - start + read('i', offset)[0]
        addr, n, filepos = sections[section]
        if not addr <= address < addr + n:
            return None
        return filepos + address - addr

    def string(offset):
        return data[offset:data.index(b'\0', offset)].decode('utf8')

    def qualified(desc):
        # Swift context parents are relative indirectable pointers.
        # Stop at indirect, anonymous or unsupported contexts.
        parts = []
        seen = set()
        while 0 <= desc <= len(data)-12 and desc not in seen:
            seen.add(desc)
            tag = read('I', desc)[0] & 31
            if tag not in (0, 16, 17, 18):
                break
            name_pos = desc + 8 + read('i', desc + 8)[0]
            if not 0 <= name_pos < len(data):
                break
            parts.append(string(name_pos))
            parent = read('i', desc + 4)[0]
            if not parent or parent & 1:
                break
            desc += 4 + parent
        return '.'.join(reversed(parts))

    records = []
    pos = start
    while pos < start + length:
        kind, stride, count = read('HHI', pos + 8)
        end = pos + 16 + count*stride
        if stride < 12 or end > start + length:
            raise ValueError('invalid field descriptor')
        ref = relative(pos, '__swift5_typeref')
        # A symbolic reference 0x01 has a relative pointer to a context
        # descriptor. Resolve only direct local nominal type references.
        if ref is not None and data[ref] == 1:
            desc = ref + 1 + read('i', ref + 1)[0]
            if 0 <= desc < len(data)-12 and read('I', desc)[0] & 31 in (16,17,18):
                name = string(desc + 8 + read('i', desc + 8)[0])
                fields = []
                for off in range(pos + 16, end, stride):
                    key = relative(off + 8, '__swift5_reflstr')
                    if key is not None:
                        fields.append(string(key))
                records.append(dict(type=name, context=qualified(desc),
                                    kind={0: 'struct', 1: 'class', 2: 'enum',
                                          3: 'multi-payload enum'}.get(kind, str(kind)),
                                    offset=hex(pos), fields=fields))
        pos = end
    return records


if __name__ == '__main__':
    path = Path(sys.argv[1])
    if path.suffix == '.zip':
        with ZipFile(path) as z:
            data = z.read(MEMBER)
    else:
        data = path.read_bytes()
    records = index(data)
    print(json.dumps(dict(sha256=hashlib.sha256(data).hexdigest(),
                          records=records), indent=2))
