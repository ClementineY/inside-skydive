[Inside Skydive](../README.md) / [Evidence](README.md) / Member types

# Swift field types and enum payloads

![Two paths to the Update descriptor](../assets/update-paths.svg)

[Read the reconstruction](../research/02-capture-and-inference/03-session-and-update-protocol.md) · [Method](README.md#reading-member-types) · [Raw bytes and fixups](member-types.json)

Each build has 279 non-null type references in 41 selected contexts. We decoded 266. A dash marks an unresolved shape. Cases without a payload reference are omitted. The offsets point to the four-byte type slots in field records. They are file offsets, independent of the memory layout of a live instance.

Types apply to both builds except where an arrow separates earlier and later spellings. The three differences concern the qualification of CGPoint. A short name alone cannot establish module identity. The raw report flags fallback names with `short_only`.

## SkydiveTransceiver.SkydiveAppBootstrap

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `model` | `Swift.String?` | 0xe7e880 | 0xe8a5ac |
| `messages` | `[Swift.String]` | 0xe7e88c | 0xe8a5b8 |
| `context` | `Swift.String` | 0xe7e898 | 0xe8a5c4 |
| `reasoningEffort` | `Swift.String` | 0xe7e8a4 | 0xe8a5d0 |
| `elapsedCredit` | `Swift.Bool` | 0xe7e8b0 | 0xe8a5dc |
| `symbolicHotKeys` | `Swift.Bool` | 0xe7e8bc | 0xe8a5e8 |
| `previews` | `Swift.Bool` | 0xe7e8c8 | 0xe8a5f4 |
| `canvases` | `Swift.Bool` | 0xe7e8d4 | 0xe8a600 |
| `ink` | `Swift.Bool` | 0xe7e8e0 | 0xe8a60c |
| `stateSnapshot` | `SkydiveTransceiver.TaskStateSnapshot?` | 0xe7e8ec | 0xe8a618 |
| `submissionID` | `Swift.String?` | 0xe7e8f8 | 0xe8a624 |
| `history` | `SkydiveTransceiver.HistorySession?` | 0xe7e904 | 0xe8a630 |
| `stateCheckpoint` | `SkydiveTransceiver.TaskStateCheckpoint?` | 0xe7e910 | 0xe8a63c |
| `frameTelemetry` | `Swift.Bool` | 0xe7e91c | 0xe8a648 |
| `inspect` | `Swift.Bool` | 0xe7e928 | 0xe8a654 |
| `reserving` | `Swift.Bool` | 0xe7e934 | 0xe8a660 |

## SkydiveTransceiver.SkydiveAppBootstrap.Answer

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `session` | `SkydiveTransceiver.SkydiveAppBootstrap.Answer.Session` | 0xe7ea20 | 0xe8a74c |
| `transport` | `SkydiveTransceiver.SkydiveAppBootstrap.Answer.Transport` | 0xe7ea2c | 0xe8a758 |

## SkydiveTransceiver.SkydiveAppBootstrap.Answer.Session

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `id` | `Swift.String` | 0xe7ea48 | 0xe8a774 |

## SkydiveTransceiver.SkydiveAppBootstrap.Answer.Transport

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `type` | `Swift.String` | 0xe7ea64 | 0xe8a790 |
| `sdp` | `Swift.String` | 0xe7ea70 | 0xe8a79c |

## SkydiveTransceiver.SkydiveAppEvent

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `created` | — | 0xe7eaf8 | 0xe8a824 |
| `attachmentRequest` | `SkydiveTransceiver.HistoryAttachmentRequest` | 0xe7eb04 | 0xe8a830 |
| `attachmentChunk` | `SkydiveTransceiver.HistoryAttachmentChunk` | 0xe7eb10 | 0xe8a83c |
| `attachmentUnavailable` | `SkydiveTransceiver.HistoryAttachmentUnavailable` | 0xe7eb1c | 0xe8a848 |
| `historyRequest` | `SkydiveTransceiver.HistoryPageRequest` | 0xe7eb28 | 0xe8a854 |
| `memoryUpdate` | `TaskStateMutation` | 0xe7eb34 | 0xe8a860 |
| `memoryUpdateChunk` | `TaskStateMutationChunk` | 0xe7eb40 | 0xe8a86c |
| `accepted` | `(Swift.String, submissionID: Swift.String?)` | 0xe7eb4c | 0xe8a878 |
| `commands` | `(Swift.UInt64, [SkydiveTransceiver.SkydiveAppEvent.Update])` | 0xe7eb58 | 0xe8a884 |
| `label` | `(Swift.String, Swift.String?)` | 0xe7eb64 | 0xe8a890 |
| `safetyStarted` | `Swift.String` | 0xe7eb70 | 0xe8a89c |
| `safetyFinished` | `(checkID: Swift.String, outcome: SkydiveTransceiver.SkydiveAppEvent.SafetyOutcome, explanation: Swift.String?)` | 0xe7eb7c | 0xe8a8a8 |
| `tool` | `Swift.String` | 0xe7eb88 | 0xe8a8b4 |
| `inspectStarted` | `Swift.Int64` | 0xe7eb94 | 0xe8a8c0 |
| `frameTelemetry` | `SkydiveTransceiver.SkydiveAppEvent.FrameTelemetry` | 0xe7eba0 | 0xe8a8cc |
| `error` | `(Swift.String?, Swift.String, Swift.String, type: Swift.String?)` | 0xe7ebac | 0xe8a8d8 |
| `closed` | `(SkydiveTransceiver.SkydiveAppEvent.CloseReason, frameTokenTotals: SkydiveTransceiver.SkydiveAppEvent.FrameTokenTotals?)` | 0xe7ebb8 | 0xe8a8e4 |

## SkydiveTransceiver.SkydiveAppEvent.Update

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `op` | `SkydiveTransceiver.SkydiveAppEvent.Update.Operation` | 0xe7ecf0 | 0xe8aa1c |
| `id` | `Swift.String` | 0xe7ecfc | 0xe8aa28 |
| `inputVideoCaptureNTPMilliseconds` | `Swift.Int64?` | 0xe7ed08 | 0xe8aa34 |
| `command` | `SkydiveTransceiver.SkydiveAppEvent.Command?` | 0xe7ed14 | 0xe8aa40 |
| `preview` | `SkydiveTransceiver.SkydiveAppEvent.Placement?` | 0xe7ed20 | 0xe8aa4c |
| `beginsTyping` | `Swift.Bool` | 0xe7ed2c | 0xe8aa58 |
| `append` | `Swift.String?` | 0xe7ed38 | 0xe8aa64 |
| `inkPreview` | `SkydiveTransceiver.SkydiveAppEvent.Ink?` | 0xe7ed44 | 0xe8aa70 |
| `points` | `[Swift.String]?` | 0xe7ed50 | 0xe8aa7c |

## SkydiveTransceiver.SkydiveAppEvent.Command

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `body` | `Swift.String` | 0xe7ee38 | 0xe8ab64 |
| `kind` | `SkydiveTransceiver.SkydiveAppEvent.Command.Kind` | 0xe7ee44 | 0xe8ab70 |
| `ink` | `SkydiveTransceiver.SkydiveAppEvent.Ink?` | 0xe7ee50 | 0xe8ab7c |
| `waitTimestamp` | `Swift.Double?` | 0xe7ee5c | 0xe8ab88 |

## SkydiveTransceiver.SkydiveAppEvent.FrameTelemetry

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `eventID` | `Swift.String?` | 0xe7ec7c | 0xe8a9a8 |
| `frameID` | `Swift.UInt64` | 0xe7ec88 | 0xe8a9b4 |
| `inputVideoCaptureNTPMilliseconds` | `Swift.Int64` | 0xe7ec94 | 0xe8a9c0 |
| `metrics` | `SkydiveTransceiver.SkydiveAppEvent.FrameTelemetry.Metrics` | 0xe7eca0 | 0xe8a9cc |
| `frameTokenTotals` | `SkydiveTransceiver.SkydiveAppEvent.FrameTokenTotals?` | 0xe7ecac | 0xe8a9d8 |

## SkydiveTransceiver.SkydiveAppEvent.FrameTelemetry.Metrics

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `service` | `[Swift.String : Swift.Double]?` | 0xe7ecc8 | 0xe8a9f4 |
| `engine` | `[Swift.String : Swift.Double]?` | 0xe7ecd4 | 0xe8aa00 |

## SkydiveTransceiver.SkydiveAppEvent.FrameTokenTotals

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `inputTokens` | `Swift.UInt64?` | 0xe7ec54 | 0xe8a980 |
| `outputTokens` | `Swift.UInt64?` | 0xe7ec60 | 0xe8a98c |

## SkydiveTransceiver.CommandCompletionTiming

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `readyToStartMilliseconds` | `Swift.Double` | 0xe7fd5c | 0xe8ba88 |
| `executionMilliseconds` | `Swift.Double` | 0xe7fd68 | 0xe8ba94 |
| `readyAt` | `TransceiverMoment` | 0xe7fd74 | 0xe8baa0 |
| `observedAt` | `Foundation.Date` | 0xe7fd80 | 0xe8baac |

## SkydiveTransceiver.ExternalScreenFrame

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `pixels` | — | 0xe80350 | 0xe8c07c |
| `sei` | `Foundation.Data` | 0xe8035c | 0xe8c088 |
| `forceKeyFrame` | `Swift.Bool` | 0xe80368 | 0xe8c094 |
| `displayGeneration` | `Swift.UInt64` | 0xe80374 | 0xe8c0a0 |
| `onEncoded` | `(@Sendable (SkydiveTransceiver.ExternalScreenFrame.Output) -> ())?` | 0xe80380 | 0xe8c0ac |

## SkydiveTransceiver.ExternalScreenFrame.Output

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `data` | `Foundation.Data` | 0xe80464 | 0xe8c190 |
| `width` | `Swift.Int` | 0xe80470 | 0xe8c19c |
| `height` | `Swift.Int` | 0xe8047c | 0xe8c1a8 |
| `keyFrame` | `Swift.Bool` | 0xe80488 | 0xe8c1b4 |

## SkydiveTransceiver.TransceiverPeer.EncodedFrame

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `data` | `Foundation.Data` | 0xe80a80 | 0xe8c7ac |
| `width` | `Swift.Int` | 0xe80a8c | 0xe8c7b8 |
| `height` | `Swift.Int` | 0xe80a98 | 0xe8c7c4 |
| `keyFrame` | `Swift.Bool` | 0xe80aa4 | 0xe8c7d0 |
| `acceptedAt` | `TransceiverMoment` | 0xe80ab0 | 0xe8c7dc |

## SkydiveTransceiver.TaskStateCheckpoint

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `revision` | `Swift.Int` | 0xe7e250 | 0xe89f7c |
| `lastUpdateID` | `Swift.String?` | 0xe7e25c | 0xe89f88 |

## SkydiveTransceiver.HistoryAttachmentRequest

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `transferID` | `Swift.String` | 0xe7e548 | 0xe8a274 |
| `attachmentID` | `Swift.String` | 0xe7e554 | 0xe8a280 |
| `updateID` | `Swift.String?` | 0xe7e560 | 0xe8a28c |

## SkydiveTransceiver.HistoryAttachmentChunk

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `transferID` | `Swift.String` | 0xe7e5a4 | 0xe8a2d0 |
| `attachmentID` | `Swift.String` | 0xe7e5b0 | 0xe8a2dc |
| `index` | `Swift.Int` | 0xe7e5bc | 0xe8a2e8 |
| `count` | `Swift.Int` | 0xe7e5c8 | 0xe8a2f4 |
| `data` | `Foundation.Data` | 0xe7e5d4 | 0xe8a300 |

## SkydiveTransceiver.HistoryAttachmentAssembler

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `transferID` | `Swift.String` | 0xe7e630 | 0xe8a35c |
| `attachment` | `SkydiveTransceiver.HistoryAttachment` | 0xe7e63c | 0xe8a368 |
| `bytes` | `Foundation.Data` | 0xe7e648 | 0xe8a374 |
| `nextIndex` | `Swift.Int` | 0xe7e654 | 0xe8a380 |
| `count` | `Swift.Int?` | 0xe7e660 | 0xe8a38c |

## SkydiveTransceiver.TaskStateMutationAssembler

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `updateID` | `Swift.String?` | 0xe7f994 | 0xe8b6c0 |
| `count` | `Swift.Int` | 0xe7f9a0 | 0xe8b6cc |
| `nextIndex` | `Swift.Int` | 0xe7f9ac | 0xe8b6d8 |
| `bytes` | `Foundation.Data` | 0xe7f9b8 | 0xe8b6e4 |

## Skydive.SkydiveAppSession

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `inspection` | `Skydive.SkydiveAppSession.Inspection?` | 0xe69fbc | 0xe75a88 |
| `inspectionDeadlines` | `(stream: Swift.AsyncStream<Swift.ContinuousClock.Instant>, continuation: Swift.AsyncStream<Swift.ContinuousClock.Instant>.Continuation)` | 0xe69fc8 | 0xe75a94 |
| `latestCapture` | `Swift.Int64` | 0xe69fd4 | 0xe75aa0 |
| `lastInspectionCapture` | `Swift.Int64` | 0xe69fe0 | 0xe75aac |
| `queues` | `Skydive.AppEventQueues` | 0xe69fec | 0xe75ab8 |
| `submissionLookups` | `Swift.Int` | 0xe69ff8 | 0xe75ac4 |
| `nextBatch` | `Swift.UInt64` | 0xe6a004 | 0xe75ad0 |
| `terminalCommands` | `Swift.Set<Swift.String>` | 0xe6a010 | 0xe75adc |
| `pendingInput` | `[Swift.String : Skydive.SkydiveAppSession.InputKind]` | 0xe6a01c | 0xe75ae8 |
| `pendingReview` | `(id: Swift.String, startedAt: Swift.UInt64?)?` | 0xe6a028 | 0xe75af4 |
| `needsUserPicture` | `Swift.Bool` | 0xe6a034 | 0xe75b00 |
| `steeringRevision` | `Swift.UInt64?` | 0xe6a040 | 0xe75b0c |
| `taskRevision` | `Swift.Int?` | 0xe6a04c | 0xe75b18 |
| `stateEpoch` | `Foundation.UUID?` | 0xe6a058 | 0xe75b24 |
| `memoryUpdates` | `SkydiveTransceiver.TaskStateMutationAssembler` | 0xe6a064 | 0xe75b30 |
| `pendingAttachments` | `Skydive.PendingAppAttachments?` | 0xe6a070 | 0xe75b3c |
| `historyArchive` | `Skydive.PrimaryTaskArchive?` | 0xe6a07c | 0xe75b48 |
| `historyID` | `Swift.String?` | 0xe6a088 | 0xe75b54 |
| `inFlightSubmission` | `(id: Swift.String, submittedAt: Swift.ContinuousClock.Instant?)?` | 0xe6a094 | 0xe75b60 |
| `submissions` | `[Swift.String : SubmissionDelivery]` | 0xe6a0a0 | 0xe75b6c |
| `timingSessionID` | `Foundation.UUID` | 0xe6a0ac | 0xe75b78 |
| `submissionTiming` | `Skydive.AVASTiming.Submissions` | 0xe6a0b8 | 0xe75b84 |
| `stopped` | `Swift.Bool` | 0xe6a0c4 | 0xe75b90 |
| `frameSubmissionFence` | `SkydiveFrameSubmissionFence` | 0xe6a0d0 | 0xe75b9c |
| `recentPictures` | `[Skydive.SkydiveAppSession.Picture]` | 0xe6a0dc | 0xe75ba8 |
| `retiredPictureNTP` | `Swift.Int64?` | 0xe6a0e8 | 0xe75bb4 |
| `captureAfter` | `CMTime?` | 0xe6a0f4 | 0xe75bc0 |
| `annotationDismissal` | `CMTime?` | 0xe6a100 | 0xe75bcc |
| `userInput` | `Skydive.UserInputInterruption` | 0xe6a10c | 0xe75bd8 |
| `input` | `DesktopControl.DesktopInput?` | 0xe6a118 | 0xe75be4 |
| `write` | `(Foundation.Data) throws -> ()` | 0xe6a124 | 0xe75bf0 |
| `sendHistoryChunk` | `((Foundation.Data) throws -> ())?` | 0xe6a130 | 0xe75bfc |
| `bufferedBytes` | `() -> Swift.UInt64` | 0xe6a13c | 0xe75c08 |
| `bufferChanges` | `Swift.AsyncStream<()>?` | 0xe6a148 | 0xe75c14 |

## Skydive.SkydiveAppSession.Picture

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `ntp` | `Swift.Int64` | 0xe6a20c | 0xe75cd8 |
| `observation` | `Skydive.UserInputInterruption.Observation` | 0xe6a218 | 0xe75ce4 |
| `inspection` | `Skydive.InspectionLayout?` | 0xe6a224 | 0xe75cf0 |

## Skydive.SkydiveAppSession.Inspection

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `id` | `Swift.String` | 0xe6a164 | 0xe75c30 |
| `display` | `Swift.UInt64` | 0xe6a170 | 0xe75c3c |
| `source` | `Swift.Int64` | 0xe6a17c | 0xe75c48 |
| `started` | `DesktopControl.SessionTimestamp` | 0xe6a188 | 0xe75c54 |
| `submitted` | `(capture: Swift.Int64, deadline: Swift.ContinuousClock.Instant)?` | 0xe6a194 | 0xe75c60 |

## Skydive.AppEventQueues

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `actions` | `(stream: Swift.AsyncStream<Skydive.AppEventQueues.Action>, continuation: Swift.AsyncStream<Skydive.AppEventQueues.Action>.Continuation)` | 0xe6c1a8 | 0xe77e64 |
| `writes` | `(stream: Swift.AsyncStream<Skydive.AppEventQueues.Write>, continuation: Swift.AsyncStream<Skydive.AppEventQueues.Write>.Continuation)` | 0xe6c1b4 | 0xe77e70 |
| `queuedCommands` | `[Swift.String : SkydiveTransceiver.SkydiveAppEvent.Update.Operation]` | 0xe6c1c0 | 0xe77e7c |
| `typing` | — | 0xe6c1cc | 0xe77e88 |
| `deferred` | `[Skydive.AppEventQueues.Action]?` | 0xe6c1d8 | 0xe77e94 |
| `saving` | `Swift.Bool` | 0xe6c1e4 | 0xe77ea0 |

## Skydive.AppEventQueues.Action

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `update` | `SkydiveTransceiver.SkydiveAppEvent.Update` | 0xe6c200 | 0xe77ebc |
| `receivedAt` | `TransceiverMoment` | 0xe6c20c | 0xe77ec8 |
| `display` | `Swift.UInt64` | 0xe6c218 | 0xe77ed4 |
| `steering` | `Swift.UInt64?` | 0xe6c224 | 0xe77ee0 |
| `observation` | `Skydive.UserInputInterruption.Observation?` | 0xe6c230 | 0xe77eec |
| `stopGate` | `(@Swift.MainActor () -> Swift.Bool)?` | 0xe6c23c | 0xe77ef8 |
| `timingEntry` | `Swift.Int?` | 0xe6c248 | 0xe77f04 |

## Skydive.AppEventQueues.Write

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `memory` | `TaskStateMutation` | 0xe6c264 | 0xe77f20 |
| `assemble` | `(SkydiveTransceiver.TaskStateMutationAssembler, TaskStateMutationChunk)` | 0xe6c270 | 0xe77f2c |
| `attachment` | `SkydiveTransceiver.HistoryAttachmentChunk` | 0xe6c27c | 0xe77f38 |
| `accepted` | `Swift.String` | 0xe6c288 | 0xe77f44 |
| `rejected` | `Swift.String` | 0xe6c294 | 0xe77f50 |

## Skydive.UserInputInterruption.Observation

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `revision` | `Swift.UInt64` | 0xe68e08 | 0xe748d4 |
| `capturedAt` | `CMTime?` | 0xe68e14 | 0xe748e0 |
| `nack` | `Swift.String?` | 0xe68e20 | 0xe748ec |
| `advertisedNackTimes` | `[Skydive.UserInputInterruption.Activity : CMTime]` | 0xe68e2c | 0xe748f8 |

## Skydive.AVASTiming.FrameKey

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `session` | `Foundation.UUID` | 0xe68ed8 | 0xe749a4 |
| `capture` | `Swift.Int64` | 0xe68ee4 | 0xe749b0 |

## Skydive.AVASTiming.Command

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `frame` | `Skydive.AVASTiming.FrameKey?` | 0xe68ea4 | 0xe74970 |
| `values` | `[Skydive.AVASTiming.Stage : Swift.Double]` | 0xe68eb0 | 0xe7497c |
| `frameValues` | `[Skydive.AVASTiming.Stage : Swift.Double]` | 0xe68ebc | 0xe74988 |

## Skydive.AVASTiming.Frames

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `matches` | — | 0xe68f00 | 0xe749cc |
| `order` | `[Skydive.AVASTiming.FrameKey]` | 0xe68f0c | 0xe749d8 |

## Skydive.PointerState.Snapshot

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `generation` | `Swift.Int` | 0xe6dfd4 | 0xe79c90 |
| `display` | `Swift.UInt32?` | 0xe6dfe0 | 0xe79c9c |
| `treatment` | `CursorTreatment` | 0xe6dfec | 0xe79ca8 |
| `modelAngle` | `Swift.Double` | 0xe6dff8 | 0xe79cb4 |
| `userPosition` | `CGPoint?` → `__C.CGPoint?` | 0xe6e004 | 0xe79cc0 |
| `physicalMove` | `CGPoint?` → `__C.CGPoint?` | 0xe6e010 | 0xe79ccc |
| `modelPosition` | `CGPoint?` → `__C.CGPoint?` | 0xe6e01c | 0xe79cd8 |
| `modelMouseAction` | `Swift.ContinuousClock.Instant?` | 0xe6e028 | 0xe79ce4 |
| `ownsCursor` | `Swift.Bool` | 0xe6e034 | 0xe79cf0 |
| `awaitingFirstEvent` | `Swift.Bool` | 0xe6e040 | 0xe79cfc |
| `heldButtons` | `Swift.Set<Swift.Int64>` | 0xe6e04c | 0xe79d08 |
| `modelHidden` | `Swift.Bool` | 0xe6e058 | 0xe79d14 |
| `virtualInput` | `Swift.Bool` | 0xe6e064 | 0xe79d20 |
| `followsDisplays` | `Swift.Bool` | 0xe6e070 | 0xe79d2c |

## DesktopControl.DesktopInput

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `settings` | `DesktopControl.DesktopInput.Settings` | 0xe7b63c | 0xe8731c |
| `displayBounds` | `[__C.CGRect]` | 0xe7b648 | 0xe87328 |
| `didLeaveDisplay` | `Swift.Bool` | 0xe7b654 | 0xe87334 |
| `heldDisplayCrossing` | `HeldDisplayCrossing?` | 0xe7b660 | 0xe87340 |
| `dragPeekSource` | `__C.CGRect?` | 0xe7b66c | 0xe8734c |
| `targetScreen` | `__C.CGRect?` | 0xe7b678 | 0xe87358 |
| `target` | `DesktopControl.DesktopInput.Target` | 0xe7b684 | 0xe87364 |
| `state` | `DesktopControl.DesktopInput.State` | 0xe7b690 | 0xe87370 |
| `location` | `__C.CGPoint` | 0xe7b69c | 0xe8737c |
| `lastClick` | `DesktopControl.DesktopInput.Click?` | 0xe7b6a8 | 0xe87388 |
| `executor` | — | 0xe7b6b4 | 0xe87394 |
| `textInput` | `DesktopText` | 0xe7b6c0 | 0xe873a0 |
| `relativeMouseMethod` | `RelativeMouseMethod` | 0xe7b6cc | 0xe873ac |
| `ioHIDMouse` | `DesktopControl.IOHIDMouse?` | 0xe7b6d8 | 0xe873b8 |
| `postedEvents` | `Swift.Int` | 0xe7b6e4 | 0xe873c4 |
| `symbolicHotKeysEnabled` | `Swift.Bool` | 0xe7b6f0 | 0xe873d0 |
| `performTask` | `DesktopControl.DesktopInput.TaskHandler?` | 0xe7b6fc | 0xe873dc |
| `drawingOverlay` | `DesktopControl.DesktopDrawingOverlay?` | 0xe7b708 | 0xe873e8 |
| `inkOverlay` | `DesktopControl.DesktopDrawingOverlay?` | 0xe7b714 | 0xe873f4 |
| `pointerPassthrough` | — | 0xe7b720 | 0xe87400 |
| `pointerPresentation` | — | 0xe7b72c | 0xe8740c |
| `pacing` | — | 0xe7b738 | 0xe87418 |
| `recentCommands` | `RecentCommands` | 0xe7b744 | 0xe87424 |
| `issuedCommands` | — | 0xe7b750 | 0xe87430 |
| `isCancelled` | `Swift.Bool` | 0xe7b75c | 0xe8743c |
| `releasing` | — | 0xe7b768 | 0xe87448 |
| `didStop` | `Swift.Bool` | 0xe7b774 | 0xe87454 |

## DesktopControl.DesktopInput.State

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `held` | — | 0xe7b7ec | 0xe874cc |
| `keys` | `[DesktopControl.DesktopInput.HeldKey]` | 0xe7b7f8 | 0xe874d8 |
| `buttons` | `[DesktopControl.DesktopInput.HeldButton]` | 0xe7b804 | 0xe874e4 |
| `source` | `CGEventSource?` | 0xe7b810 | 0xe874f0 |
| `deliveringEvent` | `Swift.Bool` | 0xe7b81c | 0xe874fc |
| `deliveryWaiters` | — | 0xe7b828 | 0xe87508 |

## DesktopControl.DesktopInput.InputGuard

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `capturedAt` | `Swift.Double?` | 0xe7b964 | 0xe87644 |
| `accepts` | `@Sendable (DesktopControl.DesktopInput.InputScope) -> Swift.Bool` | 0xe7b970 | 0xe87650 |
| `allowsModifierReset` | `@Sendable () -> Swift.Bool` | 0xe7b97c | 0xe8765c |
| `releaseForConflict` | `@Sendable () -> DesktopControl.DesktopInput.HeldInputRelease?` | 0xe7b988 | 0xe87668 |
| `beginAction` | `@Sendable (DesktopControl.DesktopInput.InputScope) -> Swift.Bool` | 0xe7b994 | 0xe87674 |
| `endAction` | `@Sendable (DesktopControl.DesktopInput.InputScope) -> Swift.Bool` | 0xe7b9a0 | 0xe87680 |
| `requireFreshPicture` | `@Sendable () -> ()` | 0xe7b9ac | 0xe8768c |
| `isUninterrupted` | `@Sendable () -> Swift.Bool` | 0xe7b9b8 | 0xe87698 |

## DesktopControl.DesktopInput.ReplyProgress

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `normalInkWidth` | `CoreGraphics.CGFloat?` | 0xe7b844 | 0xe87524 |
| `previewedInkPoints` | `Swift.Int?` | 0xe7b850 | 0xe87530 |
| `sleepCredit` | `Swift.Duration` | 0xe7b85c | 0xe8753c |
| `typingStarted` | `DesktopControl.SessionTimestamp?` | 0xe7b868 | 0xe87548 |
| `typingInWord` | `Swift.Bool` | 0xe7b874 | 0xe87554 |
| `locatedPointer` | `Swift.Bool` | 0xe7b880 | 0xe87560 |
| `refused` | `Swift.Bool` | 0xe7b88c | 0xe8756c |
| `committedDisplaySwitch` | `Swift.Bool` | 0xe7b898 | 0xe87578 |
| `dismissedAnnotation` | `Swift.Bool` | 0xe7b8a4 | 0xe87584 |
| `steeringRevision` | `Swift.UInt64?` | 0xe7b8b0 | 0xe87590 |
| `isCurrentSubmission` | `@Sendable () -> Swift.Bool` | 0xe7b8bc | 0xe8759c |
| `inputGuard` | `DesktopControl.DesktopInput.InputGuard` | 0xe7b8c8 | 0xe875a8 |
| `displayGeneration` | `Swift.UInt64?` | 0xe7b8d4 | 0xe875b4 |

## DesktopControl.DesktopInput.HeldKey

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `code` | `Swift.UInt16` | 0xe7bbb0 | 0xe87890 |
| `name` | `Swift.String` | 0xe7bbbc | 0xe8789c |

## DesktopControl.DesktopInput.HeldButton

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `button` | `CGMouseButton` | 0xe7bbd8 | 0xe878b8 |
| `clickCount` | `Swift.Int32` | 0xe7bbe4 | 0xe878c4 |
| `clickLocation` | `__C.CGPoint?` | 0xe7bbf0 | 0xe878d0 |
| `hasDragged` | `Swift.Bool` | 0xe7bbfc | 0xe878dc |

## DesktopControl.DesktopAction

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `move` | `(value: __C.CGPoint, relativeX: Swift.Bool, relativeY: Swift.Bool, speed: Swift.Double?)` | 0xe7b044 | 0xe86d24 |
| `pointerAngle` | `Swift.Double` | 0xe7b050 | 0xe86d30 |
| `scroll` | `(dy: Swift.Int32, dx: Swift.Int32)` | 0xe7b05c | 0xe86d3c |
| `click` | `CGMouseButton` | 0xe7b068 | 0xe86d48 |
| `confirm` | `(__C.CGPoint, duration: Swift.Double, action: Swift.String)` | 0xe7b074 | 0xe86d54 |
| `drag` | `CGMouseButton` | 0xe7b080 | 0xe86d60 |
| `press` | `(DesktopControl.DesktopText.Key, name: Swift.String)` | 0xe7b08c | 0xe86d6c |
| `hold` | `(DesktopControl.DesktopText.Key, name: Swift.String)` | 0xe7b098 | 0xe86d78 |
| `symbolicHotKey` | `SymbolicHotKey` | 0xe7b0a4 | 0xe86d84 |
| `text` | `Swift.Substring` | 0xe7b0b0 | 0xe86d90 |
| `ink` | `InkCommand` | 0xe7b0bc | 0xe86d9c |
| `task` | `TaskCommand` | 0xe7b0c8 | 0xe86da8 |
| `legacyTask` | `LegacyTaskCommand` | 0xe7b0d4 | 0xe86db4 |
| `sleep` | `Swift.Duration` | 0xe7b0e0 | 0xe86dc0 |
| `wait` | `(until: Swift.UInt64)` | 0xe7b0ec | 0xe86dcc |

## Review

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `point` | `__C.CGPoint` | 0xe7aeb8 | 0xe86b98 |
| `command` | `Swift.String` | 0xe7aec4 | 0xe86ba4 |
| `deadline` | `Swift.ContinuousClock.Instant` | 0xe7aed0 | 0xe86bb0 |
| `isCurrent` | `@Sendable () -> Swift.Bool` | 0xe7aedc | 0xe86bbc |
| `requestPicture` | `@Sendable () -> ()` | 0xe7aee8 | 0xe86bc8 |
| `dismiss` | `(@Swift.MainActor @Sendable () -> ())?` | 0xe7aef4 | 0xe86bd4 |
| `phase` | `DesktopControl.ClickPacing.Phase` | 0xe7af00 | 0xe86be0 |

## LiveTyping

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `begin` | `Skydive.AppEventQueues.Action` | 0xe6c358 | 0xe78014 |
| `isCurrent` | `@Sendable () -> Swift.Bool` | 0xe6c364 | 0xe78020 |
| `progress` | `DesktopControl.DesktopInput.ReplyProgress` | 0xe6c370 | 0xe7802c |
| `literal` | `Swift.String` | 0xe6c37c | 0xe78038 |
| `sentBytes` | `Swift.Int` | 0xe6c388 | 0xe78044 |
| `firstAction` | — | 0xe6c394 | 0xe78050 |
| `interrupted` | `Swift.Bool` | 0xe6c3a0 | 0xe7805c |

## CommandTiming

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `command_id` | `Swift.String` | 0xe7fd9c | 0xe8bac8 |
| `input_video_capture_ntp_ms` | `Swift.Int64?` | 0xe7fda8 | 0xe8bad4 |
| `capture_to_ready_ms` | `Swift.Int64?` | 0xe7fdb4 | 0xe8bae0 |
| `ready_to_start_ms` | `Swift.Int64?` | 0xe7fdc0 | 0xe8baec |
| `execution_ms` | `Swift.Int64?` | 0xe7fdcc | 0xe8baf8 |

## FrameMetadata

| Member | Type | 1002518 | 1002552 |
| --- | --- | --- | --- |
| `sei` | `Foundation.Data` | 0xe80430 | 0xe8c15c |
| `keyframeRequest` | `Swift.Int?` | 0xe8043c | 0xe8c168 |
| `onEncoded` | `(@Sendable (SkydiveTransceiver.ExternalScreenFrame.Output) -> ())?` | 0xe80448 | 0xe8c174 |
