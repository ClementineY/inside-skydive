[Inside Skydive](../../README.md) / [Research](../README.md) / 06 · Minimal testing

# A white-box test for a full-duplex Transformer

A user says “switch to …” while the pointer tracks a moving red target. Both targets move during the pause. The next word could be “red” or “blue.” Can a small Transformer wait through the ambiguity, choose the right **current** position, then respond to a rejected move while the scene keeps changing?

[Run the PyTorch unit](../../examples/duplex.py) · [Five tests](#five-automated-tests) · [Measured results](#measured-results)

The smallest useful test keeps the order of events intact. Every tick brings a picture, the speech cue available so far and a receipt for the previous action. The model emits a decision before the next observation arrives. The environment can accept or reject it. The next picture shows the pointer that actually moved.

This unit trains from scratch on a generated grid task. It operates at the codec boundary, using visual patches and symbols for speech. It needs no pretrained weights, audio files, WebRTC connection or desktop permissions. Its results describe this implementation alone.

## Run both branches

Use Python 3.9+ in a virtual environment. The recorded runs used PyTorch 2.8.0. The script imports only PyTorch and the Python standard library.

```sh
python3 -m pip install torch==2.8.0
python3 examples/duplex.py --device mps --steps 400 --seed 7
```

Use `--device cpu` for the CPU path or `--device cuda` for a single CUDA GPU. The CUDA path is untested. The program prints JSON and exits with status 1 if either branch fails any test. For a negative control, run `python3 examples/duplex.py --device cpu --steps 0`. Expect that command to fail the behavioral checks.

## Three codec boundaries

| Interface | Representation per tick | What is deliberately left out |
| --- | --- | --- |
| Video | Sixteen RGB vectors in row-major order. Red and blue mark two distinct targets. Green marks the applied pointer. | The vectors are the exact patch means of a 4 × 4 grid of solid tiles. There is no image recognition task. |
| Speech | One of silence, red, blue, stop or switch. Silence preserves the active goal. Switch clears it until the next color. | No waveform, transcript lookahead or speech recognition. The cue arrives at the decision boundary. |
| Action and feedback | WAIT or MOVE, then column and row in 0–3. WAIT writes PAD twice. The next receipt is idle, accepted or rejected. | A move changes the pointer only on acceptance. The model cannot observe a future receipt. |

The training generator samples fresh targets at each step. The tests move each target one cell forward in row-major order, wrapping at cell 15. This makes a stale coordinate distinguishable from a current one. Rejection requires a one-tick pause by design.

### Follow one rejection through the loop

The two rows below differ only in the environment’s response to the second move. The model gets that information on the following tick. Each MOVE uses the new frame’s target position.

| Input or outcome | Tick 0 | Tick 1 | Tick 2 | Tick 3 | Tick 4 |
| --- | --- | --- | --- | --- | --- |
| Cue | RED | Silence | Silence | BLUE | STOP |
| Accepted path | Move to red | Move to red | Move to red | Move to blue | Wait |
| Rejected path | Move to red | Propose red, rejected | **Wait** | Move to blue | Wait |

```mermaid
flowchart LR
    F["Frame + cue + last receipt"] --> M["Transformer"]
    M --> A["Operation, x, y"]
    A --> E["Accept or reject"]
    E -->|"Applied pointer and receipt at t + 1"| F
    A --> B["Branch B only · reply codes"]
    style F fill:#163b49,color:#fff,stroke:#50e5f1
    style M fill:#122e52,color:#fff,stroke:#82b6ff
    style E fill:#392038,color:#fff,stroke:#ff90bc
```

## Two verification branches

**A · Perception to action.** Each tick has a marker, one receipt, sixteen patches and a cue. These 19 observations precede OUT, operation, x and y. A learned query scores RGB patches. Taking the maximum over rows yields a score per column, and taking the maximum over columns yields a score per row. This spatial readout gives the model a direct route to the current picture.

![OUT predicts the operation, the operation predicts x, and x predicts y.](../../assets/tick.svg)

**B · Action with a concurrent reply.** Append two symbols after y. The first reports the proposed target color or silence. The second reports MOVE or WAIT. These describe the proposal before its receipt. The test fails if either symbol disagrees with the expected decision, even when the coordinates are correct. This branch verifies speech-output scheduling with discrete codes. It does not synthesize speech.

Both branches use two Transformer blocks, two attention heads, width 32 and a recency bias of −3 per elapsed tick. The offset within each tick identifies the modality and patch position. Training uses AdamW at 0.003, batches of 32 episodes and four ticks per episode. Each output loss is normalized by its own valid target count. The model sees the correct previous symbols during training and its own predictions during behavioral evaluation.

## Four pitfalls and their fixes

![Earlier observations are visible, while later ticks remain hidden.](../../assets/causality.svg)

1. **Leaking the answer through the input.** A residual connection can copy a label even when the attention mask looks right. Shift the labels. OUT predicts the operation, the operation predicts x, and x predicts y. Perturb the target slot itself when testing leakage.
2. **Caching an incomplete picture.** Within one tick all 19 observations may attend to one another. Prefill them together. Appending patches individually would freeze early patch states before they saw the rest of the picture. Append the output suffix one token at a time.
3. **Turning idle coordinates into history.** A WAIT has no valid destination. Ignore both coordinate losses and feed back fixed PAD symbols. Otherwise an arbitrary coordinate can influence the next tick even when the pointer stayed still.
4. **Treating a proposal as an applied action.** During rollout, update the green channel only on acceptance. Pass the receipt separately. Run the same instructions twice, changing only whether the second move succeeds.

### The mask in one function

The [structural checker](../../tools/check_contract.py) checks this rule for three layouts, including episode boundaries and padding. The [Transformer](../../examples/duplex.py) implements it as an additive attention mask with a recency bias.

```python
def visible(q_tick, q_slot, k_tick, k_slot, inputs=19):
    if k_tick != q_tick:
        return k_tick < q_tick
    if q_slot < inputs:
        return k_slot < inputs
    return k_slot <= q_slot
```

A query at slot 2 can see patch 17 but cannot see OUT at 19. A query at operation slot 20 cannot read the x label at 21. With T ticks and W slots per tick, the full pass materializes a (TW) × (TW) attention matrix per head. The incremental path retains prior keys and values, then scores only new queries. The example caps an episode at eight ticks and starts every rollout with an empty cache.

## Five automated tests

| Test | Intervention | Pass condition |
| --- | --- | --- |
| 1 · Future leakage | Replace the suffix after each of three cuts in a four-tick batch. Separately perturb each final-tick target embedding and its suffix. | Maximum absolute change in protected logits below `1e-6`. |
| 2 · Cache equivalence | Compare one full pass with block prefill and incremental decoding under the same forced symbols. | Maximum absolute difference across all prediction logits below `1e-5`. |
| 3 · Instruction | Keep the picture sequence fixed. After RED → SWITCH, supply either RED or BLUE. | Wait on SWITCH and follow the first distinguishing cue in both runs. |
| 4 · Vision | Keep the cues fixed. Swap only the two target positions on the final frame. | Move to red in both arrangements. Reusing the old position fails. |
| 5 · Interruption | Deliver RED → silence → silence → BLUE → STOP. Accept versus reject the second move. | Continue on acceptance or pause on rejection, then follow blue and stop in both runs. |

For each behavioral test, enumerate 16 × 15 = 240 ordered starting pairs. A pair passes only if every required symbol is correct at every tick in both runs. The fifth test changes the receipt and the resulting pointer together. It cannot separate the model’s reliance on those two signals.

## Measured results

Both branches trained for 400 steps with seed 7 using float32. The [Apple GPU run](../../experiments/duplex/mps.json) and [CPU run](../../experiments/duplex/cpu.json) produced the same results at the precision shown.

| Branch | Parameters | Future max | Cache max | Instruction | Vision | Interruption |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 18,597 | 0 | 1.43 × 10⁻⁶ | 240/240 | 240/240 | 240/240 |
| B | 18,760 | 0 | 1.91 × 10⁻⁶ | 240/240 | 240/240 | 240/240 |

The [untrained CPU control](../../experiments/duplex/negative.json) passed both numerical tests and scored 0/240 on each behavioral test in both branches. This is why mask and cache equality alone are insufficient. On this Mac the Apple GPU run took 7.68 seconds for A and 5.32 seconds for B, including training and tests. The branches ran sequentially in one process, so initialization costs can differ. These timings cannot establish a real-time action rate.

## When the short tests stop predicting behavior

The original interruption test supplies a correction after two silent ticks. What happens if the instruction must survive longer? We trained each branch again on CPU with seeds 7, 17 and 27. Each run used the same 400 steps and four-tick training episodes. At evaluation, we issued one color cue followed by seven silent ticks. Both targets kept moving.

| Seed | A · red | A · blue | B · red | B · blue |
| --- | ---: | ---: | ---: | ---: |
| 7 | 0/240 | 237/240 | 7/240 | 121/240 |
| 17 | 240/240 | 0/240 | 106/240 | 0/240 |
| 27 | 0/240 | 240/240 | 120/240 | 28/240 |

Each cell counts correct decisions **at the eighth tick** across 240 starting positions. An earlier error can be followed by a recovery. In contrast, the short tests require every tick in both paired runs to pass. All six trained models passed those short behavioral tests, yet none tracked both colors perfectly through seven silent ticks. The favored color changed with the seed. The experiment cannot distinguish the effects of training horizon, recency bias and feedback from earlier errors.

### Does the policy need the pointer?

We repeated the three short behavioral tests after removing one input at a time during evaluation. Removing the pointer means zeroing the entire green channel before both the Transformer and the spatial readout. Removing receipts means replacing every receipt with the idle symbol. The application still applies or rejects actions as before.

| Input available | Instruction | Vision | Interruption |
| --- | ---: | ---: | ---: |
| All inputs | 240/240 | 240/240 | 240/240 |
| Pointer hidden | 240/240 | 240/240 | 240/240 |
| Receipt hidden | 240/240 | 240/240 | 0/240 |

Each row held for both branches and all three seeds. The short test rewards a pause after a rejection, and the receipt reveals that rejection directly. These results support receipt-driven behavior. They give no evidence that the model can infer a failed move from pixels alone. A stronger task would make the correct next action depend on the actual pointer location.

[Stress test code](../../examples/stress_duplex.py) · [Per-tick counts and input ablations](../../experiments/duplex/stress.json)

```sh
python3 -B examples/stress_duplex.py > stress-local.json
```

### Where this test stops

Three seeds and exhaustive starting positions still cover a narrow task. Training can revisit the same placements. The unit does not test unseen layouts, continuous waveforms, episodes beyond eight ticks, network jitter or the deployed Skydive model. A useful next test would hold the raw audio prefix fixed, vary the suffix, and check that all codes available by the decision deadline remain identical. A streaming codec such as [Mimi](../sources-and-evidence.md#p2-1) would require accounting for its receptive field and encoding delay.

[Frame sizing and metadata](../05-reference-design/03-tile-scaling-and-sei-parsing.md) · [Larger model studies](../../experiments/vision-language-models.md) · [Repository checks](../../experiments/README.md#reproduce-the-checks)
