[Inside Skydive](../../README.md) / [Research](../README.md) / 04 · Streaming memory

# How a desktop agent can keep context while acting

OpenAI describes a desktop video feed that continues while actions are running. The user can also redirect the task. This creates two overlapping streams of activity. New observations can arrive while the client is still applying an earlier response.

![The Mac sends live observations, receives updates and captures the resulting screen state.](../../assets/desktop-loop.svg)

The [launch description](../sources-and-evidence.md#p1-1) establishes the visible behavior. The two executables tell us how the Mac client represents the overlap. They do not identify the software running on the server.

## Where the two directions meet

The most useful evidence is a field shared by two different records. Both `FrameTelemetry` and `Update` carry `inputVideoCaptureNTPMilliseconds`. One describes the processing of a picture. The other describes part of a response.

| Swift descriptor | Build 1002518 | Build 1002552 | What it carries |
| --- | --- | --- | --- |
| `SkydiveAppEvent.FrameTelemetry` | `0xe7ec68` | `0xe8a994` | Event and frame IDs, capture time, metrics and token totals |
| `SkydiveAppEvent.Update` | `0xe7ecdc` | `0xe8aa08` | Operation, ID, capture time, command, preview and partial content |
| `AppEventQueues.Action` | `0xe6c1ec` | `0xe77ea8` | Update, receipt time, display, steering, observation, stop gate and timing entry |

The first two records give the client a way to refer back to the picture that informed a response. The queue keeps additional context after receipt. This helps explain why the client can distinguish an old picture from a changed instruction. The offsets identify declarations in each executable. They are not timestamps or an execution trace.

[Inspect the transport fields](../../evidence/index.md#skydivetransceiver) · [Inspect the session fields](../../evidence/index.md#skydive)

## Four different measures of progress

| Research area | Unit of progress | What it leaves unanswered on a Mac |
| --- | --- | --- |
| [Overlapping speech](../sources-and-evidence.md#p2-1) | Audio emitted while input continues | Has a visual target been located? |
| [Aligned speech and action](../sources-and-evidence.md#p2-4) | A decision associated with a time interval | Is the intended window still active? |
| [GUI grounding](../sources-and-evidence.md#p2-10) | A target region in an image | Did a command reach the application? |
| [Desktop task evaluation](../sources-and-evidence.md#p2-13) | A verified change in the application | Which part of the response consumed the time? |

These publications provide comparison points. None establishes which implementation Skydive uses. In particular, an audio frame rate is not a desktop click rate. A UI preview can appear before the target application has received a complete action.

## Three kinds of memory after an interruption

| Question | Client evidence | What would resolve the uncertainty? |
| --- | --- | --- |
| Which picture prompted the action? | The update carries a capture time and the queue retains an observation. | A trace linking a specific frame to the decision |
| Which task changes survived? | A checkpoint carries `revision` and `lastUpdateID`. | The restored application state and the acknowledged update sequence |
| Which earlier tokens can the model still use? | The later build exposes `ContextWindowHistory`. | A controlled comparison of predictions before and after resuming |

The [build comparison](../../evidence/README.md#what-changed-in-the-later-build) places the new history record in the client. A successful task resume could come from a saved snapshot, a replayed prompt or retained model state. All three can produce the same first visible action.

## How much history must a streaming model retain?

Appending a new frame leaves the old causal prefix intact. Replacing an earlier frame can invalidate every later state that attended to it. A current screenshot may recover the visible layout while losing an earlier instruction or a selection that has scrolled out of view.

![Arithmetic comparison of three possible input budgets over ten minutes.](../../assets/history.svg)

These are capacity calculations. Multiply duration by the sum of visual and audio positions per second. For example, `600 × (4 × 64 + 12.5) = 161,100` positions before adding text and actions. None of these rates has been established for Skydive.

## What a cache estimate leaves out

For ordinary attention, the storage for unquantized keys and values is approximately

```text
bytes = 2 × batch × cached positions × full-attention layers
          × key/value heads × head width × bytes per element
```

The leading factor counts keys and values. For a hypothetical batch of one, eight full-attention layers, four KV heads, width 128 and two-byte elements, the cost is 16 KiB per position. A 768-position picture adds 12 MiB at that configuration. The same arithmetic for 32 full-attention layers gives 48 MiB. Neither figure includes the image encoder, recurrent state, allocator slack or model weights.

### How to distinguish three memory strategies

| Strategy | What survives a new frame | Stress case |
| --- | --- | --- |
| Sliding attention window | A bounded suffix of positions | The user refers to a label that has just left the window. |
| Recurrent or hybrid layers | A compressed state plus any full-attention history | A small visual edit reverses the meaning of a familiar layout. |
| Retrieval over past frames | A separate index and selected old observations | Two visually identical windows have different task identities. |

Use a scene where the label disappears, then returns at a different location. Ask separately for its old value and its current position. A model can remember one while failing the other. Score both, along with response delay and memory, before claiming that a smaller cache preserves desktop competence.

### How to test a restored session

A hybrid model can retain both attention keys and values and a separate recurrent state. Restoring only the keys and values can put the two components at different points in the conversation. With identical input and forced output tokens, compare the logits of a fresh pass and a resumed pass at the first decision after each frame. The [incremental baseline](../../experiments/vision-language-models.md#1-establish-a-correct-incremental-baseline) specifies what to record at the first disagreement.

## How far the evidence reaches

The local update enum distinguishes `begin`, `delta`, `ready` and `cancelled`. The separate `LiveTyping` record tracks bytes sent and interruption. This supports incremental delivery at the client boundary. It leaves open whether the model emitted those same operations or an intermediary converted another representation.

Likewise, the telemetry separates service and engine measurements. The app can receive those measurements without knowing the server's queue policy, cache layout or inference framework. The [build comparison](../../evidence/README.md) explains how to reproduce the client findings.

---

[Permissions, review and evaluation](../03-execution-and-review/02-permissions-review-and-evaluation.md) · [Research index](../README.md) · [A recoverable action loop](../05-reference-design/01-observation-to-action.md)
