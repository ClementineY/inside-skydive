[Inside Skydive](../README.md) / [Study status](README.md)

# Four experiments for streaming vision-language models

**Study plan.** These four larger studies have not been run. These comparisons test independent implementations. The [Mac timing fields](../research/02-capture-and-inference/02-frame-selection-and-inference.md) motivate the questions but cannot identify the model serving Skydive.

## Select a backbone

Start with a checkpoint that supports multiple images and exposes both token positions and reusable state. Record the processor revision, patch stride and merge factor from the selected configuration. For a hybrid model, list which layers retain recurrent state and which retain keys and values. Use the following controls to separate three possible causes of a timing difference.

| Design choice | What to hold fixed | What to record |
| --- | --- | --- |
| [Qwen2-VL’s dynamic resolution](../research/sources-and-evidence.md#p2-27) | Source image, processor and resize policy | Actual visual token count after preprocessing. Identical frame counts can still yield different sequence lengths. |
| [Gated Delta Networks](../research/sources-and-evidence.md#p2-25) | Input prefix and recurrent state at the same boundary | State restored per layer. A cache of attention keys and values alone cannot restore a recurrent update. |
| [Speculative decoding](../research/sources-and-evidence.md#p2-16) | Target model, prompt and output representation | Drafted, accepted and emitted token counts. A shorter serialization can change decoding time even with speculation disabled. |

These are controls for independent implementations. None of the three architectures is identifiable from the inspected client metadata.

![Four planned studies compare cache behavior, encoding, fine-tuning and audio.](../assets/studies.svg)

| Study | Controlled comparison | Record |
|---|---|---|
| 1. Incremental frames | At 60–100 consecutive boundaries in a recorded desktop session, compare cached appends with full re-prefill of the identical history | Time to first token, peak memory, maximum logit divergence, drift in target localization, positions after each append |
| 2. Output representation | Compare verbose and compact valid action descriptions with speculative decoding on/off and reasoning fixed or varied separately | Output tokens, draft acceptance, first preview, complete valid decision, target accuracy |
| 3. Learning to inspect and interrupt | Compare zero-shot inference with a LoRA adapter on the same held-out recordings, using separate sessions for tuning | Inspection frequency and benefit, stale-target actions, response to partial instructions, time to stop, and held-out target success |
| 4. Audio, scene and action alignment | Compare a frozen streaming encoder plus a learned projector on 10–20 cue phrases with the small causal model described below | Counterfactual cue response, tick alignment and the five causal checks in the [minimal unit](../research/06-validation/README.md) |

Use identical recordings and freeze model revision, dtype, device and warm-up before paired comparisons. Distinguish count of proposed actions from confirmed actions. For study 4, transcribed incremental text is a useful control but cannot establish native audio grounding.

## 1. Establish a correct incremental baseline

Start with the smallest candidate that supports the required image sequence. Freeze the model revision, processor, chat template, numerical precision and visual preprocessing. Keep each frame's resized dimensions, patch grid, token count and temporal position alongside its capture ID.

| Arm | History supplied | Question |
| --- | --- | --- |
| Full prefix | All observations and the same forced output tokens through this boundary | What should the next logits be? |
| Incremental | Cached prefix plus exactly the new block | Does state reuse preserve that function? |
| Current frame | Initial instruction and newest image only | How much task information is lost when history is discarded? |

Run 60–100 frame boundaries under teacher forcing before permitting free generation. A single sampled-token difference alters all later inputs. Comparing logits after that divergence would measure a difference in history. At the first mismatch, compare token IDs, positional indices, visibility masks and cache lengths in that order.

As a negative control, restart the temporal position counter at each append while keeping image content fixed. If the check cannot distinguish this path from the full pass, inspect whether the backend actually consumes the supplied positions. Establish the numerical variation of repeated full passes at the same precision before interpreting a difference. Resolve unexplained divergence before comparing speed.

With a mixed recurrent and attention backbone, carry both forms of state forward. Record the logical sequence length independently from allocated memory. A preallocated cache can show flat allocated bytes while its valid prefix grows. Report time to the first output token, incremental compute time, peak device memory and target error by frame number. Separate the first cold request.

## 2. Separate serialization from decoding speed

Hold the operation and target fixed. Cross two representations, a structured object and a compact line, with two decoding modes, ordinary and speculative. Repeat the four arms at each reasoning setting the chosen runtime actually supports. Mark unsupported combinations explicitly. A configuration field alone does not establish that a runtime executed a draft head.

Measure from input availability to **first preview**, **first complete parse** and **first valid decision**. Incomplete coordinates and rejected commands count as failures. Report generated tokens and accepted draft tokens separately. A shorter encoding can save bytes while adding tokens under a different tokenizer. A fast first preview can still be followed by a slow correction.

Randomize arm order within each scene and reuse prompt content. Synchronize device timing before reading elapsed work. Report per-scene differences and success rates alongside median and p95 durations.

## 3. Compare zero-shot behavior with a small adapter

Use consented recordings with event timestamps. Reserve entire layout families, tasks and speakers before tuning. Adjacent frames must stay in the same split. Replay can establish whether a proposed target was visible. To measure actual recovery or action effects, run both policies in an application that accepts input and records the outcome.

| Condition | Controlled change | Score |
| --- | --- | --- |
| Delayed menu | Vary the interval between request and appearance | Actions before a valid target exists |
| Dense labels | Use 8–10 pixel text and offer a higher-resolution observation | Correct selections gained per extra inspection |
| User correction | Change the instruction after a proposal but before acceptance | Operations against the superseded request |
| Displaced pointer | Compare sessions with and without a user moving the pointer | Time to regain the intended target |
| Context reset | Retain only the task note and current scene | Recovery without repeating a completed action |

Compare with an always-inspect baseline to distinguish better target selection from simply processing more pixels. Report the fraction of scenes solved without inspection and the cost of each extra frame. Keep the adapter rank, target layers, optimizer, number of updates and training hardware in the run manifest.

## 4. Establish what the audio adds

Use the [minimal causal model](../research/06-validation/README.md) to validate the time axis first. For a larger vision-language model, freeze the speech encoder initially and train a projection into the decoder width. Keep the original sample intervals for every projected block. A centered window can reveal speech that was unavailable at the nominal decision time.

Compare audio, incremental transcription and an instruction-free control on the same 10–20 cue phrases. Pair identical prefixes with different final targets. Record the first tick at which the cue becomes unambiguous, the first correct action and any earlier wrong commitment. A transcript available in full at tick zero would give the text arm an unfair timing advantage.

## How to interpret a faster run

| Observation | First check | Claim the comparison can support |
| --- | --- | --- |
| Cached inference finishes earlier but logits drift | Compare positions, prefix tokens and recurrent state at the first mismatch | A different computation finished earlier |
| Compact output parses earlier but misses more targets | Compare valid actions on paired sessions and count failures | The representation changed the speed and accuracy tradeoff |
| Inspection improves selection but increases delay | Count extra frames and time to a correct selection | The gain applies to the tested inspection policy |
| Audio wins only against a delayed transcript | Align both inputs to the first unambiguous cue | Input availability may explain the difference |

Choose the primary endpoint before examining results. For a desktop task, time to the first correct visible effect requires an interactive run. A recording can support time to a valid prediction, but the recording cannot respond to a new action.

## What a publishable run needs

Record the model and processor revisions, memory peak, precision, context length, device, warm-up policy and timing boundaries. Separate replay scores from interactive outcomes.

Use the [shared run records](README.md#what-to-retain-for-a-future-run). Keep a row for every attempted episode, including timeouts. Use the episode as the resampling unit when estimating uncertainty. Hundreds of adjacent frames from the same scene are correlated. No trained model or measured throughput is supplied here.

---

[Minimal unit](../research/06-validation/README.md) · [Study status](README.md)
