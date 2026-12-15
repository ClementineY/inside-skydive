"""Compile the Swift example and compare it with independent integer and byte checks."""
import base64
from fractions import Fraction
from itertools import product
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
START = bytes.fromhex('00000001')
TIME = bytes.fromhex('1122334455664777889954494d450001')
VIEW = bytes.fromhex('11223344556647778899564945570001')


def decode(stream):
    """Read only the writer's four-byte start codes and one SEI message per NAL."""
    if not stream.startswith(START) or len(stream) > 4096:
        raise ValueError('expected a bounded metadata stream')
    records = {}
    for nal in stream.split(START)[1:]:
        if nal[:1] != b'\x06' or nal[-1:] != b'\x80':
            raise ValueError('NAL header or trailing bits')
        body = bytearray()
        zeros = 0
        for i, byte in enumerate(nal[1:-1], 1):
            if zeros == 2 and byte <= 3:
                if byte != 3 or nal[i+1] > 3:
                    raise ValueError('invalid escape')
                zeros = 0
                continue
            body.append(byte)
            zeros = zeros + 1 if byte == 0 else 0
        if len(body) < 18 or body[0] != 5 or body[1] != len(body) - 2:
            raise ValueError('SEI framing')
        tag, data = bytes(body[2:18]), bytes(body[18:])
        if tag == TIME and len(data) == 24:
            capture, submit, display = struct.unpack('>QQq', data)
            value = capture, submit, None if display == -(1 << 63) else display
        elif tag == VIEW and len(data) == 10:
            active, cursor, x, y = struct.unpack('>BBii', data)
            if not active or (not cursor and (x or y)):
                raise ValueError('display mapping')
            value = active, (cursor, x, y) if cursor else None
        else:
            raise ValueError('unrecognized record or length')
        if tag in records and records[tag] != value:
            raise ValueError('conflicting records')
        records[tag] = value
    if TIME not in records:
        raise ValueError('missing time')
    return records[TIME], records.get(VIEW)


def exhaustive(w, h, px, py, patch, budget):
    # Enumerate every feasible rectangle, independently of the Swift shortcut.
    scale = Fraction(0)
    for cols in range(1, min(255, budget) + 1):
        for rows in range(1, min(255, budget // cols) + 1):
            scale = max(scale, min(1, Fraction(cols * patch - px, w),
                                  Fraction(rows * patch - py, h)))
    a, b = int(w * scale) & ~1, int(h * scale) & ~1
    return f'{a} {b}' if min(a, b) >= 2 else 'none'


class FrameChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = list(product((2, 31, 32, 33, 174), (3, 32, 96),
                                 (0, 1, 31), (0, 1, 32), (2, 32), (1, 2, 6, 18)))
        cls.cases += [(3840, 2160, 112, 0, 32, 768), (2160, 3840, 0, 112, 32, 2048),
                      (16384, 128, 0, 0, 32, 1024)]
        invalid = [(32, 32, 0, 0, 0, 1), (32, 32, -1, 0, 32, 1),
                   (32, 32, 0, 0, 32, 0), (1, 2, 0, 0, 1, 1)]
        lines = ''.join(' '.join(map(str, c)) + '\n' for c in cls.cases + invalid)
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / 'check'
            subprocess.run(['swiftc', '-module-cache-path', tmp + '/modules',
                            'Frame.swift', 'main.swift', '-o', exe], cwd=ROOT, check=True)
            out = subprocess.check_output([exe], input=lines, text=True).splitlines()
        cls.sizes = out[:-4]
        cls.wires = [base64.b64decode(x, validate=True) for x in out[-4:]]

    def test_sizing(self):
        self.assertEqual(len(self.sizes), len(self.cases) + 4)
        for case, actual in zip(self.cases, self.sizes):
            self.assertEqual(actual, exhaustive(*case), case)
        self.assertEqual(self.sizes[-4:], ['none'] * 4)

    def test_records(self):
        self.assertEqual([decode(w) for w in self.wires], [
            ((0, 1, None), None), ((2**64 - 1, 1, -2), (1, None)),
            ((1, 1, 0), (2, (1, -2**31, 2**31-1))), ((2, 1, 1), (2, (1, 0, 0)))])

    def test_order_and_duplicates(self):
        raw = self.wires[2]
        _, timing, view = raw.split(START)
        self.assertEqual(decode(START + view + START + timing), decode(raw))
        self.assertEqual(decode(raw + raw), decode(raw))
        with self.assertRaisesRegex(ValueError, 'conflicting'):
            decode(raw + self.wires[0])

    def test_invalid_records(self):
        raw = self.wires[0]
        for end in range(len(raw)):
            with self.assertRaises(ValueError):
                decode(raw[:end])
        for broken in (raw.replace(TIME, VIEW), raw[:6] + b'\x27' + raw[7:],
                       raw.replace(b'\x00\x00\x03', b'\x00\x00\x03\x04', 1),
                       raw * 128):
            with self.assertRaises(ValueError):
                decode(broken)


if __name__ == '__main__':
    unittest.main(verbosity=2)
