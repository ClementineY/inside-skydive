[Inside Skydive](../../README.md) / [Research](../README.md) / 05 · Reference design

# Designing a client that can interrupt and resume work

## Client, gateway and model

**Design proposal.** The [client records](../../evidence/index.md) show a capture timestamp on updates and a separate action queue. This design asks how an independent application could preserve that relationship across a reconnect. The gateway and model boundaries are design choices.

The client produces visual observations and presents previews. A gateway joins frame metadata to observations, arbitrates a single pending action, and records acknowledgments. A swappable model adapter accepts observations and yields candidate actions. The proposed execution surface is an application controlled by the researcher. No product credentials, desktop input capture or production endpoints are required.

![The proposed client, gateway and model separate capture, validation and prediction.](../../assets/blueprint.svg)

| Proposed backend | Input policy | Evaluation goal |
|---|---|---|
| Public multimodal API | Send a changed view and capture again after an action receipt | Can each visible effect be traced to its original observation? |
| Self-hosted vision-language model | Request higher resolution when the target is ambiguous | Does inspection improve selection enough to offset the extra delay? |
| Persistent streaming session | Append observations and action feedback to a shared history | Does cached inference agree with a fresh pass after an interruption? |

## The smallest useful interface

Make the unit of work a proposal tied to an observation. The gateway needs enough information to distinguish a newer frame, a changed task and a duplicate delivery. Those are three independent cases even when they refer to the same pixel.

| Message | Minimum fields for the proposed design | Owned by |
| --- | --- | --- |
| Observation | session, frame ID, display generation, capture time, bounds | Client |
| Proposal | proposal ID, source frame, task revision, operation, target | Model adapter |
| Decision | proposal ID, accepted or declined, reason, local time | Client |
| Effect | proposal ID, applied state revision, observation time | Test application |

The gateway should retain the last terminal decision per proposal ID for the lifetime of a retry window. A second delivery can then retrieve the existing outcome. If the connection drops after the application mutates but before the receipt returns, the gateway alone cannot guarantee exactly-once behavior. The destination must support the same idempotency key or expose enough state to reconcile the result.

### Backpressure and reconnect

Visual frames can become obsolete while an action is waiting. Keep the newest unconsumed picture for each display generation in the simplest implementation. A command receipt has different semantics. Discarding it can cause the next decision to repeat an action. Give receipts an ordered path and a bounded retry policy. Track queue depth and the age of the oldest pending receipt separately.

On reconnect, compare task revision and last accepted update before resuming. If the checkpoint is incompatible, request a new snapshot. A snapshot can restore task progress without reviving an outstanding proposal against an old screen.

## What happens when a receipt is lost?

A [task checkpoint](../../evidence/index.md#skydivetransceiver) records a revision and last update ID. In the proposed design, that identifies a point in the task history. The destination application still has to account for the edit.

| Evidence after reconnect | Proposed next step | Reason |
| --- | --- | --- |
| The application confirms the proposal ID | Return the stored receipt | Repeating the edit would duplicate work |
| The application confirms no edit and the proposal is still current | Retry under the same ID | Both sides can correlate the retry |
| The application revision changed without a matching receipt | Read back the affected state and reconcile | Another actor could have changed it |
| The outcome cannot be determined | Leave the proposal unresolved and request review | A missing receipt alone cannot justify another edit |

## Acceptance checks

1. **Capture and dispatch.** Record the frame ID, the proposed target, the application receipt and the first frame showing the change. Keep their clock domains explicit.
2. **Interruption.** Change the instruction during review. Check which revision was current when the application accepted the action.
3. **Display changes.** Move the target window between displays. Require a fresh mapping when the display generation changes.
4. **Recovery.** Disconnect after the application commits an edit but before the acknowledgement returns. Compare the application revision before and after a retry. A second mutation means that deduplication failed.

---

[Streaming context and memory](../04-streaming-memory/01-streaming-context-and-memory.md) · [Research index](../README.md) · [Frame metadata and session recovery](02-frame-metadata-and-session-resume.md)
