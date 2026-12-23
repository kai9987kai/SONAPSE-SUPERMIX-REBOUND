# REBOUND r1 controller card

**Purpose.** Study one observation-only intervention for a simulated 13×13 navigation task. The deployment reference remains M0. All changes are opt-in. The two frozen upstream GRUs have different jobs. APEX W4 is a sender on a separate board. The receiver's local and advised branches share the original PICO Core28 weights, with separate histories.

## Interface

In Python construct src.controller.Navigator("C1", 4) for the selected guard. Use reset(packet) once, then step(observation).action once per command. Its default arm C0 is the original candidate. Select M0 explicitly for the reference. The sender provides exactly four bytes, once. A malformed four-byte packet follows the upstream parse fallback. Bad lengths, invalid one-hot values, non-binary resources, nonfinite data and non-factual command prefixes are errors. Wall erasures break the streak. Repeated sensor frames are hypotheses, never a collision certificate. See [the pinned inputs](SOURCES.md) and [protocol](PROTOCOL.md).

## Memory and computation

| Component | Bytes or work | Boundary |
|---|---:|---|
| Guard state | 10 | Seven bytes for 51 exact bits, proposal, matching count, spent flag. No lossy hash or external history. |
| Static rule | 0 parameters | One default threshold and a left-turn computation. No decoder tables. |
| ARM64 r1 | 928 bytes of .text and 16-byte static step frame | Clang 23.1.6, optimized guard object. No heap. |
| x64 r1 | 940 bytes of .text and 104-byte static step frame | Same compiler. Ran under Windows ARM64 emulation. |
| Wasm r1 | 1,320 | Entire stripped standalone module excluding host memory |
| PARALLAX receiver | 388 persistent, 228 scratch, 52 diagnostic output | Measured sizes including two 28-float histories inside the receiver |
| Input | 220 per tick | Caller-owned. Four separate bytes at reset. |
| Core28 | 4,888 packed, 29,024 expanded | The upstream C loader expands once. Verified all weights against Python. No claim of packed inference parity in this adapter. |
| W4 donor | 5,008 packed | Separate once per group. Not part of guard memory. |
| Optional selector | 140 int8 bytes | Five fits × two option scores × 14 features. Same 10-byte state plus payload, transient feature vector and two sums. |

The [native report](reports/native.json) includes sanitizer builds and exact event counts. The [integrated receiver report](reports/bridge.json) covers the optional external library, executed as an x64 DLL under emulation, including save and restore. The [upstream footprint](https://github.com/kai9987kai/SONAPSE-SUPERMIX-PARALLAX/blob/8fa39f85664ad89b6d35033883e03b14a6f0c362/v1/reports/native.json) separately estimates a 480-byte application stack for its original x64 build. Do not add compiler-specific figures across architectures. Caller and runtime stack overhead, logging and simulation are outside the guard. Python storage and timings include interpreter effects, and a 10-byte bytes object alone has interpreter overhead. C and Wasm run no learner. The four-frame choice is a runtime argument. The guard ABI never changes PICO's state layout.

## Optional training

At the first eligible veto, measure rewards for the unchanged candidate, the shadow fallback and the left turn. They have the same reachable command prefix. With only one possible intervention these are the complete continuations. Regress the two gains over continuing on an intercept, active advice, agreement, absence of a translated axis, two time indicators, equal shadow and proposal, original probe, two packet bits at the proposed and shadow exits, two raw wall readings and two resource indicators. Five deterministic cluster resamples train five models, each with two linear outputs. Round to signed bytes at scale 64. Add integer scores and prefer continue on ties. The comparison includes shuffled labels, zeros, agreement alone and a trust veto that acts for inactive advice or a proposed or shadow exit affected by the message. The scorer checks the ensemble on actual replays of every triggered validation case. This is a development comparison. No changes to base checkpoints.

## Intended users and limits

For simulation research, teaching and game AI prototyping. A single veto can redirect a successful trajectory or spend the last chance before a later obstruction. New test distributions are synthetic and conditional on two checkpoints. The mask family, center rule and reliable resource channel are consequential. Source and receiver isolation must be enforced by an application hosting these functions. The API boundary is not a security sandbox. No physical robot, safety, general intelligence or state-of-the-art claim is warranted.
