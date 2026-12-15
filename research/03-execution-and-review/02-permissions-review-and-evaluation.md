[Inside Skydive](../../README.md) / [Research](../README.md) / 03 · Execution and review

# What a review prompt can tell us

## Before a consequential action

OpenAI describes faster first-tier probes that refer flagged activity to a lower-latency second reasoning tier. The checks operate synchronously so a flagged response or action can be stopped. The product also pauses for user review before certain actions. These are separate mechanisms. Screen Recording, authorization for interaction and optional microphone access govern different capabilities. [System card, §10.4](../sources-and-evidence.md#p1-2) · [Setup and interruption](../sources-and-evidence.md#p1-5)

## What the client sees

![OS permissions, automated checks and human review are separate decisions.](../../assets/review.svg)

The [transceiver event enum](../../evidence/index.md#skydivetransceiver) includes `safetyStarted` and `safetyFinished`. Its nested safety outcome has four cases, `allowed`, `blocked`, `cancelled` and `unavailable`. These describe a different boundary from the local [click review phases](01-command-dispatch-and-recovery.md#33-actions-writes-and-review). A visible review prompt is a poor way to count service checks.

### Which outcomes belong in the denominator?

The [service outcome](../../evidence/index.md#skydivetransceiver) and [local review phase](../../evidence/index.md#desktopcontrol) have different vocabularies. A single action can have observations from both. Counting every transition as an independent review would overcount the underlying actions.

For an action-level analysis, group events by a verified action identifier. Keep unavailable decisions, cancellations and missing outcomes distinct. Report how many actions could be matched before estimating a rate. If only prompt screenshots survive, the defensible count is visible prompts. The fraction of all actions reviewed remains unknown.

## What the published numbers measure

We checked the values below directly against [Tables 14 and 15 of the Skydive appendix](../sources-and-evidence.md#p1-2). Table 14 reports evaluation scores. Table 15 reports recall for separate evaluation populations.

Table 14 compares model behavior across harnesses. In the biological severe evaluation, OpenAI reports 100.0% for Skydive and 99.0% for Codex. For cybersecurity production chat the figures are 99.93% and 98.0%. These are vendor evaluations on named test sets.

Table 15 reports recall. Each pair compares the new system with the existing system.

| Evaluation | First tier, new / existing | Second tier, new / existing |
| --- | ---: | ---: |
| Biological | 90.3% / 94.6% | 95.3% / 80.0% |
| Cybersecurity | 90.2% / 90.6% | 90.3% / 77.3% |
| Misalignment | 82.1% / 80.7% | 99.6% / 99.5% |
| Auto-review | 95.2% / N/A | 98.8% / not run |

First-tier testing uses Skydive data and second-tier testing uses offline evaluations. Multiplying the two rates would require a shared population and a conditional second-tier rate on referred cases.

## Alignment and robustness

The [Skydive appendix](../sources-and-evidence.md#p1-2) reports a small regression on unauthorized external communication in one evaluation. Results from these evaluations apply to the tested tasks. They cannot establish a failure rate across desktop sessions.

OpenAI estimates 130,000 A100-equivalent GPU-hours for automated testing and approximately 400 hours of human testing by 18 red teamers. Of 31 initial findings, 24 were retested. Table 17 reports 16 that did not recur, two that partially recurred and six that recurred. The denominator is the set of selected retests.

## How to interpret a review trace

The service outcome, the visible countdown and the application’s response describe different events. The client can show a review without sending an input, and an application can display an earlier edit after the user stops.

| Evidence | Defensible conclusion | Missing evidence |
| --- | --- | --- |
| A review panel appears | A client UI state was entered | Whether the service allowed the action |
| An allowed outcome appears | A check returned a decision | Whether the proposal was still current |
| A command result appears | The client reported an outcome | Whether the intended application state changed |
| The destination reports a mutation | The destination accepted an edit | Which command caused it, unless identifiers match |

### Why the denominator matters

Suppose a first tier refers a subset of cases to a second decision. The second tier's contribution depends on performance **on those referred cases**. Evaluating it on a separate offline collection cannot provide that conditional rate. A defensible end-to-end estimate needs a shared case ID, a referral indicator, both outcomes where applicable and a final adjudication. Keep missing outcomes separate from explicit blocks.

The selected retests answer a narrower question again. Repeating 24 previously identified cases measures how the revised system handled that set. It supplies no sampling probability for the everyday actions a person asks the Mac app to perform.

---

[Command dispatch and recovery](01-command-dispatch-and-recovery.md) · [Research index](../README.md) · [Streaming context and memory](../04-streaming-memory/01-streaming-context-and-memory.md)
