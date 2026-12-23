# Implementation and checks

The [verdict](VERDICT.md) uses paired mission outcomes. The checks here ask whether the implementations and evidence agree. All work took place on one Windows laptop.

## Reused and added

| Area | Inherited from the [parent project](../MODEL_CARD.md) | Cycle study |
|---|---|---|
| Agent | Frozen APEX W4 sender, four-byte allowance, Core28 cooperative receiver, mapper, evidence updates, sensor decoding and charge meter | [Adapter](policy.py) commits the actual issued command once. A shared spent bit prevents another intervention. |
| Recovery | RC1 identical-window timing, shadow mapper and fixed left controls | [19-byte transition](guard.py), either-trigger and alternating-only versions for both controllers |
| Environment | Sensor, exogenous event logic, physical transition, reward, deadline and success test | [Fresh receiver layouts](boards.py), [cohorts](population.py) and [independent separation checks](audit.py) |
| Analysis | Independent physics, paired device resampling, rare-sign bound | [Direct four-frame scan](independent.py), [timing and interaction score](score.py), [second calculation](review.py) and [matched turn comparison](reports/matched-turns.csv) |
| Post-score diagnostics | One ordinary command followed by the original continuation | [Four exits](directions.py), [shortest feasible route](diagnostic.py) and [last target visibility](last_item.py) |
| Deployment | Unmodified upstream model, original RC1 C99 decoder and existing receiver ABI | [Opt-in C99 state](native/cycle.h), [integrated adapter](native/receiver.c), [separate model-free WebAssembly module](native/README.md) and [offline lab](studio/index.html) |

All nine arms started from the same assignments. The agent receives only 55 float32 values at a decision. The extra trigger uses a complete patch and the proposal. The guard cannot observe true location, actual motion, collisions, future pickups, remaining distance or future events. The [assignment](PROTOCOL.md) and [committed identifiers](configs/freeze.json) define the interface.

## Timing and footprint

The host was a Snapdragon X Plus with eight cores at 3.30 GHz, nominal 16 GB RAM, Windows 11 ARM64 build 28120. Benchmarks ran on x64 Python 3.12.10 under Windows emulation with NumPy 2.3.5 and one numerical library thread per process. The initial confirmation run used up to four CPU workers, then three for the rest of the deployment runs and replays. No accelerator or remote training was used.

| Component | Measurement | Interpretation |
|---|---:|---|
| Guard | 19 bytes | Two exact packed observation and proposal pairs, two counters and one shared flag. No hash, heap or external history is required. |
| RC1 guard | 10 bytes | The old state is replaced, for an increase of nine bytes. |
| Python state object | 52 bytes | Measured bytes object including Python object overhead. The 32-byte target applies to serialized persistent state. |
| Original receiver | 388 bytes of state, 228 scratch, 52 output | Inherited C sizes. The opt-in guard brings persistent application state to 407 bytes per receiver, excluding shared model and runtime. |
| Observation | 220 bytes | Caller-owned input. One four-byte packet at reset. |
| Core28 | 4,888 bytes packed, 29,024 expanded | The C loader expands the same checkpoint once. No packed inference claim. W4 uses a separate 5,008-byte packed sender. |
| ARM64 code | 1,356 bytes guard, 216 adapter, 928 shared RC1 | Optimized object text sections. Static step frames are 64, 64 and 16 bytes respectively. |
| x64 code | 1,281 bytes guard, 281 adapter, 940 shared RC1 | Optimized object text sections. Each corresponding step frame is 104 bytes. |
| Standalone WebAssembly | 1,867 bytes | Both guard C files, no imports. One fixed 64 KiB linear memory page per wrapper instance, including the 4 KiB stack reservation. |
| Integrated WebAssembly | 10,756 bytes | Separate private receiver code. The upstream checkpoint is loaded independently. |

Static frames describe individual functions. They do not measure end-to-end call-stack high water. Interpreter overhead, simulator state, display tapes, source weights and working space fall outside the serialized guard size. See [target metadata](reports/conformance.json), [standalone metadata](reports/standalone.json) and [inherited sizes](../MODEL_CARD.md).

The [pre-run timing check](reports/timing.json) used five historical fixtures, one warm pass and four timed passes. The guard alone had a 51.425 microsecond p95. The full CX receiver had a 589 microsecond p95 over 1,044 decisions, compared with 576.48 for C2 and 523.94 for C0. This is a local measurement on short tapes. It cannot predict worst-case latency on another device. [Results](reports/RESULTS.md) report the distribution for all arms and peak working sets of deployment and replay workers.

## Chain of evidence

The regression run passed 30 parent tests and 55 cycle tests. The setup check verified all 8,867 pinned PARALLAX payload files and 106 imported files. Both prospective locks and the original RC1 ZIP checked out. A second pass regenerated the device and layout audit files exactly. The parent branch and the upstream working tree stayed unchanged.

| All nine arms, including the control conditions | Confirmation | Internal repeat |
|---|---:|---:|
| Receiver episodes | 163,008 | 163,008 |
| Receiver commands | 7,091,991 | 7,321,851 |
| Paid substitutions across all arms | 2,404 | 3,231 |
| Maximum substitutions in an episode | 1 | 1 |
| Maximum commands in an episode | 60 | 60 |
| Maximum probes in an episode | 2 | 2 |
| Maximum neural calls in a decision | 2 | 2 |

The [standalone replay](reports/standalone.json) passed on the four new arms across 144,896 episodes, 6,407,247 decisions and 2,450 paid turns. It received the recorded observations and original proposals. It verified the command, event and all 19 state bytes after each step. These totals include both alternating and identical triggers. The narrower [matched turn table](reports/matched-turns.csv) covers only primary alternating-first opportunities, one row per assignment.

| Stage | Record and scope |
|---|---|
| Prospective lock | Source `4e9b9c1` and lock `3fd3b91` follow the original `ef9947c` release. The lock covers the protocol, all new rosters, scoring rules, production inputs, timing and smoke results. |
| Historical and smoke | The original [source check](../SOURCES.md) covers inherited history. Three historical cases remain in the new viewer. The separate smoke assignment used 32 groups and 441 receiver episodes. The [replay](reports/smoke-replay.json) covered 16,973 receiver commands. These examples contribute no scored missions. |
| New outcomes | [Confirmation](reports/runs/confirm/seal.json) at `23c0629` and [repeat](reports/runs/repeat/seal.json) at `e45310c` each contain 464 batches of 32 groups. Both were sealed before scoring at `59350c2`. |
| Independent physical check | All 326,016 episodes were checked against reconstructed sensor bytes, movement, blocked commands, resource histories, completion, packet allocation, inference and probe caps. Literal windows on each original trajectory locate the first allowed change. With no change the original trace must match. A changed trajectory must match the applicable single-trigger control. |
| State logic | The [canonical history audit](reports/automaton.json) covered 70,664 either-trigger and 77,384 alternating-only transitions through depth 60. It relies on equality of the decoded patches. It does not enumerate arbitrary floating point bit patterns. |
| Full replay | Regenerate sender and all nine receiver paths. Compare complete canonical rows before accepting a batch. The [confirmation](reports/confirm-replay.json) and [repeat](reports/repeat-replay.json) receipts separately bind the serialized frames of the four new arms. |
| Native and browser | Clang and LLD 23.1.6, native ARM64, emulated x64, both architectures with undefined-behavior and bounds traps, and ARM64 Node 24.13.1 WebAssembly. Compare commands, reasons, call and probe records, and guard state. Each native step is repeated from a cloned receiver and restored guard. The [portable browser test](reports/browser-portable.json) covers the separate standalone API. The [two browser editions](reports/browser.json) exercise 91 selected cases and 12 widths per edition. |
| Independent review | The [review](reports/review.json) reconstructs pair counts, device totals, decision bounds and all 492 post-score continuations. Its integer-support convolution checks sensitivity to resampling noise. The frozen Monte Carlo procedure determines the decision. |

The lab checks all 123 alternating-first events in CX and MX across both panels and all conditions. It includes all nine arms for each displayed task. The Chrome check covers recorded and live decisions, stepping, playback, case filters, switching controllers, evaluator overlays, snapshots, tamper rejection, keyboard controls and layout widths from 320 to 1,440 pixels. Edits in the live version are unscored demonstrations. No external user study took place.

## Failures, interruptions and limits

* The proposed two-line 5+3 edit yielded just 64 usable pairs after 60,000 outcome-free draws. Three-line designs were committed before either outcome panel. The [freshness checks](reports/layouts.json) cover the inventoried sources and geometric tolerances in the protocol. They cannot establish uniqueness against an unknown external collection.
* The runner checks for mains power and a 600 MB disk reserve before launching a batch. Four confirmation workers finished batches 72–75 with less free space than that reserve. The run paused after 76 batches. After space was available it resumed with three workers. On repeat, batches 438–440 finished after the mains supply disconnected. The [first 441 markers](reports/resume-prefix.json) were fingerprinted before resuming on mains power. No failed mission was redrawn or dropped.
* The original cold multiprocess physics pass could not serialize a nested Python dictionary factory. Both panels had already been sealed. Each recorded score used the unchanged serial reader. A [separate utility](recheck.py) now writes the same blocks in parallel and returns only integers between processes. On empty caches it reproduced both physical reports and both scores byte for byte.
* The [two-part file assembly](reports/collection.json) recreated the confirmation seal using disjoint local directories on one laptop. The second cohort is an internal repeat. Emulation, reruns and alternate implementations do not establish independent replication on other hardware.
* No parameters were trained, released or changed. No public repository, remote upload, reference change or upstream merge was made. Rebuilding the integrated controller requires the original [pinned assets](../SOURCES.md). The recorded kit, standalone guard and offline recount can all be used without them.

[Commands for reproduction](REPRODUCE.md) · [Raw data dictionary](DATA.md) · [Distribution boundary](DISTRIBUTION.md)
