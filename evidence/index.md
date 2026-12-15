# Mac client field index

[Architecture](../research/03-execution-and-review/01-command-dispatch-and-recovery.md) · [Method](README.md) · [Raw report](builds.json)

![The index records context, byte offsets and ordered members.](../assets/index.svg)

[Transceiver](#skydivetransceiver) · [Session](#skydive) · [Desktop](#desktopcontrol) · [Other](#other) · [SQL](#sqlite-declarations)

Offsets are hexadecimal byte positions in the nested executable. A dash means this exact signature was absent from the selection. Short names have unresolved parents. Numbers in parentheses count reflected members.

## SkydiveTransceiver

| Type | 1002518 | 1002552 | Members in descriptor order |
| --- | --- | --- | --- |
| `SkydiveTransceiver.CommandCompletionTiming` · struct (4) | 0xe7fd48 | 0xe8ba74 | readyToStartMilliseconds, executionMilliseconds, readyAt, observedAt |
| `SkydiveTransceiver.ExternalScreenEncoder` · 7 (4) | 0xe803cc | 0xe8c0f8 | keyframes, configuration, displayGeneration, preparedSettings |
| `SkydiveTransceiver.ExternalScreenFrame` · 7 (5) | 0xe8033c | 0xe8c068 | pixels, sei, forceKeyFrame, displayGeneration, onEncoded |
| `SkydiveTransceiver.HistoryAttachmentAssembler` · struct (5) | 0xe7e61c | 0xe8a348 | transferID, attachment, bytes, nextIndex, count |
| `SkydiveTransceiver.HistoryAttachmentChunk` · struct (5) | 0xe7e590 | 0xe8a2bc | transferID, attachmentID, index, count, data |
| `SkydiveTransceiver.HistoryDeferredFiles` · struct (3) | 0xe7f69c | 0xe8b3c8 | taskID, count, wireBytes |
| `SkydiveTransceiver.HistoryDeferredTasks` · struct (4) | 0xe7f65c | 0xe8b388 | ids, visibleCount, submissionIDs, wireBytes |
| `SkydiveTransceiver.HistoryItem` · struct (9) | 0xe7e318 | 0xe8a044 | id, kind, taskIDs, created, expiresAt, revision, text, ciphertext, _attachments |
| `SkydiveTransceiver.HistoryPageRequest` · struct (3) | 0xe7e668 | 0xe8a394 | originRevision, pageIndex, stream |
| `SkydiveTransceiver.SkydiveAppBootstrap` · struct (16) | 0xe7e86c | 0xe8a598 | model, messages, context, reasoningEffort, elapsedCredit, symbolicHotKeys, previews, canvases, ink, stateSnapshot, submissionID, history, stateCheckpoint, frameTelemetry, inspect, reserving |
| `SkydiveTransceiver.SkydiveAppBootstrap.Answer.Transport` · struct (2) | 0xe7ea50 | 0xe8a77c | type, sdp |
| `SkydiveTransceiver.SkydiveAppEvent` · multi-payload enum (17) | 0xe7eae4 | 0xe8a810 | created, attachmentRequest, attachmentChunk, attachmentUnavailable, historyRequest, memoryUpdate, memoryUpdateChunk, accepted, commands, label, safetyStarted, safetyFinished, tool, inspectStarted, frameTelemetry, error, closed |
| `SkydiveTransceiver.SkydiveAppEvent.CloseReason` · enum (4) | 0xe7ec00 | 0xe8a92c | clientClosed, expired, protocolError, serverClosed |
| `SkydiveTransceiver.SkydiveAppEvent.Command` · struct (4) | 0xe7ee24 | 0xe8ab50 | body, kind, ink, waitTimestamp |
| `SkydiveTransceiver.SkydiveAppEvent.Command.Keys` · enum (31) | 0xe7f204 | 0xe8af30 | type, x, y, absolute, relative, button, dy, dx, key, character, name, text, ms, from, to, center, radius, points, at, origin, size, title, style, degrees, timestamp, action, drawingID, canvasID, start, end, taskID |
| `SkydiveTransceiver.SkydiveAppEvent.Command.Kind` · enum (33) | 0xe7ee64 | 0xe8ab90 | move, click, drag, scroll, press, hold, hotkey, text, sleep, wait, stop, hangup, release, inspect, box, fill, rect, line, platter, circle, arc, polyline, label, canvas, ink, angle, confirm, cancelConfirmation, canvasList, clearAnnotations, activate, dismiss, finish |
| `SkydiveTransceiver.SkydiveAppEvent.FrameTelemetry` · struct (5) | 0xe7ec68 | 0xe8a994 | eventID, frameID, inputVideoCaptureNTPMilliseconds, metrics, frameTokenTotals |
| `SkydiveTransceiver.SkydiveAppEvent.FrameTelemetry.Metrics` · struct (2) | 0xe7ecb4 | 0xe8a9e0 | service, engine |
| `SkydiveTransceiver.SkydiveAppEvent.FrameTokenTotals` · struct (2) | 0xe7ec40 | 0xe8a96c | inputTokens, outputTokens |
| `SkydiveTransceiver.SkydiveAppEvent.Ink` · struct (7) | 0xe7edc0 | 0xe8aaec | tool, gesture, color, size, speed, points, text |
| `SkydiveTransceiver.SkydiveAppEvent.Keys` · enum (25) | 0xe7f520 | 0xe8b24c | history, windowIndex, type, session, id, updates, title, outcome, explanation, error, code, message, reason, delivery, clientEventID, batch, update, chunk, stateRevision, submissionID, labelID, checkID, callID, frameTokenTotals, inputVideoCaptureNTPMilliseconds |
| `SkydiveTransceiver.SkydiveAppEvent.Placement` · struct (2) | 0xe7ed98 | 0xe8aac4 | at, style |
| `SkydiveTransceiver.SkydiveAppEvent.Point` · struct (2) | 0xe7f074 | 0xe8ada0 | x, y |
| `SkydiveTransceiver.SkydiveAppEvent.RejectedReply` · struct (2) | 0xe7f000 | 0xe8ad2c | reason, eventType |
| `SkydiveTransceiver.SkydiveAppEvent.SafetyOutcome` · enum (4) | 0xe7ebc0 | 0xe8a8ec | allowed, blocked, cancelled, unavailable |
| `SkydiveTransceiver.SkydiveAppEvent.Style` · struct (5) | 0xe7f028 | 0xe8ad54 | fill, stroke, color, width, textStyle |
| `SkydiveTransceiver.SkydiveAppEvent.Style.CodingKeys` · enum (5) | 0xe7f1b8 | 0xe8aee4 | fill, stroke, color, width, textStyle |
| `SkydiveTransceiver.SkydiveAppEvent.Update` · struct (9) | 0xe7ecdc | 0xe8aa08 | op, id, inputVideoCaptureNTPMilliseconds, command, preview, beginsTyping, append, inkPreview, points |
| `SkydiveTransceiver.SkydiveAppEvent.Update.Keys` · enum (8) | 0xe7f414 | 0xe8b140 | op, command, preview, append, field, commandType, id, inputVideoCaptureNTPMilliseconds |
| `SkydiveTransceiver.SkydiveAppEvent.Update.Operation` · enum (4) | 0xe7ed58 | 0xe8aa84 | begin, delta, ready, cancelled |
| `SkydiveTransceiver.TaskStateCheckpoint` · struct (2) | 0xe7e23c | 0xe89f68 | revision, lastUpdateID |
| `SkydiveTransceiver.TaskStateFile` · struct (6) | 0xe7f860 | 0xe8b58c | id, ownerTaskID, revision, ciphertext, referencedTaskIDs, _referencedItemIDs |
| `SkydiveTransceiver.TaskStateMutation.CodingKeys` · enum (10) | 0xe7fbc0 | 0xe8b8ec | updateID, baseRevision, originEventID, nextTaskID, upsertTasks, deleteTaskIDs, upsertFiles, deleteFileIDs, upsertItems, deleteItemIDs |
| `SkydiveTransceiver.TaskStateMutationAssembler` · struct (4) | 0xe7f980 | 0xe8b6ac | updateID, count, nextIndex, bytes |
| `SkydiveTransceiver.TaskStateSnapshot` · struct (9) | 0xe7f6d0 | 0xe8b3fc | version, revision, lastUpdateID, nextTaskID, tasks, files, deferredTasks, _items, _deferredFiles |
| `SkydiveTransceiver.TransceiverPeer.EncodedFrame` · struct (5) | 0xe80a6c | 0xe8c798 | data, width, height, keyFrame, acceptedAt |

## Skydive

| Type | 1002518 | 1002552 | Members in descriptor order |
| --- | --- | --- | --- |
| `Skydive.AVASTiming.FrameKey` · struct (2) | 0xe68ec4 | 0xe74990 | session, capture |
| `Skydive.AVASTiming.Stage` · enum (12) | 0xe68fcc | 0xe74a98 | submitToReady, submitToAccepted, acceptedToReady, captureToReady, readyToStart, execution, videoQueueToSend, sendToFirstToken, inputPreparation, waitToInject, firstToken, betweenTokens |
| `Skydive.AppEventQueues` · class (6) | 0xe6c194 | 0xe77e50 | actions, writes, queuedCommands, typing, deferred, saving |
| `Skydive.AppEventQueues.Action` · struct (7) | 0xe6c1ec | 0xe77ea8 | update, receivedAt, display, steering, observation, stopGate, timingEntry |
| `Skydive.AppEventQueues.Write` · multi-payload enum (6) | 0xe6c250 | 0xe77f0c | memory, assemble, attachment, accepted, rejected, submit |
| `Skydive.ContextWindowHistory` · class (5) | — | 0xe74b88 | _wireOwner, _current, _previous, _pendingReset, _$observationRegistrar |
| `Skydive.CursorSample.Kind` · enum (4) | 0xe6e0f8 | 0xe79db4 | move, down, drag, up |
| `Skydive.DesktopVideo.FrameDisplay` · struct (5) | 0xe647b8 | 0xe70278 | dimensions, pictureWidths, inspection, target, cutoff |
| `Skydive.InspectionLayout` · struct (2) | 0xe64be0 | 0xe706a0 | activeSize, multiDisplay |
| `Skydive.LocalAnnotationBoard` · struct (2) | 0xe6c16c | 0xe77e28 | displayUUID, ink |
| `Skydive.LocalDisplaySelection.Display` · struct (5) | 0xe6495c | 0xe7041c | uuid, id, bounds, pixels, rotation |
| `Skydive.MultiDisplayComposition` · struct (9) | 0xe64c08 | 0xe706c8 | bounds, activeFrame, activeIndex, tiles, placeholder, background, outlinedBackgrounds, renderer, colorMatrix |
| `Skydive.OnboardingDockLayout` · struct (8) | — | 0xe7658c | scale, sizes, bounds, frames, separator, magnified, hovered, trackingBounds |
| `Skydive.PendingAppAttachments` · class (5) | 0xe6c3f4 | 0xe780b0 | update, remaining, assembler, request, bytes |
| `Skydive.PhysicalInputMonitor.KeyboardTaps` · struct (3) | 0xe70fd8 | 0xe7ccb8 | generation, observer, capture |
| `Skydive.PointerAccelerationProfile.Curve` · multi-payload enum (3) | 0xe6de04 | 0xe79ac0 | table, linear, parametric |
| `Skydive.PointerState.Snapshot` · struct (14) | 0xe6dfc0 | 0xe79c7c | generation, display, treatment, modelAngle, userPosition, physicalMove, modelPosition, modelMouseAction, ownsCursor, awaitingFirstEvent, heldButtons, modelHidden, virtualInput, followsDisplays |
| `Skydive.PrimaryHistoryRestore` · enum (5) | 0xe6c3a8 | 0xe78064 | checkpoint, pagedTasks, pagedWithSequence, paged, complete |
| `Skydive.SkydiveAppSession` · class (34) | 0xe69fa8 | 0xe75a74 | inspection, inspectionDeadlines, latestCapture, lastInspectionCapture, queues, submissionLookups, nextBatch, terminalCommands, pendingInput, pendingReview, needsUserPicture, steeringRevision, taskRevision, stateEpoch, memoryUpdates, pendingAttachments, historyArchive, historyID, inFlightSubmission, submissions, timingSessionID, submissionTiming, stopped, frameSubmissionFence, recentPictures, retiredPictureNTP, captureAfter, annotationDismissal, userInput, input, write, sendHistoryChunk, bufferedBytes, bufferChanges |
| `Skydive.SkydiveAppSession.Inspection` · struct (5) | 0xe6a150 | 0xe75c1c | id, display, source, started, submitted |
| `Skydive.SkydiveAppSession.Picture` · struct (3) | 0xe6a1f8 | 0xe75cc4 | ntp, observation, inspection |
| `Skydive.SkydiveStatsig` · struct (10) | 0xe64104 | 0xe6fbc4 | fpsCap, modelSpeeds, instantTyping, recordingsAllowed, reconnectReasons, transceiverPrompt, onboardingPractice, engines, prompt, refresh |
| `Skydive.ThumbnailBatch` · struct (5) | 0xe64880 | 0xe70340 | settings, startedAt, images, tiles, completeness |
| `Skydive.TransceiverAudioSpan` · struct (5) | 0xe695b4 | 0xe75080 | time, eventMode, consumedAt, samples, buffers |
| `Skydive.UserInputInterruption` · class (5) | 0xe68d04 | 0xe747d0 | state, cleanup, changes, hasConflictingHold, physicalModifierFlags |
| `Skydive.UserInputInterruption.Activity` · enum (3) | 0xe68dc0 | 0xe7488c | pointer, keyboard, click |
| `Skydive.UserInputInterruption.Observation` · struct (4) | 0xe68df4 | 0xe748c0 | revision, capturedAt, nack, advertisedNackTimes |
| `Skydive.VirtualInputRouter.InputScope` · enum (5) | 0xe6ff78 | 0xe7bc58 | desktop, absoluteMove, composer, virtualInput, nativeMenu |

## DesktopControl

| Type | 1002518 | 1002552 | Members in descriptor order |
| --- | --- | --- | --- |
| `DesktopControl.ClickPacing` · class (3) | 0xe7ae3c | 0xe86b1c | present, review, monitor |
| `DesktopControl.ClickPacing.Phase` · enum (3) | 0xe7ae70 | 0xe86b50 | reviewing, elapsed, continued |
| `DesktopControl.CursorSpeed` · enum (3) | 0xe7af98 | 0xe86c78 | deliberate, balanced, fast |
| `DesktopControl.DesktopAction` · enum (19) | 0xe7b030 | 0xe86d10 | move, pointerAngle, scroll, click, confirm, drag, press, hold, symbolicHotKey, text, ink, task, legacyTask, sleep, wait, cancelConfirmation, release, clearAnnotations, legacyStop |
| `DesktopControl.DesktopActionKind` · enum (7) | 0xe7afcc | 0xe86cac | move, scroll, click, drag, key, text, drawing |
| `DesktopControl.DesktopCanvasWindows.Canvas` · 7 (5) | 0xe7b150 | 0xe86e30 | id, window, isOpen, owner, drawing |
| `DesktopControl.DesktopDrawing` · struct (16) | 0xe7b1e0 | 0xe86ec0 | kind, points, color, fillColor, strokeColor, width, radius, startAngle, sweep, id, text, fontSize, fontName, textStyle, emphasized, pictureSize |
| `DesktopControl.DesktopDrawing.Kind` · enum (9) | 0xe7b2b0 | 0xe86f90 | box, fill, rect, line, circle, arc, polyline, label, platter |
| `DesktopControl.DesktopDrawingOverlay` · 7 (14) | 0xe7b3b8 | 0xe87098 | target, rasterSpeed, smoothing, drawing, panel, ink, remoteInk, tracking, hiddenButton, earlierHide, enabledInkTools, annotationsVisible, onAnnotationsChanged, inkPlaybackObserver |
| `DesktopControl.DesktopDrawingOverlay.Target` · multi-payload enum (2) | 0xe7b470 | 0xe87150 | display, window |
| `DesktopControl.DesktopInput` · class (27) | 0xe7b628 | 0xe87308 | settings, displayBounds, didLeaveDisplay, heldDisplayCrossing, dragPeekSource, targetScreen, target, state, location, lastClick, executor, textInput, relativeMouseMethod, ioHIDMouse, postedEvents, symbolicHotKeysEnabled, performTask, drawingOverlay, inkOverlay, pointerPassthrough, pointerPresentation, pacing, recentCommands, issuedCommands, isCancelled, releasing, didStop |
| `DesktopControl.DesktopInput.InputGuard` · struct (8) | 0xe7b950 | 0xe87630 | capturedAt, accepts, allowsModifierReset, releaseForConflict, beginAction, endAction, requireFreshPicture, isUninterrupted |
| `DesktopControl.DesktopInput.InputScope` · enum (5) | 0xe7b8dc | 0xe875bc | pointer, mouseButton, keyboard, drawing, passive |
| `DesktopControl.DesktopInput.ReplyProgress` · class (13) | 0xe7b830 | 0xe87510 | normalInkWidth, previewedInkPoints, sleepCredit, typingStarted, typingInWord, locatedPointer, refused, committedDisplaySwitch, dismissedAnnotation, steeringRevision, isCurrentSubmission, inputGuard, displayGeneration |
| `DesktopControl.InkCommand.Stroke` · struct (9) | 0xe7c040 | 0xe87d20 | tool, phase, text, instant, pictureSize, color, size, speed, points |
| `DesktopControl.InkMotion` · class (18) | 0xe7c230 | 0xe87f10 | points, incomingTangent, position, samples, sampleIndex, lastFrame, link, callback, continuation, draw, pacing, queuedDistance, queuedDuration, speed, segmentSpeed, speedMultiplier, smoothing, sealed |
| `DesktopControl.InkPacing` · class (9) | 0xe7c334 | 0xe88014 | motions, lastFrame, deadline, speed, frameSpeed, budget, platter, recoveryFrames, recoveryWake |
| `DesktopControl.InkPlayback` · class (10) | 0xe7c5c4 | 0xe882f0 | view, speedMultiplier, smoothing, tools, previewing, enabledTools, textBackground, active, failure, onChange |
| `DesktopControl.InkTool` · enum (11) | 0xe7bf44 | 0xe87c24 | pen, pen2, pen3, pen4, pen5, pen6, pen7, eraser, selection, bg, text1 |
| `DesktopControl.InkTracking` · class (17) | 0xe7c898 | 0xe885c4 | view, display, changed, poll, windows, windowPolling, pointerObservation, hoverWindowFrame, edgeInset, closeRegion, closeRegionFrame, originalCloseFrame, closeLink, shownAt, closePanel, passthrough, onHide |
| `DesktopControl.LocalCommandExecutor` · class (7) | 0xe7af34 | 0xe86c14 | isLocal, preflight, isSetUp, read, send, sendKeyboard, symbolicShortcut |

## Other

| Type | 1002518 | 1002552 | Members in descriptor order |
| --- | --- | --- | --- |
| `Boundary` · struct (4) | 0xe68e34 | 0xe74900 | revision, latest, resumeAfter, began |
| `CommandTiming` · struct (5) | 0xe7fd88 | 0xe8bab4 | command_id, input_video_capture_ntp_ms, capture_to_ready_ms, ready_to_start_ms, execution_ms |
| `DesktopCapture.ScreenVideoEncoder` · class (8) | 0xe75864 | 0xe81544 | codec, fps, width, height, quality, renderer, compression, mode |
| `FrameMetadata` · 7 (3) | 0xe8041c | 0xe8c148 | sei, keyframeRequest, onEncoded |
| `Gesture` · enum (10) | 0xe7f130 | 0xe8ae5c | stroke, hold, lift, move, down, on, off, copy, cut, paste |
| `InkPreview` · struct (4) | 0xe6c2c4 | 0xe77f80 | id, picture, progress, ink |
| `KeyboardFocus` · enum (2) | 0xe68a28 | 0xe744f4 | native, virtual |
| `LiveTyping` · struct (7) | 0xe6c344 | 0xe78000 | begin, isCurrent, progress, literal, sentBytes, firstAction, interrupted |
| `LocalDisplayCapture` · struct (9) | 0xe64804 | 0xe702c4 | target, filter, configuration, activeSize, frameSize, cursor, padding, composition, thumbnails |
| `PictureMode` · enum (5) | 0xe6476c | 0xe7022c | live, warmupIdle, warmupRequested, warmupEncoding, warmupSent |
| `Preview` · struct (4) | 0xe6c304 | 0xe77fc0 | id, placement, captureNTP, text |
| `Review` · struct (7) | 0xe7aea4 | 0xe86b84 | point, command, deadline, isCurrent, requestPicture, dismiss, phase |
| `State` · struct (8) | 0xe68d50 | 0xe7481c | revision, boundaries, acknowledgedNackTimes, pressedButtons, activeScope, pointerUnavailable, pictureRequiredAfter, cleaningUp |
| `StatisticsCounters.Outbound` · struct (5) | 0xe806d4 | 0xe8c400 | packets, retransmittedPackets, bytes, targetBitrate, totalSendDelay |
| `Tool` · enum (11) | 0xe7f09c | 0xe8adc8 | pen, pen2, pen3, pen4, pen5, pen6, pen7, bg, eraser, selection, text1 |

## SQLite declarations

| Table | 1002518 | 1002552 | Declared columns |
| --- | --- | --- | --- |
| `state` | 0xeb3d10 | 0xebfc40 | singleton, revision, last_update_id, last_digest, writer_epoch, next_task_id, import_id, import_started, last_receipt_id, last_receipt_revision |
| `pending` | 0xeb3ec5 | 0xebfdf5 | sequence, id, kind, payload, accepted |
| `tasks` | 0xeb3f68 | 0xebfe98 | id, record, wire_bytes |
| `files` | 0xeb3fe1 | 0xebff11 | id, owner_task_id, revision, ciphertext, wire_bytes |
| `file_task_refs` | 0xeb40f8 | 0xec0028 | file_id, task_id |
| `history_items` | 0xeb427a | 0xec01aa | id, kind, created, expires_at, revision, record |
| `file_item_refs` | 0xeb43c5 | 0xec02f5 | file_id, item_id |
| `history_blobs` | 0xeb44e6 | 0xec0416 | id, item_id, media_type, byte_count, sealed |
| `history_session` | 0xeb463a | 0xec056a | singleton, number, id, confirmed, activity, writer_pid, writer_process |
