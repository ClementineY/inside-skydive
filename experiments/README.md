[Skydive](../README.md) / Study status

# What has been checked?

The [minimal Transformer](../research/06-validation/README.md) was trained and tested on an Apple GPU and CPU with a generated grid task. The [larger model comparisons](vision-language-models.md) remain proposals. The Mac release evidence comes from static inspection. No live Skydive latency was measured.

![The four planned comparisons test frame injection, encoding, fine-tuning and audio.](../assets/studies.svg)

## Reproduce the checks

Run each command from the repository root. Both release checks need the [two release archives](../evidence/README.md#reproduce).

| Command | Requirements | Failure means |
| --- | --- | --- |
| `python3 -B tools/verify.py` | Python 3.9+ | The checked-in reports, citations, chapter examples, diagrams or attention checks disagree. |
| `python3 -B examples/check_frames.py` | Python and Swift compiler on macOS | The implementation failed to compile or violated a sizing or metadata expectation. |
| `python3 -B tools/check_releases.py old.zip new.zip` | Python and both ZIPs | An archive, executable, literal offset or regenerated artifact differs from the published evidence. |

For a second route to the selected Swift records, run `python3 -B tools/crosscheck_types.py old.zip new.zip` on macOS. See the [worked example](../evidence/README.md#from-a-type-entry-to-nine-fields) for the byte arithmetic.

The [release checker](../tools/check_releases.py) reads each expected byte sequence at its stored offset and checks that it is the first occurrence. The two archives reproduced all 61 literal offsets per build, the complete JSON report and the standalone explorer. This establishes reproducibility with these inputs. The [type-list cross-check](../evidence/README.md#cross-checking-the-selected-records) covers the selected records only.

For the small model, follow the [two-branch run instructions](../research/06-validation/README.md#run-both-branches). The numerical checks compare actual logits. The separate [structural checker](../tools/check_contract.py) checks visibility and episode boundaries without loading PyTorch.

The [extended CPU runs](../research/06-validation/README.md#when-the-short-tests-stop-predicting-behavior) exposed failures after seven silent ticks across three seeds. Removing the receipt also eliminated all correct interruption pairs.

## Proposed model work

[Four larger studies](vision-language-models.md) would test incremental inference, action representation, adaptation and speech alignment with real recordings. Keep rejected actions and timeouts in the denominator.

## What to retain for a future run

| Record | Fields needed for comparison |
| --- | --- |
| Run manifest | Checkpoint and processor revisions, framework, backend, device, precision, preprocessing, input hashes, warm-up count and condition order |
| Session | Recording ID, split, task, clock domains, display generation and instruction revision |
| Decision | Source frame, last available cue, proposal ID, first preview, first valid parse, receipt and first visible effect |
| Outcome | Success, rejection, timeout or interruption, plus target error and peak memory where applicable |

Split by session before tuning. Keep the same held-out sessions across conditions and balance the order of runs. Report cold startup separately. Measure paired differences at the session level and keep failed attempts in the success denominator. If a backend cannot execute an arm, identify it as unrun and give the reason.
