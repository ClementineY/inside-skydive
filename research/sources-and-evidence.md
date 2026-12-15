[Inside Skydive](../README.md) / [Research](README.md)

# Sources

![Product reports, executable evidence and research papers answer different questions.](../assets/sources.svg)

[Primary Sources](#primary-sources) · [Research Papers](#research-papers) · [Technical Standards](#technical-standards)

## Primary Sources

The [two Mac releases](../evidence/README.md#archive-provenance) provide the executable evidence. OpenAI’s publications describe product behavior, benchmarks and evaluation results.

<a id="p1-1"></a>
**P1-1 · OpenAI — Meet Skydive**  [openai.com](https://openai.com/index/meet-skydive/)

Cue response, task duration and observation during execution · [01.01](01-performance/01-response-time-and-task-speed.md) · [02.01](02-capture-and-inference/01-screen-capture-and-webrtc.md) · [02.02](02-capture-and-inference/02-frame-selection-and-inference.md) · [04.01](04-streaming-memory/01-streaming-context-and-memory.md)

<a id="p1-2"></a>
**P1-2 · OpenAI Deployment Safety Hub — Addendum to GPT-6 Astra System Card: GPT-6.1 Terra (Appendix 10: Skydive)**  [deploymentsafety.openai.com](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)

Evaluation populations and selected retests · [03.02](03-execution-and-review/02-permissions-review-and-evaluation.md)

<a id="p1-4"></a>
**P1-4 · OpenAI — Introducing GPT-6.1 Terra**  [openai.com](https://openai.com/index/introducing-gpt-6-1-terra/)

Model benchmarks and historical pricing · [01.01](01-performance/01-response-time-and-task-speed.md)

<a id="p1-5"></a>
**P1-5 · OpenAI Help Center — Using Skydive on your Mac**  [help.openai.com](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac)

Permissions, usage and interruption · [01.01](01-performance/01-response-time-and-task-speed.md) · [03.02](03-execution-and-review/02-permissions-review-and-evaluation.md)

<a id="p1-6"></a>
**P1-6 · OpenAI — OpenAI acquires Software Applications Incorporated, maker of Sky**  [openai.com](https://openai.com/index/openai-acquires-software-applications-incorporated/)

Sky acquisition and product history · [01.01](01-performance/01-response-time-and-task-speed.md)

## Research Papers

These papers inform the comparisons and proposed tests. The Mac builds do not identify the model running on the service.

<a id="p2-1"></a>
**P2-1 · Alexandre Défossez et al. — Moshi: a speech-text foundation model for real-time dialogue**  [arXiv](https://arxiv.org/abs/2410.00037)

Overlapping audio streams and the optional codec input · [04.01](04-streaming-memory/01-streaming-context-and-memory.md) · [06](06-validation/README.md)

<a id="p2-4"></a>
**P2-4 · Haoyang Zhang et al. — DuplexSLA: A Full-Duplex Spoken Language Model with Synchronized Speech, Language, and Action**  [arXiv](https://arxiv.org/abs/2605.20755)

Aligning speech with the first eligible action · [04.01](04-streaming-memory/01-streaming-context-and-memory.md)

<a id="p2-10"></a>
**P2-10 · Qianhui Wu et al. — GUI-Actor: Coordinate-Free Visual Grounding for GUI Agents**  [arXiv](https://arxiv.org/abs/2506.03143)

Locating a target region before dispatch · [04.01](04-streaming-memory/01-streaming-context-and-memory.md)

<a id="p2-13"></a>
**P2-13 · Tianbao Xie et al. — OSWorld: Benchmarking Multimodal Agents for Open-Ended Tasks in Real Computer Environments**  [arXiv](https://arxiv.org/abs/2404.07972)

Checking an application outcome independently of click location · [04.01](04-streaming-memory/01-streaming-context-and-memory.md)

<a id="p2-16"></a>
**P2-16 · Yaniv Leviathan et al. — Fast Inference from Transformers via Speculative Decoding**  [arXiv](https://arxiv.org/abs/2211.17192)

Separating draft acceptance from output length · [Larger model studies](../experiments/vision-language-models.md)

<a id="p2-25"></a>
**P2-25 · Songlin Yang et al. — Gated Delta Networks: Improving Mamba2 with Delta Rule**  [arXiv](https://arxiv.org/abs/2412.06464)

Preserving recurrent state during incremental inference · [Larger model studies](../experiments/vision-language-models.md)

<a id="p2-27"></a>
**P2-27 · Peng Wang et al. — Qwen2-VL: Enhancing Vision-Language Model's Perception of the World at Any Resolution**  [arXiv](https://arxiv.org/abs/2409.12191)

Recording visual sequence length as input resolution changes · [Larger model studies](../experiments/vision-language-models.md)

## Technical Standards

<a id="p2-20"></a>
**P2-20 · Chromium / WebRTC — Official Field Trials Registry (`field_trials.py`)**  [webrtc.googlesource.com](https://webrtc.googlesource.com/src/+/refs/heads/main/experiments/field_trials.py)

Cross-checking trial names in the compiled string · [02.01](02-capture-and-inference/01-screen-capture-and-webrtc.md)

<a id="p2-21"></a>
**P2-21 · IETF RFC 8825 — Overview: Real-Time Protocols for Browser-Based Applications**  [datatracker.ietf.org](https://datatracker.ietf.org/doc/html/rfc8825)

Distinguishing transport setup from media delivery · [02.01](02-capture-and-inference/01-screen-capture-and-webrtc.md)

<a id="p2-22"></a>
**P2-22 · IETF RFC 6184 — RTP Payload Format for H.264 Video**  [datatracker.ietf.org](https://datatracker.ietf.org/doc/html/rfc6184)

Distinguishing RTP packetization from the example byte stream · [05.02](05-reference-design/02-frame-metadata-and-session-resume.md)

<a id="p2-24"></a>
**P2-24 · Apple — ScreenCaptureKit**  [Apple Developer](https://developer.apple.com/documentation/screencapturekit)

Interpreting a linked capture framework · [02.01](02-capture-and-inference/01-screen-capture-and-webrtc.md)

[Research index](README.md) · [Mac findings](../evidence/README.md#findings-shared-by-both-builds)
