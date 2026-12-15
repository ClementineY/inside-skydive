[Inside Skydive](../../README.md) / [Research](../README.md) / 01 · Performance

# What Skydive’s speed claims measure

## What changed at launch

OpenAI introduced Skydive in the ChatGPT Mac app on December 14, 2026. The user can ask for guidance or action by typing or speaking, redirect ongoing work, and receive text or drawings on screen. OpenAI connects the product's history to its acquisition of Software Applications Incorporated, maker of Sky. That lineage does not establish that a particular Sky subsystem survived into Skydive. [Launch](../sources-and-evidence.md#p1-1) · [Acquisition](../sources-and-evidence.md#p1-6)

![OpenAI reports 17× and 26× faster cue responses, and about 11 versus 2 minutes per task.](../../assets/benchmarks.svg)

| Measurement | Reported result | Scope |
|---|---|---|
| Newly visible information to a corresponding click | Default 17× faster; Fastest 26× faster | Existing ChatGPT computer use with the same GPT-6.1 Terra model on Fast was the baseline. No absolute latency follows from either ratio. |
| Desktop task on OSWorld 2.1 | About 11 minutes previously and 2 minutes with Skydive, with similar accuracy | Includes application waits and multiple decisions. The published narrative does not specify how failed trials entered the time statistic. |
| Human task duration | Median 1.6 hours | A distinct population and summary statistic. |

The [launch report](../sources-and-evidence.md#p1-1) associates these speedups with continuous observation and overlapping execution. The comparison measures the combined system. It cannot isolate the contribution of each change.

### When a live feed changes the observation window

![A live stream can carry a screen change during an action. A screenshot loop waits for its next request.](../../assets/observation.svg)

[OpenAI’s launch description](../sources-and-evidence.md#p1-1) explains why a changed screen can reach the service while an action is still underway. The diagram illustrates order only. The [frame telemetry](../02-capture-and-inference/02-frame-selection-and-inference.md#2-frame-selection-and-injection) cannot identify which picture the model used for a specific click.

## Reading a latency claim

A click has several possible endpoints. The [Mac field index](../../evidence/index.md#other) contains a `CommandTiming` record with a capture timestamp, a command ID and three durations. The launch benchmark starts when new information becomes visible. A screen capture can occur later. That difference matters even before the command exists.

| Boundary | Candidate observation | What remains outside it |
| --- | --- | --- |
| Scene changes | The target application presents a new state | Time until capture |
| Capture → ready | `capture_to_ready_ms` | The split between encoding, transport and inference |
| Ready → start | `ready_to_start_ms` | Why execution waited |
| Start → completion | `execution_ms` | When the destination displays the result |

Adding the three durations is valid only if the intervals are contiguous and refer to the same command. A first-token timestamp is often inside another interval. Counting it again can inflate the estimate. An action may also be rejected, in which case a completed-click time does not exist.

### How to read a command timing record

In the [field index](../../evidence/index.md#other), find `CommandTiming` at `0xe7fd88` in build 1002518 and `0xe8bab4` in 1002552. Both declarations pair `command_id` with `input_video_capture_ntp_ms`. Two commands could refer to the same picture, so grouping by capture time alone could combine unrelated durations. Preserve both identifiers and the session boundary.

For a visible-response measurement, also record the first frame showing the cue and the first frame showing the effect. Without those endpoints, the three client durations cannot answer how long the user waited.

### Why the speedups differ

The cue benchmark times a response to new visual information. OSWorld measures complete tasks, including application waits and multiple decisions. The published figures come from different workloads. They cannot be combined to recover a per-click time or the fraction of a task spent waiting for inference.

For a serial task, let R be time spent waiting for responses and W be all remaining work. Speeding responses by a factor s gives a task speedup of `(R + W) / (R / s + W)`. Even instantaneous responses leave W unchanged. Overlapping work requires measuring the critical path instead. A fair comparison pairs initial application states and reports failures and timeouts alongside durations for completed tasks.

## Model versus product

OpenAI reports Terra's separate model evaluations, including 50.3% on Terminal-Bench 4.0 at its highest reasoning setting, and launch prices of $1 per million input tokens, $0.05 cached input and $5 output. These are historical model figures. The public model API alone does not supply the Mac app, desktop permissions, review UI or the complete Skydive interaction loop. [Terra release](../sources-and-evidence.md#p1-4)

## Access, usage and privacy

The [Mac guide](../sources-and-evidence.md#p1-5) specifies macOS 26 or later. At launch, Pro availability excluded the EEA, UK and Switzerland. Business Premium included those regions. Usage starts with typing or listening, so a session can consume allowance before the first click.

The [launch estimates](../sources-and-evidence.md#p1-1) assume the entire shared allowance goes to Skydive. OpenAI listed 5, 10 and 25 hours per week for Pro 100, 200 and 500 at Default, 2.7 hours for Pro 500 at Fastest and 5 hours for Business Premium. These figures describe launch conditions.

OpenAI’s [data handling explanation](../sources-and-evidence.md#p1-1) distinguishes raw video and audio, which it says it does not retain, from transcripts, screen summaries and action records it may retain for flagged cases.

## Which benchmarks belong to the model?

The [Terra announcement](../sources-and-evidence.md#p1-4) reports a 15 percentage point gain on Agents’ Last Exam at medium effort and a Terminal-Bench 4.0 comparison of 50.3% versus 21.5%. Its separate internal error benchmark reports a decline from 53.6% to 16.7% at low effort and 4.3% for the newer model at maximum effort. None of these tests measures the interval between a change on a Mac display and the next click.

---

[Research index](../README.md) · [Screen capture and WebRTC](../02-capture-and-inference/01-screen-capture-and-webrtc.md)
