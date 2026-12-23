# Engineering record

## What changed

| Layer | Kept from prior studies | New in this experiment |
| --- | --- | --- |
| Task | APEX sender, PICO observation format and PARALLAX simulator | Four disjoint sender size partitions, four-line edits and seven new receiver layout families |
| Controller | Original M0/C0, C1, M1, C2, MX and CX | Four-pickup counter, a bank of recent junctions and their exit histories, CL/ML and fixed-left CF/MF |
| Controls | Single reset packet, same 60 moves, original meter and probe costs | One irreversible spent bit shared across repeat, alternating and late interventions |
| Evidence | Atomic shard convention, original physical reconstruction, cluster bootstrap and sparse bounds | Independent time-stamped reconstruction of junctions, four-way branch audit, selection cross-check and visibility diagnostics |
| Runtime | Unchanged upstream ABI, C99 canonical decoder and earlier guard | Separate 32-byte state, C99 transition and adapter, standalone Wasm and offline viewer |

The selected rule keeps three complete wall templates. The tested core variants trade 16 outer bits for three extra records. A key is a raw sensor pattern. Even a full match can refer to another cell. The controller can try a corrupted exit, or depart a route that would already have won. The receiver never sees the diagnostic labels used to classify these situations.

## Bit layout

| Bytes | Contents |
| --- | --- |
| 0–18 | Unmodified [cycle state](../cycle/guard.py). Byte 8 holds the identical-run count, 9 the shared budget and 18 the alternating suffix. |
| 19 | Low three bits count pickup flags and saturate at five. Bits 3–5 are the grid ID from 1 to 4. Bit 6 marks fixed-left. Bit 7 is zero. |
| 20–31 | Three little-endian 32-bit records for the selected rule or six 16-bit records for the core settings. Most recent distinct junction first. |

Each low 25-bit wall key is row-major with the northwest sample at bit zero. Core keys take positions 6–8, 11–13 and 16–18. The high seven bits are a partial permutation index. Values 1–4 encode one direction, 5–16 two, 17–40 three, 41–64 four, in lexicographic order within a length. Zero marks an empty word. Move the issued direction to the most recent end of the list. An empty snapshot is 32 zero bytes. Missing walls clear both windows and the bank. A blank key at an apparently clear junction is distinguishable from a vacant record.

## Resource measurements

This run used one Snapdragon X Plus laptop, eight cores, nominal 16 GB RAM, Windows 11 ARM64 build 28120. CPython 3.12.10 was the x64 build running under Windows emulation with NumPy 2.3.5. Set OpenBLAS, OpenMP and MKL to one thread per process. Independent CPU workers handled assigned batches. No gradient training, GPU, cloud worker, second machine or real robot was used. Devices in this study are simulated sensor-mask pairs. [The preflight](reports/history.json) includes power state, memory and free space.

| Item | Size or latency | Scope |
| --- | ---: | --- |
| Serialized guard | 32 B | All guard history and counters, including the previous 19 bytes |
| Python bytes object | 65 B | Snapshot with CPython object header |
| Python static order data | 6,992 B | Shallow sizes of index tuple, 65 tuple entries and lookup dictionary combined. Shared small integers, code and interpreter excluded. |
| Original C receiver | 388 B | 420 B with late guard. Separate 228 B scratch and 52 B output, see [original card](../MODEL_CARD.md) |
| PICO Core28 | 4,888 B packed, 29,024 B expanded | Same checkpoint loaded once by the integrated native and Wasm adapters. The W4 sender is separate. |
| ARM64 text | 3,156 B late, 240 B adapter | In addition to shared 1,356 B cycle and 928 B original guard code. Late object has 112 B read-only data, including a 65-byte ordering table. |
| ARM64 stack | 160 B late step, 64 B adapter, 80 B validation | Individual optimized static stack frames, excluding callees. No measured stack high-water claim. |
| x64 text | 4,079 B late, 311 B adapter | Late object has 136 B read-only data. x64 step has 408 B static frame. |
| Standalone Wasm | 4,075 B file | One fixed 65,536 B linear-memory page. No controller, model or imports. |
| Full CL step | 698.53 μs p95 | Five historical tapes, one warm pass then four timed passes, 1,088 calls |
| Guard transition | 82.53 μs p95 | Same CL frames with existing proposals. CX p95 was 641.50 μs, C0 was 600.04 μs. |

See [the timing receipt](reports/timing.json) and [compiler output](reports/conformance-smoke.json). The application snapshot budget excludes the shared base model and controller, interpreter, evaluator, viewer, command archives and temporary buffers. These resource categories are independent. Neither the object file sizes nor the short timing study are device-wide guarantees.

## Recovery from a power interruption

During the original runs the laptop went onto battery. The workers stopped at batch boundaries. Each worker checked mains power before starting a new batch. Four in-flight test batches finished just after disconnection, confirmation 311–312 and repeat 321–322, all zero-based. Their end-of-batch power flags are false. Development replay batch 71 also finished on battery. We retained all five and verified their digests. A [checkpoint receipt](reports/pause.json) taken before resuming records the hashes of the ordered prefixes of 313 confirmation markers, 323 repeat markers and 72 development replay stream digests. All corresponding compressed files passed their digest checks. No invalid group had been recorded. The [kit verifier](verify.py) checks those prefixes against the final two seals and the [development streams](reports/development-streams.json). The combined development stream digest must also equal the final replay digest. This checks continuation on the original machine. The power interruption changed no assignments or acceptance criteria.

## What the checks establish

* The two earlier studies and both archives were verified before work. Historical replay checks pre-existing fixtures including 2851, 259, 410, 3931 and 43. All inputs and imported weights remain external and pinned.
* [Python tests](tests/) cover reset isolation, blank and partial observations, timing, shared budget, direction permutations, paired controls, corrupted caches, independent decision reconstruction, sampling, ties, sparse confidence bounds and exact branch prefixes.
* A [second allocation](reports/regeneration.json) started with a fresh cache and the frozen seeds. It regenerated the list of 11,296 new masks, the four compressed rosters for 65,600 new layouts and the split index. All six files matched byte for byte. This checks reproducibility on the same laptop. Separate [device](reports/devices.json) and [layout](reports/layouts.json) audits check separation.
* [A local reassembly exercise](reports/collection.json) split the 96 development batches into two sets of 48. Both merge orders reconstructed the same seal. Missing and duplicate batches were rejected. This tests the combining tool on one machine.
* [Strict Clang 23.1.6 builds](conformance.py) use C99, warnings as errors, extra conversion and shadow warnings for new units and no floating-point contraction. Native ARM64 and emulated x64 include separate undefined-behavior and bounds trap builds. Node 24.13.1 ARM64 executes integrated Wasm. No Windows AddressSanitizer coverage is claimed.
* The [smoke receipt](reports/conformance-smoke.json) covers 67,710 synthetic transitions including 360 invalid inputs, plus 32,094 commands from 784 factual new-arm episodes. Every integrated native decision is repeated from a copied base and restored guard with fresh scratch. The check compares output and full native continuation state. Cross-language comparisons use commands, selected diagnostics and exact guard bytes. No bitwise identity claim is made for hidden floats across engines.
* [Full checks](reports/conformance.json) use the same source hashes and checkpoints. [Standalone tests](reports/standalone.json) also verify all serialized decisions for the four late arms on the locked panels. The [offline studio](studio/index.html) is a curated case library including every search turn, with the original 60-move cap. The [case audit](studio/audit.py) replays each displayed test guard using stored proposals and independently reconstructed observations. It verifies every displayed guard snapshot, action and reason. The [supplementary reach analysis](coverage.py) counts nested conditions along the unmodified CX and MX paths. This descriptive analysis was added after the lock, before reading test outcomes. It has no role in the gates. The private live version reruns the receiver from sensor bytes. Live map edits reuse the original sender packet. They never affect study results.

## Coverage and limits

The 30 original, 55 cycle and 37 late-search tests all passed. The [reproduction guide](REPRODUCE.md) gives the commands for all three suites. The second deployment used the frozen receivers. It matched every canonical batch row byte for byte. A separate physical checker reconstructed the sensor, movement, charge and outcome records from the issued commands.

| Panel and replay | Batches | Receiver episodes | Commands |
| --- | ---: | ---: | ---: |
| [Smoke](reports/smoke-replay.json) | 1 | 1,127 | 46,200 |
| [Development](reports/development-replay.json) | 96 | 83,168 | 3,717,364 |
| [Confirmation](reports/confirm-replay.json) | 464 | 199,232 | 9,246,199 |
| [Internal repeat](reports/repeat-replay.json) | 464 | 199,232 | 8,730,292 |
| Total | 1,025 | 482,759 | 21,740,055 |

The two locked panels account for 398,464 episodes and 17,976,491 commands. All 928 test batches sealed with zero invalid groups. Across these panels each of the five integrated builds and the standalone guard matched the recorded decisions on 144,896 episodes and 6,529,043 commands from CL, CF, ML and MF. These include 8,808 substitutions by all three triggers. The two fixed-left controls share their late opportunities with CL and ML, so the four-way follow-up counts each receiver's opportunity only once.

The largest p95 among all 11 Python receiver arms was 707.605 μs for C1 on the fixture tapes. The largest individual worker peak across the two test deployments and their replays was 61.91 MiB. Both were below the registered limits of 5 ms and 512 MiB. The [budget tables](reports/RESULTS.md) show per-arm maxima and charged totals. All engineering checks passed. The [decision review](reports/review.json) independently verified the paired counts and 5,972 continuations. Recomputing the empirical bootstrap distribution by convolution left all 32 registered decisions unchanged. The statistical criteria failed on both panels.

## Offline lab audit

Chrome 159.0.8154.110 ran the [recording and private live checks](reports/browser.json) with networking disabled. Both editions covered the same 821 cases, 480,042 commands, 1,493 late turns from the two test panels, 11 conditions, all five worked links and 12 viewport widths. The lab starts on the first structured confirmation CL opportunity in roster order. Outcomes did not determine the starting example. The case library is intentionally enriched with interventions. It cannot estimate prevalence.

The [independent case audit](reports/recorded-cases.json) includes 369 confirmation and 444 repeat cases. Across the 11 policies it reconstructed 201,360 and 274,074 guard decisions, matching the displayed commands, reasons and serialized states. Seven historical and one development case add 4,608 commands to the browser totals. The model-free [Chrome guard check](reports/browser-portable.json) also covers 67,710 reference transitions, including 360 invalid inputs.

The first full browser test encountered a restriction on evaluating the test harness's polling expression. The test now waits for the visible verification status with the original browser policy intact. Separate checks reject altered snapshots and injected future data. To keep decisions visible at phone widths the lab formats wide tables as labeled rows. Browser checks verify that the event, results and gate rows fit at eight compact sizes.
