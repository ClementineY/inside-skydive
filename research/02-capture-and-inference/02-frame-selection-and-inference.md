[Inside Skydive](../../README.md) / [Research](../README.md) / 02 · Capture and inference

# Which frames reach inference?

## 1. Streaming input and visual budgets

OpenAI describes a continuous desktop video feed and streamed speech. The Mac client makes a distinction within that feed. `SkydiveAppSession` tracks `latestCapture` and `lastInspectionCapture` separately, with deadlines for inspections. The nested inspection record contains an ID, display, source, start and submission. [Published behavior](../sources-and-evidence.md#p1-1) · [Session fields](../../evidence/index.md#skydive)

![Frame telemetry ties a capture timestamp to a frame ID, two metric groups and token totals.](../../assets/telemetry.svg)

The inspection-start, pending and timeout labels describe a request that can remain unresolved. No measured resolution, sampling frequency or token budget is attached to those labels. The [build comparison](../../evidence/README.md#findings-shared-by-both-builds) records which numerical claims could not be verified.

## 2. Frame selection and injection

The [transceiver records](../../evidence/index.md#skydivetransceiver) place `frameID`, `eventID`, a capture timestamp, metrics and token totals on the same frame. The nested `Metrics` structure has separate `service` and `engine` fields. This is the strongest client-side evidence that service latency and engine latency were intended to be analyzed separately.

| Stage | Evidence in both executables | What an actual trace would need to show |
| --- | --- | --- |
| Arrival | `input_frame_received_ts`, `input_frame_enqueued_ts` | Whether all received frames enter the queue |
| Selection | `polling_for_input_frame_ms`, `wait_to_inject_ms` | Which frame IDs are skipped while output is being produced |
| Preparation | `input_prepare_ms`, `input_frame_injected_ts` | Whether preparation overlaps queueing or model work |
| Completion | `frame_completed_ts`, input and output token totals | How many tokens were charged to each completed frame |

The session records an ordinary capture and a separate inspection capture with its own deadline. The inspection record carries a display and source. A close-up request can therefore stay pending as the ordinary stream advances. Neither record specifies a tile ceiling. For a composed picture of width W and height H, a square grid of side p costs `ceil(W / p) × ceil(H / p)` cells. Count the thumbnail strip before rounding. The [proposed scaler](../05-reference-design/03-tile-scaling-and-sei-parsing.md#visual-budget) shows why counting total pixel area can miss partially filled edge tiles. The relationship between cells and billed tokens remains unknown.

### Which frame survives a backlog?

![Oldest-first processing preserves order while latest-only selection skips intermediate frames.](../../assets/sampling.svg)

The diagram compares two queue rules at identical read boundaries. Oldest-first processing preserves brief transitions but accumulates delay when capture outruns consumption. Latest-only processing reduces the age of the next frame but can miss a menu that opens and closes between reads.

To distinguish these policies, join capture, receipt and injection events by session and frame ID. A missing injection alone is ambiguous. The frame could have been dropped before reaching the queue. Check receipt first, then compare the selected frame with the newest eligible frame at each read. Treat explicit inspection requests separately.

### Can an update be traced to one frame?

Both builds expose `frameID` on `FrameTelemetry`. The [update declaration](../../evidence/index.md#skydivetransceiver) has its own `id` and the same capture-time field, but no explicit `frameID`. Equating the two IDs would invent a relationship that the declarations leave open.

The [type records](../../evidence/member-types.md#skydivetransceiverskydiveappeventframetelemetry) narrow the join further. The capture field is `Int64` on telemetry and `Int64?` on an update. The telemetry ID is `UInt64` and the update ID is a string. Separately, `AVASTiming.FrameKey` combines a session UUID and an `Int64` capture value. Its use in `AVASTiming.Command.frame` is optional. This is direct evidence for a session-scoped timing key. The mapping from the transport’s string session ID to that UUID remains unknown.

| Observation | Treatment when analyzing latency |
| --- | --- |
| Update has no capture value | Retain it in the update count. Exclude it from capture latency and report the missing count. |
| Several telemetry rows share a capture in one session | Count distinct frame IDs. Keep repeated reports for one frame separate from collisions across frames. |
| Inspection has a submission | Its optional tuple holds an integer capture and a continuous-clock deadline. Subtracting these directly has no defined unit. |
| Metrics are incomplete | Service and engine are separate optional string-to-double dictionaries. Missing entries and zero values carry different information. |

The completion records also use different representations. `CommandCompletionTiming` stores two durations as doubles alongside a transceiver moment and a Foundation date. `CommandTiming` has optional signed integer millisecond fields. A comparison needs a common event identity and a measured rounding rule before treating a one-millisecond difference as latency.

In a session trace, group candidate frames by capture time within the session. Keep collisions as ambiguous matches and unmatched updates as gaps. Even a unique match establishes only a candidate source picture. Confirming that the model used it requires evidence from the injection step.

## 3. What the timing labels leave open

The client has a diagnostic for an overloaded remote video queue. It also names preparation, injection and completion separately. A queue can exist under several scheduling policies. Neither a queue label nor a completion timestamp tells us which pictures were skipped.

The split between service and engine metrics is particularly useful. The client can represent measurements from different stages without implementing the model itself. Inferring a persistent attention cache, a context limit or a particular decoding strategy from those field names would go beyond the evidence.

## 4. Output and long sessions

The [33 command names](../03-execution-and-review/01-command-dispatch-and-recovery.md#31-the-33-command-kinds) and four update operations are recoverable in both builds. They describe the representation at the client boundary. A gateway could translate any of several model output formats into those events. A compact model-side language, speculative decoding and a particular number of reasoning levels remain separate claims.

Both clients include `window_index` and `compaction_count`. The newer client also exposes `ContextWindowHistory` with current, previous and pending-reset fields. The latter is a record of window state, not a measurement of the model's context length. A [task checkpoint](../03-execution-and-review/01-command-dispatch-and-recovery.md#5-persistence-and-reconnect) can help resume work even if a model cache has been discarded.

---

[Screen capture and WebRTC](01-screen-capture-and-webrtc.md) · [Research index](../README.md) · [Session and update protocol](03-session-and-update-protocol.md)
