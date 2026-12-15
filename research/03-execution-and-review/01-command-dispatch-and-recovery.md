[Inside Skydive](../../README.md) / [Research](../README.md) / 03 · Execution and review

# From command preview to desktop action

The Mac client has to handle three things at once. A person may be typing a correction, the service may still be extending an answer, and the target application may have accepted part of the previous action. The critical decision is **which parts of that work are still valid**.

The Swift metadata splits this problem across three modules. `SkydiveTransceiver` describes events, `Skydive` holds the session and its queues, and `DesktopControl` represents local actions and drawing. Both builds preserve those boundaries. The arrows below are our reconstruction of the handoffs. The named types and members are [directly recoverable](../../evidence/index.md).

![Actions go through an input check. Writes carry task updates and attachments.](../../assets/execution.svg)

[Focus](#1-keyboard-focus) · [Pointer](#2-pointer-motion-and-interruption) · [Commands](#3-command-decoding-and-execution) · [Rendering](#4-drawing-and-ink) · [Storage](#5-persistence-and-reconnect)

### How an update acquires local context

Follow these [declared types](../../evidence/member-types.md#skydiveappeventqueues) from the session down to the input layer. Each solid arrow denotes a field or type argument. Read the arrows as containment, independent of callback order.

```mermaid
flowchart LR
    S[Session] -->|queues| Q[AppEventQueues]
    Q -->|actions stream| A[Action]
    Q -->|writes stream| W[Write]
    A -->|update| U[Update]
    A -->|"observation?"| O[Observation]
    P[Picture] -->|observation| O
    L[LiveTyping] -->|begin| A
    L -->|progress| R[ReplyProgress]
    R -->|inputGuard| G[InputGuard]
```

Both queues pair an `AsyncStream` with its matching continuation. The actions stream carries an `Action`, and the writes stream carries a `Write`. The optional deferred array stores whole actions. By comparison, `queuedCommands` maps strings to update operations. The map alone cannot recover the text or display context of deferred work. Stream types reveal neither the buffering policy nor whether the consumers run concurrently.

The same observation descriptor is required on a picture and optional on an action. It holds a revision, optional media time and an activity-to-time map. This lets an action carry information about the observed screen. Type identity cannot prove that an action retained the observation from the exact picture that prompted it.

## 1. Keyboard focus

A person typing a correction into Skydive expects that text to stay in the composer. A model shortcut should reach the document being edited. Routing both streams to whichever window currently has focus would mix the two.

Can the composer keep keyboard focus while another application receives a shortcut? Three client records help narrow the question.

| Visible in both executables | What it contributes |
| --- | --- |
| `KeyboardFocus` has `native` and `virtual` cases | The client distinguishes two focus modes. The reader cannot resolve this enum's parent. |
| `Skydive.VirtualInputRouter.InputScope` distinguishes desktop, absolute movement, composer, virtual input and native menus | The router has more destinations than the foreground application alone. |
| Focus diagnostics mention transfer failure and a change during model input | Acquiring focus and retaining the intended target are separate failure points. |

The [Mac guide](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) describes how users can redirect a task. The static evidence supports a routing distinction. It leaves the active route for any given app or protected field unresolved.

## 2. Pointer motion and interruption

### Two positions, one display

`PointerState.Snapshot` stores `userPosition`, `modelPosition`, `physicalMove`, `heldButtons`, `ownsCursor` and a display generation. A `CursorSample` can represent move, down, drag or up. This gives the client a way to animate the model pointer while retaining the user's position and whether a drag is already in progress.

The binaries contain labels for pointer lock and two HID paths. The reflected curve cases are table, linear and parametric. A set of labels cannot establish which backend a given application uses or whether the curve is inverted.

The [CursorSpeed enum](../../evidence/index.md#desktopcontrol) at `0xe7af98` and `0xe86c78` lists `deliberate`, `balanced` and `fast`. It gives no velocities. To measure the difference, hold travel distance and display scale fixed and isolate the interval from the first observed movement to arrival. Pointer animation can continue after a command arrives, so measuring visible motion would mix local presentation time with model response time.

### Which parts of a drag survive between events?

`DesktopAction.move` carries a point, independent Boolean flags for relative X and Y, and an optional double for speed. A single relative-mode flag would lose the ability to express mixed axes. The type permits that combination even if a parser never emits it. A scroll uses two signed 32-bit integers labeled **dy then dx**. The type supplies no pixel or line unit.

`DesktopInput.State` keeps arrays of held keys and held buttons. Each held key carries a 16-bit code and a string name. Each held button retains a button identifier, signed click count, optional click location and a Boolean drag flag. A pointer position alone cannot distinguish a hover, a press awaiting release and an ongoing drag. The [held-button record](../../evidence/member-types.md#desktopcontroldesktopinputheldbutton) can represent that history without a complete motion log.

### What happens when the user takes over?

`UserInputInterruption.Activity` has exactly three cases, **pointer, keyboard and click**. Its sibling `Observation` contains a revision, capture time, NACK and advertised NACK times. A separate state descriptor includes pressed buttons, interruption boundaries, acknowledged NACK times and a requirement for a picture after a particular point.

The distinction between **preventing new work** and **cleaning up work already in progress** explains the structure of `DesktopInput.InputGuard`. It names acceptance, beginning and ending an action, uninterrupted status, conflict release and a fresh-picture requirement. Two shipped diagnostics independently describe skipping stale input and releasing held input while waiting for a new display frame.

An interruption during a drag illustrates the difference. Dropping future movement leaves the button-down effect outstanding. Releasing the held input addresses that effect. Requiring a later picture addresses the separate risk of acting on the old scene. The exact ordering, cooldown and timestamp comparison remain unmeasured.

## 3. Command decoding and execution

### 3.1 The 33 command kinds

The 33 cases belong to **`SkydiveTransceiver.SkydiveAppEvent.Command.Kind`**. Its descriptor starts at `0xe7ee64` in 1002518 and `0xe8ab90` in 1002552. The grouping below is editorial. The [field index](../../evidence/index.md#skydivetransceiver) preserves the exact declaration order.

| Family | Count | Cases |
| --- | ---: | --- |
| Pointer | 5 | `move`, `angle`, `click`, `drag`, `scroll` |
| Keys and text | 5 | `press`, `hold`, `hotkey`, `text`, `release` |
| Timing, review and session | 7 | `sleep`, `wait`, `confirm`, `cancelConfirmation`, `stop`, `hangup`, `inspect` |
| Drawing | 9 | `box`, `fill`, `rect`, `line`, `circle`, `arc`, `polyline`, `label`, `platter` |
| Canvas management | 3 | `canvas`, `canvasList`, `clearAnnotations` |
| Ink | 1 | `ink` |
| Tasks | 3 | `activate`, `dismiss`, `finish` |

![The transceiver has 33 commands, the local executor 19 actions and its classifier seven categories.](../../assets/vocabulary.svg)

**Why does the executor have only 19 cases?** The transport vocabulary describes what an update can express. The [local module](../../evidence/index.md#desktopcontrol) defines 19 `DesktopAction` cases, nine separate `DesktopDrawing.Kind` cases and seven `DesktopActionKind` categories. The nine drawing names match the transport drawing family exactly. The three task verbs have no identically named local action cases, while `task` and `legacyTask` exist locally. These are different representations. The metadata does not supply a one-to-one dispatch table.

### 3.2 Four operations on one update

The envelope requires an ID, operation and Boolean typing marker. Capture time, command, preview, append string, ink preview and points are [optional](../02-capture-and-inference/03-session-and-update-protocol.md). Its nested operation enum contains four cases. The following lifecycle is inferred from their names and the client diagnostics.

| Operation | Likely work | Boundary |
| --- | --- | --- |
| `begin` | Establish identity and initial progress | The update can exist before a command is complete. |
| `delta` | Extend text or preview geometry | Some text may already have reached another app. |
| `ready` | Make the completed proposal available for dispatch | Input validity and review can still matter. |
| `cancelled` | Discard remaining work or preview state | An earlier edit may already have taken effect. |

`LiveTyping` keeps a literal, the byte count sent, a first-action marker and an interruption flag. The diagnostics “Overlapping typing command.” and “Command before typing completed.” support serialization at this boundary. They do not prove a particular keystroke interval. Bytes sent also differ from characters accepted by an editor.

### 3.3 Actions, writes and review

The strongest scheduling evidence is the payload of each queue. [AppEventQueues.Action](../../evidence/index.md#skydive) combines an update with receipt time, display, steering, observation, stop gate and timing entry. Its sibling `Write` is an enum with memory, assembly, attachment, acceptance, rejection and submission cases. This division allows the client to retain the context needed to reconsider an action while handling storage work separately. It does not guarantee that writes never block input.

`ClickPacing.Phase` contains **reviewing, elapsed and continued**. The separate `Review` record includes a point, command, deadline, currentness check and a picture request. The literal `review_cancelled` exists elsewhere. Counting that literal as a fourth phase would conflate a reported outcome with the local phase enum. The service's [safety outcome](02-permissions-review-and-evaluation.md) is a third vocabulary.

### Two meanings of input scope

The routing enum includes composer and native menu destinations. Its five cases differ from the five in `DesktopInput.InputScope` — pointer, mouse button, keyboard, drawing and passive. The [guard’s function signatures](../../evidence/member-types.md#desktopcontroldesktopinputinputguard) resolve specifically to the latter enum. That distinction matters when interpreting a keyboard event directed at the composer.

| Member | Shortened signature | What the return value can express |
| --- | --- | --- |
| `accepts`, `beginAction`, `endAction` | `(DesktopInput.InputScope) -> Bool` | Each can report a decision for an input category, including at the end of an action. |
| `releaseForConflict` | `() -> HeldInputRelease?` | The callback can return no release value. |
| `requireFreshPicture` | `() -> Void` | Completion of the call supplies no picture or confirmation. |
| `Action.stopGate` | Optional main-actor function returning Boolean | A queued action may lack this callback entirely. |

These signatures leave the call order and the meaning of each Boolean open. An observation’s `capturedAt` uses optional media time while the guard’s field of the same name uses an optional double. Comparing their raw values would silently assume a time conversion.

### What cancellation can leave behind

The [LiveTyping record](../../evidence/index.md#other) contains `sentBytes`, `firstAction` and `interrupted` at `0xe6c344` and `0xe78000`. A stream can stop after a prefix has been sent. A byte count alone cannot establish how many characters the application accepted, especially for multibyte text.

The type links explain what the byte counter belongs to. `LiveTyping.begin` holds a complete queue action, `progress` holds a `DesktopInput.ReplyProgress`, and `literal` is a string. The separate `isCurrent` and `progress.isCurrentSubmission` callbacks both return Booleans. Neither returns the target document’s contents. Meanwhile the local `text` action carries a Swift substring. A byte count, a substring boundary and a visible insertion are three distinct observations.

To investigate a partial edit, compare the last preview, the reported send progress and the destination’s final text. A stopped stream with a visible prefix and a stopped stream with no visible edit have different recovery requirements. Replaying the full command in the first case risks duplicating the prefix.

### What survives while an action waits

The queued action retains `display`, `steering`, `observation` and `stopGate`. The executor's `ReplyProgress` separately retains `displayGeneration`, `steeringRevision`, `isCurrentSubmission` and `inputGuard`. This overlap supports rechecking the context of pending work. The metadata alone cannot tell us which conditions are evaluated on every dispatch.

### A command that crosses a display change

Follow a single update while the user moves the destination window. The rows below are a reconstruction of the checks the reflected fields could support. The exact call order has not been recovered.

| Moment | State available to the client | Why a decision can change |
| --- | --- | --- |
| The service identifies a point | Update ID and video capture timestamp | A later arrival can still refer to an older picture. |
| The action waits | Display, steering revision, observation and stop gate | The user may redirect the task without changing a pixel. |
| Review remains open | Deadline, currentness and a picture request | A valid target can disappear during the pause. |
| The command begins | Held input, input scope and uninterrupted state | A partial gesture may need cleanup even when later work is dropped. |
| Work finishes | Command ID, result and execution duration | The target may repaint after the command completes. |

A stale display and a changed instruction can look identical in a screen recording. To distinguish them, hold the screen fixed while changing only the instruction, then hold the instruction fixed while changing only the display. A trace that reports just the final pointer location cannot determine which condition invalidated the command.

## 4. Drawing and ink

Vector marks carry geometry and style. Ink has a time dimension. A stroke can still be playing when the next update arrives.

| Component | Recovered members | Engineering implication |
| --- | --- | --- |
| `DesktopDrawing` | points, fill and stroke colors, angles, font, picture size | Geometry has a source coordinate space. |
| `DesktopCanvasWindows.Canvas` | ID, window, open state, owner, drawing | A canvas can outlive one drawing operation. |
| `InkMotion` | sample index, queued distance and duration, segment speed, smoothing | Rendering can consume path samples at a local pace. |
| `InkPacing` | last frame, deadline, budget, recovery frames | The renderer represents both timing and recovery. |
| `InkTracking` | display, windows, close region, passthrough | Drawing placement and interaction with the close control are separate concerns. |

The two selected ink enums contain 11 tools and 10 gestures. They include seven pens, a background tool, eraser, selection and text, plus stroke, hold, lift, move, down, on, off, copy, cut and paste. The [rendering records](../../evidence/index.md#desktopcontrol) expose `InkPlayback.speedMultiplier` and `InkPacing.frameSpeed`. The declarations give neither a multiplier value nor a canvas limit. Metal linkage and the bundled `SubmittedInk.metallib` support a rendering path but give no frame-rate measurement.

## 5. Persistence and reconnect

### What the executable actually declares

Both clients embed the same nine-table task-store schema. The [column inventory](../../evidence/index.md#sqlite-declarations) comes from SQL literals in the application binary. We did not inspect a user's database.

| Responsibility | Tables | What the columns establish |
| --- | --- | --- |
| Progress and pending work | `state`, `pending` | Revision, last update, writer epoch, pending sequence and acceptance flag |
| Task ownership | `tasks`, `files`, `file_task_refs` | File owner, references to other tasks, file revision, ciphertext and encoded size |
| History | `history_items`, `history_blobs`, `file_item_refs`, `history_session` | Expiry, attachment size, sealed content, references and session identity |

The file column named `ciphertext`, the blob column named `sealed` and a separate reservation table are consistent with different storage responsibilities. They do not identify key holders. The history type also exposes both text and ciphertext fields. An opaque record column alone cannot establish that every stored representation is encrypted.

### How much state must move on reconnect?

The bootstrap record includes both a checkpoint and a snapshot. The checkpoint carries revision and last update ID. The snapshot adds tasks, files and deferred entries. The local schema keeps wire sizes, and `HistoryDeferredTasks` and `HistoryDeferredFiles` also record wire bytes. These independent clues support budgeting the initial transfer.

A history page request names an origin revision, page index and stream. An attachment chunk names a transfer ID, attachment ID, index, count and data. Its assembler tracks the next index. Pagination and chunking therefore address different units of work. The [proposed size limits](../05-reference-design/02-frame-metadata-and-session-resume.md#budgets-and-ownership) cannot be recovered from the field names. Neither mechanism proves the service is stateless.

---

[Session and update protocol](../02-capture-and-inference/03-session-and-update-protocol.md) · [Research index](../README.md) · [Permissions, review and evaluation](02-permissions-review-and-evaluation.md)
