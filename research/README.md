[Inside Skydive](../README.md) / Research

# How a screen change becomes a desktop action

A menu opens while the pointer is moving. Which frame could the service have used? Can the Mac still apply the command if the window moves? How would we know whether the click worked? Follow those questions through the client records, then examine the independent reference designs and test results.

![Capture, interpretation and execution with the screen feeding back into the next observation.](../assets/architecture.svg)

**Start with the evidence.** [Explore the two builds](https://clementiney.github.io/inside-skydive/) · [Check the extraction method](../evidence/README.md) · [Read the findings](../evidence/README.md#findings-shared-by-both-builds)

## [01 · Performance](01-performance/01-response-time-and-task-speed.md)

**[What Skydive’s speed claims measure](01-performance/01-response-time-and-task-speed.md)**

Which clock starts when a visual cue appears, and which stops when the task is done?

## [02 · Capture and inference](02-capture-and-inference/01-screen-capture-and-webrtc.md)

**[How screen capture, audio and WebRTC fit together](02-capture-and-inference/01-screen-capture-and-webrtc.md)**

Connect a picture to its audio interval, display generation and coordinate system.

**[Which frames reach inference?](02-capture-and-inference/02-frame-selection-and-inference.md)**

Follow a frame from capture through queueing, selection and token accounting.

**[The client protocol from session answer to queued action](02-capture-and-inference/03-session-and-update-protocol.md)**

Follow the command and attachment payloads into separate queues. Compare Swift storage with the keys available to the decoder.

## [03 · Execution and review](03-execution-and-review/01-command-dispatch-and-recovery.md)

**[From command preview to desktop action](03-execution-and-review/01-command-dispatch-and-recovery.md)**

Trace a command through focus changes, partial input, drawing and task recovery.

**[What a review prompt can tell us](03-execution-and-review/02-permissions-review-and-evaluation.md)**

Separate OS permissions, service decisions and evidence of an application change.

## [04 · Streaming memory](04-streaming-memory/01-streaming-context-and-memory.md)

**[How a desktop agent can keep context while acting](04-streaming-memory/01-streaming-context-and-memory.md)**

Compare the memory needed for recent pixels, earlier instructions and task state.

## [05 · Reference design](05-reference-design/01-observation-to-action.md)

**[Designing a client that can interrupt and resume work](05-reference-design/01-observation-to-action.md)**

Assign responsibility for a proposal, its acknowledgement and the effect in the application.

**[Binding frame metadata to a resumable session](05-reference-design/02-frame-metadata-and-session-resume.md)**

Define the proposed H.264 records and decide when a checkpoint is safe to reuse.

**[Sizing a frame and reading its H.264 metadata](05-reference-design/03-tile-scaling-and-sei-parsing.md)**

Run the Swift scaler and writer against an independent Python grid search and metadata reader.

## [06 · Minimal testing](06-validation/README.md)

**[A white-box test for a full-duplex Transformer](06-validation/README.md)**

Train two small branches from scratch. Test whether the model waits for an instruction, follows a moving target and changes course after a rejected action. [Inspect the five tests](06-validation/README.md#five-automated-tests) and [see where the model fails](06-validation/README.md#when-the-short-tests-stop-predicting-behavior).

[Study status](../experiments/README.md) · [Source guide](sources-and-evidence.md)
