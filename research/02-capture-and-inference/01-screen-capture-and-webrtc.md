[Inside Skydive](../../README.md) / [Research](../README.md) / 02 · Capture and inference

# How screen capture, audio and WebRTC fit together

## 1. Native capture and audio

[OpenAI](../sources-and-evidence.md#p1-1) describes continuous desktop video and streamed speech. Apple’s [ScreenCaptureKit documentation](../sources-and-evidence.md#p2-24) provides context for interpreting the linked frameworks. A dependency alone cannot establish a particular audio sample rate, codec configuration or headset behavior.

The [package reader](../../tools/package_report.py) finds ScreenCaptureKit, CoreAudio, VideoToolbox and LiveKitWebRTC in the load commands. Both clients include an audio-clear event. `TransceiverAudioSpan` has timing, sample and buffer fields, including when a span was consumed. A cleared input buffer and a muted microphone are different states. The former concerns data already collected.

### Three clocks in the capture path

| Record in both builds | Available evidence | Missing link |
| --- | --- | --- |
| `ExternalScreenFrame` | Pixels, display generation and an encoding callback | Whether encoding completed for this frame |
| `TransceiverAudioSpan` | Time, samples, buffers and `consumedAt` | Which samples were available when the model chose an action |
| `FrameTelemetry` | Capture timestamp, frame ID and processing metrics | A shared time base with the audio span |

The [descriptor index](../../evidence/index.md) gives the fields in each record. To test whether a spoken correction arrived in time, first identify the clock and units of each timestamp. Align the end of the distinguishing word with the decision boundary. Comparing buffer consumption directly with a video capture timestamp could reverse the apparent order of events.

## 2. Startup and steady state

The client includes a reservation table and four named warm-up states. The same binaries contain WebRTC configuration strings. These artifacts establish that startup has its own state. They do not measure startup time or identify the settings negotiated by a live connection. [RFC 8825](../sources-and-evidence.md#p2-21) distinguishes connection establishment from media transport. Use that distinction when reading the trial names below. The [registry](../sources-and-evidence.md#p2-20) supplies names, while the executable supplies the values.

### Six settings in one literal

The [report](../../evidence/builds.json) locates the full concatenation under `transport_and_context` in each build. Splitting the string at the end of each value gives the following configuration.

| Field trial | Value | Intended area |
| --- | --- | --- |
| WebRTC-ForceDtls13 | Enabled | Transport handshake |
| WebRTC-Sctp-Snap | Enabled | SCTP setup |
| WebRTC-IceHandshakeDtls | Enabled | Connection establishment |
| WebRTC-ProbingScreenshareBwe | 2.0,2875,80,40,-60,3 | Screen-share bandwidth estimation |
| WebRTC-Pacer-PadInSilence | Enabled | Pacing while the screen is quiet |
| WebRTC-Bwe-ProbingBehavior | min_packet_size:0 | Probe packet sizing |

The [WebRTC registry](../sources-and-evidence.md#p2-20) listed five of these six names when checked. The exact spelling `WebRTC-ForceDtls13` was absent. The evidence for all six strings comes from the two executables. The registry is a moving reference and cannot establish which revision the client shipped.

A single literal establishes the exact grouping. It does not show that a particular peer connection received the setting. In the [Mac client](../../evidence/index.md), `PictureMode` distinguishes live and four warm-up states, ending in warmupSent. The outbound counters separately include target bitrate, retransmitted packets and total send delay. First-frame startup and sustained motion therefore have different instrumentation.

## 3. Why scene metadata must match the picture

The same screen coordinate can identify different targets after a display switch. Both builds carry display generation on the encoding side and in local reply progress. This makes the version of the coordinate system relevant to both capture and execution.

The client has an `ExternalScreenFrame` record with pixels, SEI, a keyframe request, a display generation and an encoding callback. `FrameMetadata` also pairs SEI with a keyframe request and callback. That is direct evidence of a per-frame association. A field named SEI cannot identify either payload's byte order or prove that two records appeared in every frame.

### What crosses the encoder boundary?

Both `ExternalScreenFrame` and `FrameMetadata` declare the same optional callback signature. Its argument resolves to `ExternalScreenFrame.Output` in each case. The [member reader](../../evidence/member-types.md#skydivetransceiverexternalscreenframe) recovers this relationship even though the type of `pixels` remains unresolved.

```mermaid
flowchart LR
    F["ExternalScreenFrame"] -->|onEncoded argument| O["Output"]
    M["FrameMetadata"] -->|onEncoded argument| O
    O -. "same four fields" .-> E["Peer.EncodedFrame"]
    E -->|acceptedAt| T["TransceiverMoment"]
```

| Boundary | Declared representation | What remains open |
| --- | --- | --- |
| Frame and metadata | Both hold `sei: Data`. The frame has `forceKeyFrame: Bool` and metadata has `keyframeRequest: Int?`. | Whether the bytes are empty, and how a numbered request maps to a Boolean |
| Encoder result | `data: Data`, `width: Int`, `height: Int`, `keyFrame: Bool` | Whether a particular request produced a keyframe |
| Peer record | The same four names and types plus `acceptedAt: TransceiverMoment` | Whether bytes were copied, when the network sent them and when the peer decoded them |

The result has no reflected display generation even though the input frame has one. A trace based only on output dimensions could confuse two displays with the same size. To establish continuity, retain the input generation alongside the callback and correlate the output bytes with the peer record. Identical values alone would still leave buffer ownership unresolved.

## 4. Coordinate spaces

![Map the active rectangle into desktop points separately from the two thumbnails.](../../assets/geometry.svg)

The drawing diagnostic specifies picture pixels as the units for both drawing and clicks. A separate diagnostic describes display bounds in desktop points. The fields `display_points_per_pixel` and `window_frame_screen_points` provide independent evidence of the conversion boundary.

The local capture descriptor distinguishes active size from frame size. `MultiDisplayComposition` stores an active rectangle, active index, tiles and placeholder. A separate thumbnail batch has a completeness field. Before mapping a pixel, identify which rectangle owns it and subtract that rectangle's origin. A point in a thumbnail cannot use the active display's transform. The display generation in both the screen frame and reply progress offers a way to detect a switch during a pending action.

### Mapping a point across displays

Let the active image rectangle begin at (u₀, v₀) with dimensions (w, h) in picture pixels. Let the desktop display begin at (X, Y) with size (W, H) in points. For positive dimensions, aligned axes and a shared top-left convention, use

```text
x = X + (u − u₀) × W / w
y = Y + (v − v₀) × H / h
```

Check that `u₀ ≤ u < u₀ + w` and `v₀ ≤ v < v₀ + h` before converting. A display to the left of the primary screen can have a negative X. Clamping x to zero would put a valid target on the wrong display. Rotation requires a separate transform. If the display generation changed, the previous rectangle may no longer describe the target.

The [proposed metadata format](../05-reference-design/02-frame-metadata-and-session-resume.md) separates capture time from viewport identity. The Mac field names alone cannot confirm a wire layout.

### Which timestamp should win?

A capture time identifies when the picture was sampled. A monotonic submission time measures elapsed work on the submitting device. A display marker describes a different event again. Match metadata by frame identity first. Subtract timestamps only within a shared clock domain or after calibration. A more recent network arrival can still describe an older display configuration.

The `FrameKey` record combines session and capture. The corresponding command record uses a capture timestamp and a command ID. These identifiers have different scopes. See [input and rendering](../03-execution-and-review/01-command-dispatch-and-recovery.md) for what the client retains while a command waits.

---

[Response time and task completion](../01-performance/01-response-time-and-task-speed.md) · [Research index](../README.md) · [Frame selection and inference](02-frame-selection-and-inference.md)
