# Cycle study data dictionary

The authoritative sources are the [protocol](PROTOCOL.md), [numeric design](design.json) and [prospective lock](configs/freeze.json). Both outcome panels use exactly the same nine arms on every task. [Reproduction](REPRODUCE.md) covers the three levels of verification.

## Assignment keys

Join on `(panel, group, condition, arm)`. Use the panel as part of every key. Numeric group IDs start at zero in each file. The compressed JSON Lines rosters under `configs` have one row per donor. The outcome index is the same integer as the assignment `id`. A donor is shared by all conditions in its group. Each group has a unique receiver layout. A device pair is identified by `cluster`, which is the unit to resample within `family`. It is not the number of trials.

| Field | Meaning |
|---|---|
| `split`, `family`, `cluster`, `repeat` | Panel, row or column orientation or control family, device identifier and layout index. |
| `mask`, `other` | Sender-side and replacement 25-bit sensor maps. Equality of the zero healthy baseline is intentional. |
| `transfer`, `topology` | Whether this is the extra transfer map and which generator created it. A structured device has eight primary and one transfer map in each scored panel. |
| `source`, `target`, `event` | Donor, receiver and exogenous random seeds. The public agent receives none of these fields. |
| `source_hash`, `target_hash`, `native_source`, `native_target` | Layout identities and upstream fingerprints. The independent separation audit compares occupancy including joint rotations, reflections and near duplicates across roles. |
| `door` | Opening tick, row and column. The opening is made before observing that tick in the scene condition. |
| `stress` | Whether a group includes the erasure challenge. |

The selector `structured` in a raw shard also names the secondary structured task for a transfer group. Split this key using `transfer` before counting. Summary rows `structured_row` and `structured_column` partition the primary cases. Likewise `transfer_row` and `transfer_column` partition transfer. They are not extra missions. `persistent` means retained, `random` means ordinary replacement, `scene` means a real wall opening, and `missing` erases 10% of the wall readings independently. Healthy maps are separate independent units.

The counts per scored panel are 9,216 structured groups including transfer, 4,096 healthy groups and 1,536 ordinary groups. The latter supply three conditions plus 192 additional erasure challenges. This yields 14,848 donors, 18,112 tasks and 163,008 receiver episodes per panel. The pilot smoke checks use 32 additional groups and carry no inferential weight.

## Raw outcome records

`reports/runs/<panel>/plan.json` binds the assignment, source digests, lock, width and arm order. Each `NNNNN.jsonl.gz` has 32 rows. Its `.ok` file records the half-open group range, compressed file and uncompressed row hashes, episode and decision counts, wall time and process measurements. The seal commits to the plan and the ordered marker digests. Clock measurements describe that machine. The canonical outcome bytes exclude them.

| Field | Meaning |
|---|---|
| `id`, `start`, `walls`, `resources` | Group identity and evaluator-only ground truth. Positions are zero-based row then column. Walls use `#` and free cells use `.`. |
| `donor` | Original APEX path, counts, outcome and packet. The four-byte hex word is little-endian. Bit 25 marks complete advice. `00000000` means no packet, and `00000002` is valid complete advice with no corrupt cells. |
| `results[condition][arm]` | The full recorded continuation for that policy. Arm meanings are defined in the protocol. |
| `packet`, `status`, `found`, `reject` | Actual receiver word, donor status and discovery or rejection timing. Missing ticks use −1. Mapper controls receive zero advice. |
| `path`, `steps`, `win`, `pickups`, `hits` | Commands in north, south, west, east notation, total commands, all-five completion flag, collected count and blocked commands. One blocked command still consumes one step. |
| `first`, `cost`, `reason` | Zero-based tick of the first changed command or −1, intervention count in {0,1} and the reason. X and Y use `none`, `repeat` or `cycle`. The old guards use `left` or `mapper` when they act. |
| `calls`, `peak_calls`, `probes`, `probe_ticks` | Total neural evaluations, peak per decision, early probe count and tick bitset. A guard turn adds no neural evaluation. |
| `unknown`, `longest`, `agree`, `consensus`, `exposed` | Unknown frames, maximum identical patch and proposal count in the guard state, advice agreement frames, agreement at intervention and whether the immediate next patch changed. Disabled guards report zero for the run counter. A missing next frame yields null. |
| `identified`, `correct` | Frames with an identified mask and exact matches under the evaluator. Correctness never enters the policy. |
| `trace` | SHA-256 of the ordered concatenation of each 220-byte observation and its one-byte issued action, indexed `N=0, S=1, W=2, E=3`. |

## Derived records

* `reports/<panel>.json` contains mission aggregates, first differences, call and calibration totals, per-arm device extremes, contrasts, trigger reach, engineering measurements and each registered decision. All differences use the left arm minus the right. A rescue is a left-only win, a loss a right-only win. Ties include two wins and two timeouts. The interaction is the difference of two differences and can range from −2 to 2 per mission.
* `reports/<panel>-independent.json` contains all ordered pair counts in each disjoint condition and one event per paid CX or MX intervention. `actual_two_positions` requires physical states A, B, A, B, A under the original route. `new_patch` asks whether the next patch was unseen anywhere earlier in that trial. This is stricter than `exposed`. `extra_ticks` and `pickup_delta` use the corresponding identical-only guard as comparator.
* `reports/<panel>-directions.jsonl.gz` lists every alternating-first CX and MX opportunity and the four forced continuations. The shared prefix hash covers the four-byte packet, the observations up to and including that decision, and the ASCII command path before it. Continuing with the initial proposal changes zero commands and disables the guard for that diagnostic branch. The separate deferral calculation can keep the original timed guard instead, including a later identical-frame intervention.
* `reports/<panel>-feasibility.json` is an additional evaluator-only description of static structured tasks. At decision index `t`, the budget includes the upcoming command and equals `60−t`. Breadth-first distances and an exact subset recurrence give the shortest route collecting the remaining resources, allowing an unrestricted perfect continuation. In a static map shortest-path feasibility cannot return after being lost. A boundary of zero denotes a task impossible at reset. The terminal repetition analysis checks two closing command blocks with identical position and remaining resource set at all three boundaries. None of these statistics enters a gate.
* `reports/<panel>-last-item.json` traces C0 primary timeouts in which neither trigger fired and exactly four items were collected. The missing item is known only in hindsight. `too_late_at_fourth` and `still_feasible` split the cases at the fourth pickup. Among viable cases `never_visible_after_fourth`, `visible_only_too_late` and `visible_in_time` are disjoint and exhaustive. `never_visible_anytime` uses **all** four-pickup cases and all actual pre-command observations. A view is timely if the remaining moves still cover a shortest path. The spare budget is 60 minus the command number of the fourth pickup minus the remaining shortest distance. Medians include infeasible cases.
* `reports/<panel>-replay.json` commits to the ordered logical shard digests and to a stream of recorded decision inputs and expected outputs for the four new arms. These large, reproducible streams stay in the local cache. The [native receipt](reports/conformance.json) links the verification batches to each seal.
* [Arm metrics](reports/arm-metrics.csv), [paired effects](reports/paired-effects.csv) and [the event log](reports/turns.csv) are generated by [the report renderer](report.py). A blank field is inapplicable. In the event log only `command` is one-based. The lab uses this same human-readable convention. Check the `registered` column before interpreting a lower bound as a decision.

The [device table](reports/device-effects.csv) has one row per structured pair per panel and excludes the ninth, transfer layout. Arm columns count wins in eight primary missions. Net and interaction columns count missions, so divide by eight for a device-level rate difference. The two cycle columns count turns triggered by an alternating window before the old trigger.

The [matched turns](reports/matched-turns.csv) table has one row per primary assignment where either CX or MX turned on an alternating sequence. The one-based turn number is blank for a family that did not act on this trigger. Net outcome is the signed difference between CX and C2 or between MX and M1. The two trace flags compare C2 with M1 and CX with MX. They check all 220 input bytes and each issued action over the full episode by digest. A valid packet indicates delivery. The digest excludes the packet, neural states and internal beliefs. This comparison is descriptive.

## Interface and budget

The [Python transition](guard.py) and [C99 interface](native/cycle.h) consume the same raw observation and current proposal. The receiver keeps its original state. The extra state is exactly 19 serialized bytes. The two eight-byte frames store a packed 51-bit patch in seven bytes and one command. Bytes 0–7 store the latest pair, byte 8 the identical run length, byte 9 the spent flag, bytes 10–17 the preceding pair and byte 18 the alternating suffix length, saturated at four. The previous-command action indicators are excluded from patch equality. A pickup breaks the alternating suffix. Unknown wall readings clear both histories while preserving the spent flag.

The C function returns `command + 4 × event` or an error. The event codes 0 through 4 mean wait, missing, spent, identical and alternating. The binary input is 55 little-endian float32 values. The [representative transition audit](automaton.py) checks canonical histories using equality, pickup and missing classes up to the 60-move horizon. It relies on the guard using the wall and resource bits only for equality after decoding. It does not enumerate every possible floating point input or establish physical reliability.
