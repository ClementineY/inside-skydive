[Overview](../README.md) / Build comparison

![Hash each release, resolve descriptors, then compare their member signatures.](../assets/evidence.svg)

# Comparing two Skydive executables from OpenAI’s Mac releases

OpenAI distributed both executables inside ChatGPT for Mac. **This comparison is independent research.** The release dates and download URLs come from the [Mac update feed](https://persistent.oaistatic.com/codex-app-prod/appcast.xml). We calculated the hashes and extracted the Swift records.

The [readable field index](index.md) groups the records by module. The [report](builds.json) contains selected Swift field descriptors, byte offsets for 33 original labels, 13 diagnostics and additional architecture checks per executable, and counts for the full resolved set. No executable or personal session data is redistributed.

| Mac release | Nested build | Executable SHA-256 |
| --- | --- | --- |
| [26.1212.21740](https://persistent.oaistatic.com/codex-app-prod/ChatGPT-darwin-arm64-26.1212.21740.zip) | 1002518 | `c6dfa0abf5501b8c53484a120be7c5f487249180c50e381c9316dc7205dcf172` |
| [26.1212.32238](https://persistent.oaistatic.com/codex-app-prod/ChatGPT-darwin-arm64-26.1212.32238.zip) | 1002552 | `1d88c39b3933e46e785f795099e91bcd0ac0dd39a18489d3a60d681844266493` |

[Worked example](#from-a-type-entry-to-nine-fields) · [Findings](#findings-shared-by-both-builds) · [Build differences](#what-changed-in-the-later-build) · [Reproduction](#reproduce)

## From a type entry to nine fields

Look up `0xe7ecdc` in the [explorer](https://clementiney.github.io/inside-skydive/). The label `SkydiveTransceiver.SkydiveAppEvent.Update` comes from Swift metadata. Here is a second route to that record using the earlier executable.

![Three relative references connect a Swift type entry, nominal descriptor, field descriptor and first member name.](../assets/type-path.svg)

Each relative reference below stores a signed, little-endian 32-bit displacement. Add it to the address of the reference itself. We checked that the file-backed text sections in these builds share a common address bias, so the same arithmetic works on file offsets.

| Read at | Four bytes | Computation | Destination |
| --- | --- | --- | --- |
| Type list slot `0xed7650` | `dc 4f f0 ff` | `0xed7650 − 0xfb024` | Nominal descriptor `0xddc62c` |
| Nominal descriptor + 16 | `a0 26 0a 00` | `0xddc63c + 0xa26a0` | Field descriptor `0xe7ecdc` |
| First member’s name reference | `cc ba 01 00` | `0xe7ecf4 + 0x1bacc` | The string `op` at `0xe9a7c0` |

At field descriptor + 8, the bytes `00 00 0c 00 09 00 00 00` encode a struct, a 12-byte record stride and nine members. Starting 16 bytes into the descriptor, read the name reference at byte 8 of each successive record. The [field index](index.md#skydivetransceiver) gives the resulting list from `op` through `points`. In 1002552 the same nine names occur at field descriptor `0xe8aa08`.

## Reading member types

The [member tables](member-types.md) cover 41 contexts selected for capture, transport, timing and local input. Each executable yields 279 non-null references across these contexts. The reader resolves 266 and preserves the other 13, including the opaque marker on `pixels`. A case with a null type slot is excluded from that denominator. These counts describe this selection alone.

In a Swift `TargetFieldRecord`, the name and type occupy separate relative pointer slots. To find the third member’s type in build 1002518, start at `0xe7ecdc`, add the 16-byte header, two 12-byte strides and four bytes for the flags. The result is `0xe7ed08`. Follow the signed displacement there to `0xe539a6`.

| Record | Build | Type reference offset | Complete bytes including terminator |
| --- | --- | --- | --- |
| Update | 1002518 | `0xe539a6` | `02 c1 66 14 00 53 67 00` |
| FrameTelemetry | 1002518 | `0xe5322e` | `02 39 6e 14 00 00` |
| Update | 1002552 | `0xe5f422` | `02 4d 6d 14 00 53 67 00` |
| FrameTelemetry | 1002552 | `0xe5ecaa` | `02 c5 74 14 00 00` |

Apply the symbolic-reference rules in the Swift ABI mangling specification. Marker `02` indicates an indirect reference. The next four bytes encode a signed displacement from the first byte **after** the marker. Embedded zeros belong to that displacement. For the first row, `0xe539a7 + 0x1466c1 = 0xf9a068`. The second row lands on the same slot. Both later references land on `0xfa6170`. Apple’s `dyld_info -fixups` identifies the Swift Int64 descriptor at each slot. Only the update has the trailing `53 67` (`Sg`) that wraps it in an optional.

The [reader](../tools/member_types.py) records the [raw bytes, marker offsets and fixups](member-types.json). It follows direct references and rebases to local descriptors and demangles imported symbols with `xcrun swift-demangle`. For a limited set of composite types it demangles the outer shape using standard integer substitutions, then restores the resolved argument names. Two recurring substitutions, the scroll tuple and stream continuation, have explicit expansions. These are interpretations of the encoded types. The parser does not handle arbitrary Swift substitutions or prove a wire encoding.

The [offline checker](../tools/member_catalog.py) recalculates marker targets from the retained bytes, compares local destinations with the separate nominal inventory where available, and checks three pairs of references across modules. It also recomputes the destination of each type slot from the four saved displacement bytes. Reproduction from the archives checks that those bytes came from the pinned executables.

On macOS with Python 3.9 or newer and Apple’s command line tools, use the two ZIPs listed above in release order.

```sh
python3 -B tools/member_types.py old.zip new.zip > local-members.json
cmp evidence/member-types.json local-members.json
python3 -B tools/member_catalog.py > local-members.md
cmp evidence/member-types.md local-members.md
```

## Cross-checking the selected records

The [main reader](../tools/fields.py) starts at `__swift5_fieldmd` and follows type references. The [second reader](../tools/crosscheck_types.py) obtains section bounds from Apple’s `otool -l`, starts at `__swift5_types` and follows nominal descriptors back to their fields. It uses the published field offsets to select the records to compare.

| Build | Selected | Direct type slots | Additional matches in Swift constants | Ordered member names checked |
| --- | ---: | ---: | ---: | ---: |
| 1002518 | 98 | 97 | 1 | 743 |
| 1002552 | 100 | 99 | 1 | 756 |

The direct list missed `Skydive.VirtualInputRouter.InputScope` in both builds. Scanning aligned nominal descriptor candidates in `__constg_swiftt` located it at `0xdce9dc` and `0xdda3d4`. Both point to the same five member names in order. In the [cross-check output](type-crosscheck.json), a null `type_slot` marks this distinction.

This checks the selected short names and ordered members at the reported offsets. Both readers share assumptions about Swift record layout. The second path does not independently establish the parent chain, exhaustiveness of the inventory or runtime call order.

## Findings shared by both builds

![Observed artifacts, interpretations and open questions.](../assets/audit.svg)

The two arm64 executables show which declarations and labels shipped. They cannot tell us which code ran during a session or how quickly an action reached an application.

| Observation | Where to check | What remains unknown |
| --- | --- | --- |
| The command enum has 33 cases. Local actions have 19 cases and seven categories. | [Command names](../research/03-execution-and-review/01-command-dispatch-and-recovery.md#31-the-33-command-kinds) and [DesktopControl](index.md#desktopcontrol) | How many local operations each command triggers in a session |
| An update can carry incremental text and ink. | [Update and Operation](index.md#skydivetransceiver) and [LiveTyping](index.md#other) | Whether the destination received a partial edit before cancellation |
| Actions and writes have distinct representations. | [AppEventQueues.Action and Write](index.md#skydive) | Whether a state write can delay dispatch |
| Click pacing has three phases. The service outcome has four cases. | [ClickPacing.Phase](index.md#desktopcontrol) and [SafetyOutcome](index.md#skydivetransceiver) | How a particular service decision affected a local click |
| The client distinguishes pointer, keyboard and click interruptions. | [UserInputInterruption.Activity](index.md#skydive) | Which recovery path ran |
| Six WebRTC settings appear in one string at `0xecd220` and `0xed9140`. | [Six settings in one literal](../research/02-capture-and-inference/01-screen-capture-and-webrtc.md#six-settings-in-one-literal) | Whether those settings were used on a live connection |
| Frame metadata includes an SEI field. | [ExternalScreenFrame](index.md#skydivetransceiver) and [FrameMetadata](index.md#other) | Number, layout and frequency of supplemental records in the video stream |
| Inspection state and frame token totals are represented separately. | [Inspection](index.md#skydive) and [FrameTelemetry](index.md#skydivetransceiver) | Tile ceilings, token budgets, server cache capacity and selection policy |
| Checkpoints name a revision and last update ID. Storage includes sealed and ciphertext columns. | [TaskStateCheckpoint](index.md#skydivetransceiver) and [SQL declarations](index.md#sqlite-declarations) | Which party controls the keys or how a particular session resumed |

## What changed in the later build?

| Count | 1002518 | 1002552 |
| --- | ---: | ---: |
| Resolved descriptors | 1,829 | 1,838 |
| Shared signatures, counting duplicates | 1,819 | 1,819 |
| Unmatched signatures | 10 | 19 |
| Selected for the architecture report | 98 | 100 |

All 98 selected earlier records recur with the same resolved context, descriptor kind and ordered member names. The two additional selections are `Skydive.ContextWindowHistory` and `Skydive.OnboardingDockLayout`. The history record tracks current, previous and pending-reset state. Its appearance in the client cannot date a change to the service. The subset was chosen after inspection. It is useful for checking individual claims and unsuitable for estimating overall stability. Dependencies compiled into the executable can contribute records.

## Archive provenance

Each ZIP contains `ChatGPT.app/Contents/Resources/Skydive.app/Contents/MacOS/Skydive`. Both nested apps identify as `com.openai.sky.dive`. The table above hashes that executable alone. The table below hashes the complete download.

| Feed date (UTC) | Host build | ZIP SHA-256 |
| --- | ---: | --- |
| 14 Dec 2026 | 41015 | `ffde48e78773064dd022d03b3e2403a935cad306ffc6437ca4a39e9385e28103` |
| 15 Dec 2026 | 41890 | `54780ce75b1cd2ed86891b67bcb59ca0351122580beea4dc45ab193c3c5fd6c8` |

We reproduced the report from both release archives. The installed copy of build 1002552 also matched the newer archive's executable digest. The feed changes as new versions ship.

## Inspect the complete inventory

[Open the explorer in your browser](https://clementiney.github.io/inside-skydive/) or download the raw [explorer HTML](explorer.html) for offline use. From a Mac checkout, run `open evidence/explorer.html`. Search for `0xe7ee64` to locate the earlier build’s command enum and compare its members and file position with the later build.

In the full inventory, a signature consists of a short type name and its ordered member names. Each occurrence counts separately. The matcher prefers identical contexts and kinds when several records share a signature. Ambiguous pairs can remain. A type with one renamed field can appear in both **Earlier only** and **Later only**, so these counts cannot establish how many features shipped.

## Reproduce

Save the linked releases as `old.zip` and `new.zip`. From the repository root, use Python 3.9 or later. The readers use the standard library and never launch the inspected programs.

For a single check, run `python3 -B tools/check_releases.py old.zip new.zip`. The [checker](../tools/check_releases.py) verifies each archive before reading the nested executable. It checks both digests, the first occurrence of each literal and byte equality for the regenerated report and explorer. It leaves the tracked files untouched.

On macOS with the command line tools installed, reproduce the type-list cross-check separately. The checker writes the verified executable to a temporary directory for `otool` to inspect. It never launches the app.

```sh
python3 -B tools/crosscheck_types.py old.zip new.zip > local-types.json
cmp evidence/type-crosscheck.json local-types.json
```

To inspect individual stages, run

```sh
python3 tools/compare.py old.zip new.zip > local.json
diff -u evidence/builds.json local.json
python3 tools/package_report.py old.zip new.zip
python3 tools/catalog.py | diff -u evidence/index.md -
python3 tools/explorer.py old.zip new.zip > local.html
cmp evidence/explorer.html local.html
python3 tools/verify.py
```

The first command also accepts an uncompressed executable in either position. To inspect every resolved descriptor in one release, run `python3 tools/fields.py old.zip`. Check the hashes before interpreting differences. All hexadecimal offsets refer to file bytes in the nested executable, starting at zero.

## What was counted

The [field reader](../tools/fields.py) walks the Mach-O load commands and locates the Swift field metadata, type references and reflection strings. It follows direct symbolic references to nominal type descriptors, reads the type name and resolves field names in declaration order. It only handles the thin arm64 layout checked here. It skips unsupported references. Enum cases can appear alongside ordinary stored-property names in the inventory.

To identify nested types, the reader follows direct context parents until it reaches a module, an unsupported context or an indirect reference. This distinguishes the command enum from unrelated types also named `Kind`. The index leaves partial names short. It reports the Swift field descriptor kind separately, so an enum case cannot silently become a stored property in the discussion.

The SQL inventory parses named column declarations in the embedded task-store schema beginning with the singleton state table. It omits constraints, indexes and triggers. The nine tables describe this block only. A separate reservation declaration appears outside it. The reader never opens a user database.

The [comparison](../tools/compare.py) uses a multiset of unqualified type names and ordered field names. Offsets can move without changing a signature. Multiplicity matters when two records share a name. The reader does not reconstruct module-qualified identities, property types or method bodies.

The [package reader](../tools/package_report.py) separately checks linked frameworks and printable labels in ZIPs. The JSON report records the first byte match for each search string. A substring can occur inside a longer literal. Neither a literal nor a descriptor establishes that a path ran during a session.

[Research guide](../research/README.md) · [Contents](../README.md) · [Primary sources](../research/sources-and-evidence.md#primary-sources) · [Validation](../research/06-validation/README.md)
