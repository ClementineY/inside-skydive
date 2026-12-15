[Inside Skydive](../../README.md) / [Research](../README.md) / 05 · Reference design

# Sizing a frame and reading its H.264 metadata

The Mac builds expose frame metadata and a display generation. The [field index](../../evidence/index.md#skydivetransceiver) does not specify a scaling policy or a byte layout. This chapter implements one proposed design and tests it independently of the Mac client.

## Run the checks

From the repository root, with Python 3.9+ and a Swift compiler on the path, run

```sh
python3 -B examples/check_frames.py
```

The [test suite](../../examples/check_frames.py) compiles the [Swift implementation](../../examples/Frame.swift) and [driver](../../examples/main.swift) in a temporary directory. Python sends a batch of sizing requests, compares each answer with a separate grid search and decodes the bytes returned by the Swift writer. No desktop session or model is involved.

## Visual budget

![A 174 by 96 image occupies 18 tiles, including three partial tiles.](../../assets/tiles.svg)

A picture 174 pixels wide spans six 32-pixel columns. Its last column uses only 14 pixels. Dividing the total area by the area of one tile misses the shape of the unused space. Compute `ceil((w + padX) / patch) × ceil((h + padY) / patch)` on the composed image.

### Why the loop only needs one row count per column count

For a fixed column count, increasing the available rows can only increase or preserve the largest feasible scale. The Swift implementation therefore tests the largest legal row count for each column count. It limits each axis to 255 tiles, caps the scale at one and compares fractions by cross multiplication. Inputs are bounded to keep the arithmetic representable on a 64-bit host.

```swift
    for columns in 1...min(255, budget) {
        let rows = min(255, budget / columns)
        let w = min(src.width, columns * patch - padding.width)
        let h = min(src.height, rows * patch - padding.height)
        guard w >= 2, h >= 2 else { continue }
        let (n, d) = w * src.height <= h * src.width ? (w, src.width) : (h, src.height)
        if n * best.d > best.n * d { best = (n, d) }
    }
```

The [Python comparison](../../examples/check_frames.py) tries every legal pair of row and column counts with exact fractions. It checks 1,083 sizing cases, including portrait and landscape strips and the axis cap. Four more requests check invalid parameters.

### Rounding and impossible budgets

One 32-pixel column with one pixel of padding leaves 31 pixels. The previous upward rounding produced 32 active pixels, or 33 after padding. The corrected function rounds each scaled dimension down to an even number. For a square 32-pixel source and one column and row, the active result is 30 × 30. If either dimension falls below two pixels, the function returns `nil`. It checks the final padded budget again before returning a size.

The objective maximizes the uniform scale **before** even rounding. Quantizing the two dimensions can slightly change the aspect ratio. Use the actual returned rectangle in the [coordinate transform](../02-capture-and-inference/01-screen-capture-and-webrtc.md#mapping-a-point-across-displays).

## Read the entire access unit

The [Swift writer](../../examples/Frame.swift) emits a timing record and optionally a viewport record. The [Python reader](../../examples/check_frames.py) accepts the writer’s restricted metadata stream, with four-byte start codes and one message per NAL unit. It does not decode general video or network traffic.

| Boundary | Time | View |
| --- | ---: | ---: |
| Body after removing the identifier | 24 B | 10 B |
| Payload including the 16-byte identifier | 40 B | 26 B |
| With type and length before escaping and trailing bits | 42 B | 28 B |

Split the stream before removing emulation-prevention bytes. Otherwise an escaped sequence inside a timestamp can look like a start code. After unescaping, check the declared length before slicing the identifier and unpacking the body. In Python, `>QQq` reads two unsigned 64-bit values and one signed display time. The viewport uses `>BBii` for two display indices and two signed coordinates.

| Check | Expected result |
| --- | --- |
| Time only, display time at the reserved minimum | Preserve the capture and submission values and mark display time unknown |
| Missing cursor versus a cursor at the origin | Preserve a valid zero coordinate when the cursor index is present |
| Reversed order or identical duplicates | Return the same two records |
| Conflicting timestamps | Reject the association rather than choosing the last record |
| Truncated timing unit, bad length, invalid escape or oversized input | Reject the stream before returning a partial result |

A complete timing unit is valid on its own. Losing a whole optional viewport unit cannot be distinguished from its deliberate omission without an enclosing record count. The reader leaves geometry unavailable in either case. See the [receiver invariants](02-frame-metadata-and-session-resume.md#receiver-invariants).

---

[Frame metadata and session recovery](02-frame-metadata-and-session-resume.md) · [Research index](../README.md) · [Minimal full-duplex test](../06-validation/README.md)
