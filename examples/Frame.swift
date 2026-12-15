/*
Portions of the reference examples are adapted from Skydive-Research by leezhuuuuu.
The following notice applies to the adapted material.

MIT License

Copyright (c) 2026 Skydive-Research Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
*/

import Foundation

public enum AnnexBSEI {

    public static let customTimeUUID = Data([
        0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x47, 0x77,
        0x88, 0x99, 0x54, 0x49, 0x4D, 0x45, 0x00, 0x01
    ])
    public static let customViewUUID = Data([
        0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x47, 0x77,
        0x88, 0x99, 0x56, 0x49, 0x45, 0x57, 0x00, 0x01
    ])

    public static func wrapNALU(_ rbsp: Data) -> Data {
        var out = Data([0x00, 0x00, 0x00, 0x01, 0x06])
        out.reserveCapacity(rbsp.count + 16)
        var zeroRun = 0
        for byte in rbsp {
            if zeroRun == 2 && byte <= 0x03 {
                out.append(0x03)
                zeroRun = 0
            }
            out.append(byte)
            zeroRun = (byte == 0) ? (zeroRun + 1) : 0
        }
        out.append(0x80)
        return out
    }

    public static func encodeDualSEI(
        ntp64: UInt64,
        submitMonoUs: UInt64,
        displayMonoUs: Int64?,
        activeDisplay1Based: UInt8?,
        cursorDisplay1Based: UInt8?,
        cursorX: Int32?,
        cursorY: Int32?
    ) -> Data {
        var timePayload = Data([0x05, 0x28]) + customTimeUUID
        timePayload.appendBigEndian(ntp64)
        timePayload.appendBigEndian(submitMonoUs)
        timePayload.appendBigEndian(UInt64(bitPattern: displayMonoUs ?? Int64.min))

        var out = wrapNALU(timePayload)
        if let viewIdx = activeDisplay1Based, viewIdx >= 1 {
            var viewPayload = Data([0x05, 0x1A]) + customViewUUID
            viewPayload.append(viewIdx)
            if let curIdx = cursorDisplay1Based, curIdx >= 1, let x = cursorX, let y = cursorY {
                viewPayload.append(curIdx)
                viewPayload.appendBigEndian(UInt32(bitPattern: x))
                viewPayload.appendBigEndian(UInt32(bitPattern: y))
            } else {
                viewPayload.append(Data(count: 9))
            }
            out.append(wrapNALU(viewPayload))
        }
        return out
    }
}

private extension Data {
    mutating func appendBigEndian<T: FixedWidthInteger>(_ value: T) {
        var be = value.bigEndian
        Swift.withUnsafeBytes(of: &be) { append(contentsOf: $0) }
    }
}

// Return the largest exact uniform scale that fits, rounded down to even pixels.
// Compare rational scales by cross multiplication. Limits keep products in Int64.
struct FrameSize: Equatable {
    let width: Int
    let height: Int
}

func fit(_ src: FrameSize, padding: FrameSize, patch: Int, budget: Int) -> FrameSize? {
    guard (2...1_000_000).contains(src.width), (2...1_000_000).contains(src.height),
          (0...1_000_000).contains(padding.width), (0...1_000_000).contains(padding.height),
          (1...1_000_000).contains(patch), budget > 0 else { return nil }
    var best = (n: 0, d: 1)
    for columns in 1...min(255, budget) {
        let rows = min(255, budget / columns)
        let w = min(src.width, columns * patch - padding.width)
        let h = min(src.height, rows * patch - padding.height)
        guard w >= 2, h >= 2 else { continue }
        let (n, d) = w * src.height <= h * src.width ? (w, src.width) : (h, src.height)
        if n * best.d > best.n * d { best = (n, d) }
    }
    let w = (src.width * best.n / best.d) & ~1
    let h = (src.height * best.n / best.d) & ~1
    guard w >= 2, h >= 2 else { return nil }
    let cols = (w + padding.width + patch - 1) / patch
    let rows = (h + padding.height + patch - 1) / patch
    precondition(cols <= 255 && rows <= 255 && cols * rows <= budget)
    return FrameSize(width: w, height: h)
}
