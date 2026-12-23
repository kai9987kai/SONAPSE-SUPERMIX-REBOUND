# Source and evidence register

All references below are repositories under [kai9987kai](https://github.com/kai9987kai). The runnable dependency is the detached PARALLAX checkout outside this repository. The project adds no license to that code or to its components. No upstream model or implementation is bundled.

| Repository and inspected commit | Use in this study | Terms observed |
|---|---|---|
| [PARALLAX](https://github.com/kai9987kai/SONAPSE-SUPERMIX-PARALLAX/tree/8fa39f85664ad89b6d35033883e03b14a6f0c362) `8fa39f85664ad89b6d35033883e03b14a6f0c362` | Imports v1 paired controller, mapper, estimator, donor deployment, world, events, smoke and receipt readers. Consulted protocol, tests, verdict, negative results, manifest and native costs. | No blanket license found. Retain [component notices](https://github.com/kai9987kai/SONAPSE-SUPERMIX-PARALLAX/blob/8fa39f85664ad89b6d35033883e03b14a6f0c362/v1/UPSTREAM_NOTICES.md). Obtain permission for redistribution. |
| [APEX](https://github.com/kai9987kai/SONAPSE-SUPERMIX-APEX/tree/9c710e9fd63c5dfece9331b2651b203eb7893839) `9c710e9fd63c5dfece9331b2651b203eb7893839` | Through PARALLAX pilot, W4 courier, world, visit memory. The v1 comparison subset at `0f060aeb849634c0ef043ccdabadcdb814e0911c` does not supply the donor. | MIT, pilot/apex/LICENSE |
| [PICO ASCENT](https://github.com/kai9987kai/SONAPSE-PICO-ASCENT/tree/81e0e51669c0667c80bf7016ff7dccf004269fb9) `81e0e51669c0667c80bf7016ff7dccf004269fb9` | Pilot GridWorld, Core28, GRU. ASCENT c548 only in upstream smoke. | MIT, pilot/ascent/LICENSE |
| [AXIOM](https://github.com/kai9987kai/SONAPSE-AXIOM/tree/1817dd936a937b3bb4e17b45033b10b26e7ee896) `1817dd936a937b3bb4e17b45033b10b26e7ee896` | Loop source, proof, recorded commands and CPU check, observability and bit-budget protocols. Conceptual influence only. | MIT code. Data and EXG1 models have separate credits and CC BY 4.0 terms, none redistributed. |
| [PICO C99](https://github.com/kai9987kai/sonapse-pico-c99/tree/d0ca2527a8a054c107a3750e82e05e13f9fbbe24) `d0ca2527a8a054c107a3750e82e05e13f9fbbe24` | ABI and packed/expanded inference reference only | MIT |
| [COUNTERPOINT](https://github.com/kai9987kai/SONAPSE-SUPERMIX-COUNTERPOINT/tree/5bcd742c8f2aef5173b2564b1329c70cfb350933) `5bcd742c8f2aef5173b2564b1329c70cfb350933` | Matched histories and inspection budgets in protocol v11 | MIT |
| [ARBOR](https://github.com/kai9987kai/SONAPSE-SUPERMIX-ARBOR/tree/06ca089a65799dfba3ac36f60d56130cdd0947d6) `06ca089a65799dfba3ac36f60d56130cdd0947d6` | Session replay UX reference only | No root license found, no assets reused |
| [SONAPSE-central](https://github.com/kai9987kai/SONAPSE-central/tree/b7f519ed9e98eb77d462718308eca19b36c8f5bb) `b7f519ed9e98eb77d462718308eca19b36c8f5bb` | Programme scope only | MIT |
| [SUPERMIX-central](https://github.com/kai9987kai/SUPERMIX-central/tree/7e037f979b61897d0368dc91699757bceb01a34e) `7e037f979b61897d0368dc91699757bceb01a34e` | Programme scope only | MIT |

Pilot denotes PARALLAX/ in the upstream checkout. Its SOURCES.json and SHA256SUMS are verified by parallax.io.verify. The original smoke roster additionally exercises comparison code from AION (`597c9daec944cf2bd0b48355bc81cc34de7a48e0`) and Pico2-Prometheus (`b517a506d51c2fc94a08afe6818781801c37b0d8`), MIT, as identified by their upstream subset.json files. No such comparison is a REBOUND arm.

| Immutable input | Bytes | SHA-256 |
|---|---:|---|
| apex/w4.apex | 5,008 | `73400418a90b136e552723104f1265dd8ade809c475faf9e8b8ffca26e88d224` |
| ascent/core28_v1.pico | 4,888 | `89bffac63bdcbe52fb4a35d40748ed0b3c07f5fd7c75293870d43aceb2f84453` |
| PARALLAX release SHA256SUMS | 8,867 entries | `346e1954ea1e5316e55fd541808a47304a1cb1c3d7ad7b22f400df2d62e76090` |

## Historical checks only

[Read-only recount and replay](reports/history.json) checks the complete raw PARALLAX confirmation and repeat shard inventories, then compares counts to the reports. No fresh inference claim for all 660,864 episodes. The 8 smoke donors and all 1,760 original screening episodes across 44 methods ran again through the original APIs. Five historical groups replayed both arms exactly, including observation bytes, scores, commands, pickup ticks, physical records and deadlines. Case 259 was a 32-step rescue, 410 a 4-item miss despite correction, 3931 a healthy 49-step success and 43 a joint miss. In 2851 the reset packet was `00 00 e1 03`. Both branches agreed north for 60 blocked attempts. The mapper began west and won in 57 steps.

| PARALLAX confirmation | Candidate | Mapper | Rescued / lost | Difference pp |
|---|---:|---:|---:|---:|
| Retained, 4,096 | 3,462 | 3,344 | 202 / 84 | +2.881 |
| Structured, 6,144 | 4,606 | 4,746 | 195 / 335 | −2.279 |
| Healthy, 4,096 | 3,519 | 3,580 | 29 / 90 | −1.489 |

The reports give 1/6 and 0/6 gates. One clarification to the brief matters. **16** mapper wins refers specifically to the 94 fully blocked routes with two agreeing proposals throughout. Across all 203 fully blocked candidate routes the mapper won **57**. Rescuing the former 16 in isolation adds 0.2604 pp.

AXIOM's long deadline recount is 31,812 → 32,668 of 32,768 (97.0825% → 99.6948%), 856 gains from 860 events, no loss or event on the original winners. The [complete Python motion check](reports/axiom-motion.json) verified all four policies on those 32,768 missions and 40,960 transfer missions, including equality of the winning command tapes. All 85 checked files were preserved. Its proof needs executed movements, stable wall knowledge, fixed target and deterministic planner under a particular periodic gate. These assumptions do not hold here.

The original 57-test invocation is preserved in [the path-redacted log](reports/upstream-tests-public.txt). Two tests stopped at the upstream 15 GB capacity guard for shard restart and archive extraction. No existing files were cleared or reserve checks weakened. The official cold rebuild and full PARALLAX retraining were skipped. The in-memory smoke recount uses archived group identities and fresh deployments.
