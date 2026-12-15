[Inside Skydive](../../README.md) / [Research](../README.md) / 02 · Capture and inference

# The client protocol from session answer to queued action

What arrives together, and what does the Mac add locally? The strongest evidence is a pair of pointers. In each build the element of a command array and the update held by a queued action resolve to **one Swift type descriptor**. The same test connects an attachment event to a different queue.

![Direct and indirect references to the same Update descriptor in build 1002518](../../assets/update-paths.svg)

[Field types for both builds](../../evidence/member-types.md) · [Raw type references](../../evidence/member-types.json) · [Reproduce the decode](../../evidence/README.md#reading-member-types)

## 1. Establishing a session

`SkydiveAppBootstrap.Answer` has two typed members. Follow `session` to a string ID and `transport` to two strings named `type` and `sdp`. The split gives the client a place to hold session identity separately from media negotiation. Neither a reconnect policy nor the transport used for individual updates follows from that split.

| Record | Fields recovered | What a trace would need to distinguish |
| --- | --- | --- |
| Bootstrap | `inspect`, `frameTelemetry`, `previews`, `ink` are Boolean | Requested capabilities, negotiated settings and actual use |
| Bootstrap | Optional `stateCheckpoint`, `stateSnapshot`, `history`, `submissionID` | Which combinations appear on a fresh connection and on resume |
| Session | `stateEpoch: UUID?`, `taskRevision: Int?`, `steeringRevision: UInt64?` | Which revision changes after an instruction edit versus a task write |
| Checkpoint | `revision: Int`, `lastUpdateID: String?` | Whether a revision can be resumed without a last update ID |

A checkpoint can represent a revision with no update ID. A local data model that makes the pair mandatory would exclude a state that the compiled client can represent.

## 2. Reading event payloads

The [event enum and nested key names](../../evidence/index.md#skydivetransceiver) provide vocabulary. The associated values constrain the shape of each decoded event.

| SkydiveAppEvent case | Swift payload, with shorter type names | Interpretation |
| --- | --- | --- |
| `accepted` | `(String, submissionID: String?)` | Only the second string has a label. Attribution of the first remains open. |
| `commands` | `(UInt64, [Update])` | One integer accompanies an array. The type permits an empty array. |
| `inspectStarted` | `Int64` | No label specifies its clock or unit. |
| `frameTelemetry` | `FrameTelemetry` | A separate event can describe a frame independently of any update. |
| `safetyFinished` | `(checkID: String, outcome: SafetyOutcome, explanation: String?)` | Outcome and explanation differ in optionality. |
| `closed` | `(CloseReason, frameTokenTotals: FrameTokenTotals?)` | A close reason can exist without final token totals. |

**Is the integer a batch number?** Three observations support that reading. The event keys include `batch` and `updates`, the tuple pairs one unsigned integer with multiple updates, and the session stores `nextBatch: UInt64`. A stream cursor also fits. Distinguishing them requires following the decoder’s assignment and observing what advances the counter across empty, repeated and multi-update deliveries. Contiguous numbering and duplicate suppression remain unverified.

### Two independent references to Update

| File offset or fixup | 1002518 | 1002552 |
| --- | --- | --- |
| Type slot for `commands` | `0xe7eb58` | `0xe8a884` |
| Direct marker for the array element | `0xe538f9` | `0xe5f375` |
| Type slot for `Action.update` | `0xe6c200` | `0xe77ebc` |
| Indirect pointer slot | `0xf908c8` | `0xf9c8c8` |
| Rebase destination, unslid virtual address | `0x100ddc62c` | `0x100de8040` |
| **Both paths resolve here, file offset** | **`0xddc62c`** | **`0xde8040`** |

Subtract the image base `0x100000000` from the rebase destination. Compare the result with the direct target and the [separate type-list walk](../../evidence/type-crosscheck.json). This establishes the declared element type across the module boundary. A client could still filter, copy or rewrite an update before enqueueing it.

## 3. Why nine members do not give a packet schema

Compare the stored members of `Update` with its nested `Keys` enum. Both builds give the same partition.

| Where a name appears | Names |
| --- | --- |
| Both | `op`, `id`, `inputVideoCaptureNTPMilliseconds`, `command`, `preview`, `append` |
| Storage only | `beginsTyping`, `inkPreview`, `points` |
| Keys only | `field`, `commandType` |

A direct name-for-name projection fails. For example, the stored `points` value is an optional array of strings. Interpreting it as a list of numeric coordinate pairs would require another decoding step. The keys could select a variant or participate in a custom mapping. Only a coding path or captured message can settle that question.

The four operations are `begin`, `delta`, `ready` and `cancelled`. Each update has an operation and string ID. The command, preview, append string and capture timestamp are optional. The type therefore accommodates incremental content without a full command. It cannot tell us which combinations the decoder accepts for a given operation, or whether every command goes through all four states.

## 4. A second route for attachments

`attachmentChunk` and `AppEventQueues.Write.attachment` resolve to the same `HistoryAttachmentChunk` descriptor. The [offline check](../../tools/member_catalog.py) tests this identity independently of the command path.

| Stage | Identity | Progress and content |
| --- | --- | --- |
| Request | Transfer ID, attachment ID, optional update ID | No chunk index on this record |
| Chunk | Transfer ID and attachment ID | Integer index, integer count, binary data |
| Attachment assembler | Transfer ID and an attachment object | Next index, optional count, accumulated bytes |
| Task mutation assembler | Optional update ID | Next index, required count, accumulated bytes |

A request can be related to an update even though the chunk has no update ID of its own. Preserve the transfer and attachment IDs separately when correlating records. The assembler can represent an unknown total while each individual chunk carries a count. That difference makes initialization before the first chunk plausible. Index origin, out-of-order buffering and retry behavior require observations of the assembler in use.

---

[Frame selection](02-frame-selection-and-inference.md) · [Research index](../README.md) · [Command dispatch and recovery](../03-execution-and-review/01-command-dispatch-and-recovery.md)
