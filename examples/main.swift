import Foundation

// Read dimensions as a batch so the independent Python oracle needs one process.
while let line = readLine() {
    let a = line.split(separator: " ").compactMap { Int($0) }
    precondition(a.count == 6)
    let result = fit(FrameSize(width: a[0], height: a[1]),
                     padding: FrameSize(width: a[2], height: a[3]),
                     patch: a[4], budget: a[5])
    if let size = result {
        print(size.width, size.height)
    } else {
        print("none")
    }
}

// Byte-level conformance vectors only. No video capture or timing measurements.
func emit(_ time: UInt64, _ display: Int64?, _ active: UInt8?, _ cursor: UInt8?,
          _ x: Int32?, _ y: Int32?) {
    print(AnnexBSEI.encodeDualSEI(ntp64: time, submitMonoUs: 1, displayMonoUs: display,
          activeDisplay1Based: active, cursorDisplay1Based: cursor,
          cursorX: x, cursorY: y).base64EncodedString())
}
emit(0, nil, nil, nil, nil, nil)
emit(.max, -2, 1, nil, nil, nil)
emit(1, 0, 2, 1, .min, .max)
emit(2, 1, 2, 1, 0, 0)
