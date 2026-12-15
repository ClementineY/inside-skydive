# Inside Skydive · Reverse engineering the macOS client

**How does a command stay tied to the screen that prompted it?** We traced a video capture timestamp through the Swift metadata of two Skydive builds bundled with ChatGPT for Mac. In both builds, frame telemetry requires the timestamp and a command update can omit it. We also followed two different pointers to the same `Update` type, connecting the incoming command array to the Mac’s action queue.

[**Explore the binaries**](https://clementiney.github.io/inside-skydive/) · [Follow the bytes](evidence/README.md#from-a-type-entry-to-nine-fields) · [Reproduce the findings](evidence/README.md#reproduce) · [Research guide](research/README.md)

![A reconstruction of desktop capture, service updates and local input on the Mac.](assets/architecture.svg)

The arrows reconstruct possible handoffs from compiled records and [OpenAI’s description of the live feed](https://openai.com/index/meet-skydive/). Static analysis exposes the client’s data structures. It cannot show which checks ran for a particular click, how the server selected frames or how long a live action took.

## Follow one command through the client

Suppose a menu opens while the pointer is moving. The menu might disappear before a command arrives. Or the user might change the instruction while the menu stays open. The client has separate fields for those two kinds of change.

| Record | Build 1002518 | Build 1002552 | What survives at this boundary |
| --- | --- | --- | --- |
| [FrameTelemetry](evidence/index.md#skydivetransceiver) | `0xe7ec68` | `0xe8a994` | Frame ID, capture time, service and engine metrics |
| [Update](evidence/README.md#from-a-type-entry-to-nine-fields) | `0xe7ecdc` | `0xe8aa08` | Update ID, optional capture time, command and preview fields |
| [AppEventQueues.Action](evidence/index.md#skydive) | `0xe6c1ec` | `0xe77ea8` | Update, receipt time, display, steering, observation and stop gate |
| [DesktopInput.ReplyProgress](evidence/index.md#desktopcontrol) | `0xe7b830` | `0xe87510` | Display generation, steering revision and submission status |

The hexadecimal values are **file offsets**. Search either update offset in the [explorer](https://clementiney.github.io/inside-skydive/) to see all nine members. One detail matters for tracing a command. Of the two records that carry `inputVideoCaptureNTPMilliseconds`, only `FrameTelemetry` declares `frameID`. A shared timestamp alone cannot prove a unique frame-to-command match.

**Inspect the type evidence.** The [protocol reconstruction](research/02-capture-and-inference/03-session-and-update-protocol.md) follows the pointers and compares the nine update members with eight coding keys. The [type tables](evidence/member-types.md) show 266 decoded field and payload types per build, alongside 13 unresolved references.

## What else the binaries reveal

| Finding | Evidence |
| --- | --- |
| **33 command kinds, 19 local actions, 7 categories** | [Three Swift enums](research/03-execution-and-review/01-command-dispatch-and-recovery.md#31-the-33-command-kinds) explain why a wire command need not map to one local operation. |
| **Six WebRTC settings in one string** | [Transport configuration](research/02-capture-and-inference/01-screen-capture-and-webrtc.md#six-settings-in-one-literal) appears in both releases. A negotiated session can differ. |
| **Separate service and engine metrics** | [Frame telemetry](research/02-capture-and-inference/02-frame-selection-and-inference.md#2-frame-selection-and-injection) associates both with a capture time, frame ID and token totals. |
| **Nine task-store tables** | [Embedded SQL](evidence/index.md#sqlite-declarations) tracks revisions, pending writes, task ownership, files and history. |

## What changed between releases?

The [full comparison](evidence/README.md#what-changed-in-the-later-build) resolved **1,829** Swift field descriptors in 1002518 and **1,838** in 1002552. Matching short names and ordered members yielded 1,819 shared signatures, 10 earlier-only and 19 later-only. The later inventory includes `ContextWindowHistory`, with current, previous and pending-reset state. The fields leave the server’s context length open.

For the 198 records selected across both builds, a [second extraction path](evidence/README.md#cross-checking-the-selected-records) recovered the same short names and ordered members. Two required a separate scan of Swift constants.

## Research guide

| Section | Start here |
| --- | --- |
| [01 · Performance](research/01-performance/01-response-time-and-task-speed.md) | Read the published speedups and identify the missing latency intervals. |
| [02 · Capture and inference](research/02-capture-and-inference/01-screen-capture-and-webrtc.md) | Trace display geometry, WebRTC configuration and [frame selection](research/02-capture-and-inference/02-frame-selection-and-inference.md). |
| [03 · Execution and review](research/03-execution-and-review/01-command-dispatch-and-recovery.md) | Follow partial commands, interruption, [review decisions](research/03-execution-and-review/02-permissions-review-and-evaluation.md) and task recovery. |
| [04 · Streaming memory](research/04-streaming-memory/01-streaming-context-and-memory.md) | Compare possible ways to retain a task while the screen changes. |
| [05 · Reference design](research/05-reference-design/01-observation-to-action.md) | Inspect the [frame protocol](research/05-reference-design/02-frame-metadata-and-session-resume.md) and run the [Swift and Python examples](research/05-reference-design/03-tile-scaling-and-sei-parsing.md). |
| [06 · Minimal testing](research/06-validation/README.md) | Inspect the toy Transformer’s [failure under longer silence](research/06-validation/README.md#when-the-short-tests-stop-predicting-behavior). |

Sections 01–03 cover published behavior and Mac evidence. Section 04 compares hypotheses. Sections 05–06 test independent designs. The PyTorch results describe a controlled grid task and provide no measurement of Skydive.

[All chapters](research/README.md) · [Release hashes](evidence/README.md#archive-provenance) · [Raw records](evidence/builds.json) · [Offline explorer](evidence/explorer.html) · [Verification commands](experiments/README.md#reproduce-the-checks) · [Sources](research/sources-and-evidence.md)
