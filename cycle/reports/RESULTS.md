# REBOUND · Two observations and two commands

**The candidate did not qualify.** The one-turn limit applies to the entire 60-command route. CX keeps the old identical-frame trigger and adds two repetitions of an alternating patch and command. C2 only checks identical frames. Both turn left. MX and M1 implement the same comparison on the mapper with no donor advice.

| Panel | CX vs C2 | Net wins | Δ pp | Adjusted lower | Required passed |
| --- | --- | --- | --- | --- | --- |
| Confirmation | 6,456 vs 6,443 | 13 | +0.159 | -1.481 | 5/12 |
| Internal repeat | 6,247 vs 6,244 | 3 | +0.037 | -1.481 | 5/12 |

The primary denominator is 8,192 missions per panel across 1,024 device pairs with eight layouts each. Row and column faults are balanced. The internal repeat uses different devices and layout families. No primary analysis pools the two populations. This study used a local prospective lock on one Windows host.

![13 actual rescues out of 22 opportunities on confirmation, 3 of 6 on repeat. Both required 82 wins.](timing-limit.svg)

Each reported interval is a marginal 95% paired percentile interval with 50,000 draws. Whole devices are resampled within orientation. Healthy tasks use individual maps. One-sided decision bounds share 0.05 across 26 registered comparisons, including the two explanatory contrasts. Fewer than 12 positive or negative devices in any stratum activates the more cautious bounded-mean check. Zero observed losses do not imply a zero possible loss rate. The independence approximation and scope are described in the [protocol](../PROTOCOL.md).

The orientation, transfer, erasure and cycle-only comparisons are descriptive. The four-direction and shortest-path analyses use evaluator information after scoring. They have no role in promotion. A repeated closing segment means two identical complete command sequences ending on the same cell with the same resources remaining. The shortest such segment is counted. Two observed repetitions cannot establish an infinite loop.

The [case library](../studio/index.html) includes every alternating-first decision by CX and MX. The [arm metrics](arm-metrics.csv), [paired effects](paired-effects.csv), [device totals](device-effects.csv), [matched primary turns](matched-turns.csv) and [turn log](turns.csv) include both panels. Only rows with a registered label use the adjusted bounds for a decision. Blank paired counts on interaction rows refer to differences of differences.

## Confirmation

Primary layouts use pinwheel walls. The transfer layout is parallel halls. The three edited lines contain 4 + 3 + 1 bits. Of 14,848 donors, 12,675 finished and 939 sent an empty packet. All donors remain in the results.

**CX won 6,456 of 8,192 (78.81%).** C2 won 6,443. The new rule rescued 13 routes and lost 0 old wins. That is a +0.159 pp difference with a simultaneous lower bound of -1.481 pp. **5 of 12 required checks passed.**

The alternating pattern came first on 22 routes across 14 devices. C2 timed out on 22 of them, so changing the exit at those same opportunities could add at most 0.269 pp even before testing directions. The one-sided descriptive upper bound on the eligible proportion is 0.972%. Replaying all four commands and allowing deferral reduced the hindsight limit to 17 wins (0.208 pp). The locked target requires 82 net wins.

Across eight primary layouts per device, 8 of 1,024 devices gained wins and 0 lost wins on balance. The other 1,016 devices had zero net change. The unadjusted sign count alone misses the risk of an adverse device absent from the sample. The decision uses the smaller of the adjusted bootstrap lower bound (+0.012 pp) and the sparse-data bound (-1.481 pp).

### Did the cooperative receiver rescue different missions?

The new trigger yielded 13 rescues in common, 0 unique to the cooperative receiver and 3 unique to the mapper. On 13 shared rescues the first changed command occurred at the same time and both pairs of full observation and command histories matched exactly (C2 with M1, CX with MX). The candidate received a valid packet on 12 of the shared rescues. The interaction was -0.037 pp. The matching histories describe behavior. They cannot establish how the receiver used a packet internally.

### Primary results against every other controller

Wins refer to the comparator. A rescue is a CX win and a comparator timeout. A loss is the reverse. The cycle-only arms are descriptive.

| Against | Wins | Success | Rescued | Tied | Lost | Δ pp | 95% interval |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C2 | 6443 | 78.65% | 13 | 8179 | 0 | +0.159 | [+0.049, +0.293] |
| C0 | 6333 | 77.31% | 123 | 8069 | 0 | +1.501 | [+1.221, +1.794] |
| C1 | 6449 | 78.72% | 20 | 8159 | 13 | +0.085 | [-0.061, +0.256] |
| M0 | 6302 | 76.93% | 233 | 7880 | 79 | +1.880 | [+1.440, +2.319] |
| M1 | 6428 | 78.47% | 110 | 8000 | 82 | +0.342 | [0.000, +0.684] |
| MX | 6444 | 78.66% | 95 | 8014 | 83 | +0.146 | [-0.171, +0.452] |
| CY | 6346 | 77.47% | 110 | 8082 | 0 | +1.343 | [+1.086, +1.611] |
| MY | 6318 | 77.12% | 218 | 7894 | 80 | +1.685 | [+1.270, +2.112] |

### Conditions and orientations

Every row compares CX and C2 on identical missions. The final column counts C2 failures where the alternating rule could act first.

| Population | Missions | CX | C2 | Rescued | Tied | Lost | Δ pp | 95% interval | ABAB first | Eligible |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Primary | 8192 | 6456 | 6443 | 13 | 8179 | 0 | +0.159 | [+0.049, +0.293] | 22 | 22 |
| Rows | 4096 | 3237 | 3236 | 1 | 4095 | 0 | +0.024 | [0.000, +0.073] | 1 | 1 |
| Columns | 4096 | 3219 | 3207 | 12 | 4084 | 0 | +0.293 | [+0.073, +0.562] | 21 | 21 |
| Transfer | 1024 | 859 | 856 | 3 | 1021 | 0 | +0.293 | [0.000, +0.684] | 9 | 8 |
| Transfer rows | 512 | 428 | 426 | 2 | 510 | 0 | +0.391 | [0.000, +0.977] | 4 | 3 |
| Transfer columns | 512 | 431 | 430 | 1 | 511 | 0 | +0.195 | [0.000, +0.586] | 5 | 5 |
| Healthy | 4096 | 3282 | 3280 | 2 | 4094 | 0 | +0.049 | [0.000, +0.122] | 11 | 8 |
| Retained | 1536 | 1229 | 1229 | 0 | 1536 | 0 | 0.000 | [0.000, 0.000] | 4 | 1 |
| Random | 1536 | 1218 | 1218 | 0 | 1536 | 0 | 0.000 | [0.000, 0.000] | 0 | 0 |
| Wall opening | 1536 | 1260 | 1260 | 0 | 1536 | 0 | 0.000 | [0.000, 0.000] | 0 | 0 |
| Missing cells | 192 | 3 | 3 | 0 | 192 | 0 | 0.000 | [0.000, 0.000] | 0 | 0 |

### Nine-arm control table

Entries count complete missions. Rows and columns above are subsets of their parent populations.

| Population | Missions | C0 | C1 | C2 | CY | CX | M0 | M1 | MY | MX |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Primary | 8192 | 6333 | 6449 | 6443 | 6346 | 6456 | 6302 | 6428 | 6318 | 6444 |
| Rows | 4096 | 3156 | 3242 | 3236 | 3157 | 3237 | 3147 | 3238 | 3148 | 3239 |
| Columns | 4096 | 3177 | 3207 | 3207 | 3189 | 3219 | 3155 | 3190 | 3170 | 3205 |
| Transfer | 1024 | 833 | 858 | 856 | 836 | 859 | 822 | 856 | 825 | 859 |
| Transfer rows | 512 | 410 | 428 | 426 | 412 | 428 | 403 | 426 | 405 | 428 |
| Transfer columns | 512 | 423 | 430 | 430 | 424 | 431 | 419 | 430 | 420 | 431 |
| Healthy | 4096 | 3280 | 3282 | 3280 | 3282 | 3282 | 3305 | 3305 | 3305 | 3305 |
| Retained | 1536 | 1220 | 1229 | 1229 | 1220 | 1229 | 1178 | 1223 | 1178 | 1223 |
| Random | 1536 | 1176 | 1224 | 1218 | 1176 | 1218 | 1178 | 1217 | 1178 | 1217 |
| Wall opening | 1536 | 1237 | 1260 | 1260 | 1237 | 1260 | 1220 | 1252 | 1220 | 1252 |
| Missing cells | 192 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 |

### Decisions under the lock

All effect columns are percentage points. Minimum is inclusive. The one-sided lower bound must strictly exceed the margin. The starred mapper check is explanatory. The interaction is (CX − C2) − (MX − M1).

| Test | Population | Contrast | Δ | 95% interval | Lower | Sparse | Minimum | Margin | Decision |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| timing | Primary | CX-C2 | +0.159 | [+0.049, +0.293] | -1.481 | yes | +1.000 | 0.000 | Miss |
| repair | Primary | CX-C0 | +1.501 | [+1.221, +1.794] | -1.219 | yes | +3.000 | 0.000 | Miss |
| prior | Primary | CX-C1 | +0.085 | [-0.061, +0.256] | -1.990 | yes | — | 0.000 | Miss |
| reference | Primary | CX-M0 | +1.880 | [+1.440, +2.319] | +1.245 | no | — | 0.000 | Pass |
| simple mapper | Primary | CX-M1 | +0.342 | [0.000, +0.684] | -0.146 | no | — | 0.000 | Miss |
| matched mapper | Primary | CX-MX | +0.146 | [-0.171, +0.452] | -0.317 | no | — | 0.000 | Miss |
| interaction | Primary | interaction | -0.037 | [-0.085, 0.000] | -3.136 | yes | — | 0.000 | Miss |
| mapper timing * | Primary | MX-M1 | +0.195 | [+0.061, +0.354] | -1.480 | yes | — | 0.000 | Miss |
| healthy timing | Healthy | CX-C2 | +0.049 | [0.000, +0.122] | -0.169 | yes | — | -0.500 | Pass |
| healthy | Healthy | CX-M0 | -0.562 | [-1.001, -0.122] | -1.196 | no | — | -1.000 | Miss |
| retained | Retained | CX-M0 | +3.320 | [+2.083, +4.622] | +1.497 | no | — | -2.000 | Pass |
| random | Random | CX-M0 | +2.604 | [+1.497, +3.711] | +0.977 | no | — | -2.000 | Pass |
| opening | Wall opening | CX-M0 | +2.604 | [+1.432, +3.776] | +0.911 | no | — | -2.000 | Pass |

The independent convolution calculation gave the same pass or miss on 13 of 13 decisions. The prospective procedure determines the verdict.

### What happened on the primary routes

All turns include the blocked ones. The indented rows partition the alternating-first events. Differences use C2 for CX and M1 for MX. New means a next patch unseen earlier in that episode. Return requires two distinct physical positions with the original continuation returning to the start twice. Ticks and pickups are total changes on the listed routes.

| Arm | First opportunity | Fires | Old misses | Rescued | Lost | Blocked | New | No next | Returns | Δ ticks | Δ pickups |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CX | Identical first | 221 | 110 | 0 | 0 | 77 | 141 | 0 | — | 0 | 0 |
| CX | Alternating first | 22 | 22 | 13 | 0 | 5 | 17 | 0 | 22 | -216 | 72 |
| CX | ↳ No old trigger | 22 | 22 | 13 | 0 | 5 | 17 | 0 | 22 | -216 | 72 |
| CX | ↳ Old trigger displaced | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| MX | Identical first | 241 | 115 | 0 | 0 | 64 | 174 | 0 | — | 0 | 0 |
| MX | Alternating first | 27 | 27 | 16 | 0 | 6 | 21 | 0 | 27 | -261 | 88 |
| MX | ↳ No old trigger | 27 | 27 | 16 | 0 | 6 | 21 | 0 | 27 | -261 | 88 |
| MX | ↳ Old trigger displaced | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### Intervention cost on primary missions

Original wins and lost wins use the same controller with its guard disabled. Total calls exclude the shared donor. Correctness applies only on frames where the controller identified a fault mask.

| Arm | Turns | On old wins | Lost wins | Delayed wins | Added ticks on winners | Pickups | Hits | Mean moves | Calls | Identified | Correct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C0 | 0 | 0/6333 | 0 | 0 | 0 | 37587 | 13348 | 43.68 | 372608 | 318057 | 100.00% |
| C1 | 221 | 1/6333 | 0 | 0 | 0 | 38323 | 4267 | 43.43 | 364331 | 324618 | 100.00% |
| C2 | 221 | 1/6333 | 0 | 0 | 0 | 38251 | 5243 | 43.46 | 365497 | 323956 | 100.00% |
| CY | 23 | 0/6333 | 0 | 0 | 0 | 37663 | 13353 | 43.65 | 372392 | 318769 | 100.00% |
| CX | 243 | 1/6333 | 0 | 0 | 0 | 38323 | 5248 | 43.43 | 365281 | 324634 | 100.00% |
| M0 | 0 | 0/6302 | 0 | 0 | 0 | 37451 | 14838 | 43.77 | 0 | 316566 | 100.00% |
| M1 | 241 | 0/6302 | 0 | 0 | 0 | 38259 | 4862 | 43.48 | 0 | 323677 | 100.00% |
| MY | 27 | 0/6302 | 0 | 0 | 0 | 37539 | 14844 | 43.74 | 0 | 317414 | 100.00% |
| MX | 268 | 0/6302 | 0 | 0 | 0 | 38347 | 4868 | 43.45 | 0 | 324525 | 100.00% |

### Best and worst primary devices

Values are percentage-point differences from M0 on eight layouts. Ties use the identifier order in the scorer.

| Arm | Worst device | Δ pp | Best device | Δ pp |
| --- | --- | --- | --- | --- |
| C0 | cycle/confirm/column/389 | -25.000 | cycle/confirm/row/818 | +25.000 |
| C1 | cycle/confirm/column/389 | -25.000 | cycle/confirm/row/818 | +50.000 |
| C2 | cycle/confirm/column/389 | -25.000 | cycle/confirm/row/818 | +50.000 |
| CY | cycle/confirm/column/389 | -25.000 | cycle/confirm/column/893 | +37.500 |
| CX | cycle/confirm/column/389 | -25.000 | cycle/confirm/row/818 | +50.000 |
| M0 | cycle/confirm/column/1 | 0.000 | cycle/confirm/row/998 | 0.000 |
| M1 | cycle/confirm/column/1 | 0.000 | cycle/confirm/row/1014 | +50.000 |
| MY | cycle/confirm/column/1 | 0.000 | cycle/confirm/column/783 | +50.000 |
| MX | cycle/confirm/column/1 | 0.000 | cycle/confirm/row/1014 | +50.000 |

### Four exits from each new opportunity

Each branch uses the same advice, observations and command prefix. Only the current ordinary command is forced. Best counts any successful continuation among the four. Deferral may also keep the prior rule, including a later identical trigger. This is hindsight. A deployed guard does not know which route would win.

| Population | Arm | Opportunities | Prior wins | Left wins | Best | All fail | Extra with deferral | Limit pp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Healthy | CX | 11 | 3 | 5 | 7 | 4 | 4 | +0.098 |
| Healthy | MX | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 |
| Missing cells | CX | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 |
| Missing cells | MX | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 |
| Retained | CX | 4 | 3 | 3 | 4 | 0 | 1 | +0.065 |
| Retained | MX | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 |
| Random | CX | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 |
| Random | MX | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 |
| Wall opening | CX | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 |
| Wall opening | MX | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 |
| Primary | CX | 22 | 0 | 13 | 17 | 5 | 17 | +0.208 |
| Primary | MX | 27 | 0 | 16 | 21 | 6 | 21 | +0.256 |
| Transfer | CX | 9 | 1 | 4 | 5 | 4 | 4 | +0.391 |
| Transfer | MX | 10 | 1 | 4 | 5 | 5 | 4 | +0.391 |

### How late was the turn?

This additional descriptive check uses the static primary maps after scoring. A perfect navigator can see all remaining resources and use any number of future choices. Late means the shortest possible route no longer fits the remaining moves before the command. Closed means that particular command consumed the last feasible path. Feasible after a turn does not imply the original controller can finish.

| Arm | Trigger | Turns | Late | Proposal closed | Turn closed | Viable after | Timed out despite viability | Prior misses | Viable before | Viable after on misses | Old wins closed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CX | repeat | 221 | 0 | 0 | 0 | 221 | 110 | 110 | 110 | 110 | 0 |
| CX | cycle | 22 | 1 | 0 | 0 | 21 | 8 | 22 | 21 | 21 | 0 |
| MX | repeat | 241 | 0 | 0 | 0 | 241 | 115 | 115 | 115 | 115 | 0 |
| MX | cycle | 27 | 1 | 0 | 0 | 26 | 10 | 27 | 26 | 26 | 0 |

**C0** had 1,859 timeouts, 1 of them infeasible at the start. Neither rule reached 1,617 timeouts. Of these, 1,184 ended with four resources collected. The first state with insufficient time followed a median of 47 commands. At the deadline, 1 ended with a stationary repetition, 0 with a two-position shuttle, 28 with a longer repetition, and 1,588 with no repeated closing segment.

**M0** had 1,890 timeouts, 1 of them infeasible at the start. Neither rule reached 1,622 timeouts. Of these, 1,187 ended with four resources collected. The first state with insufficient time followed a median of 47.0 commands. At the deadline, 1 ended with a stationary repetition, 0 with a two-position shuttle, 29 with a longer repetition, and 1,592 with no repeated closing segment.

### Where was the fifth pickup?

This retrospective check selects C0 timeouts that neither rule reached. Among the routes with four pickups, the evaluator identifies the one remaining target and measures the shortest path to it. Too late and viable partition those routes at pickup four. The next three columns partition the viable set by what the sensor showed after pickup four. The final column separately counts all four-pickup timeouts with no view of that target at any decision, even before pickup four.

| Orientation | Unreached | Four pickups | Too late | Viable | No later view | Only late views | Timely view | Never seen at all |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All | 1617 | 1184 | 213 | 971 | 794 | 128 | 49 | 890 |
| Row | 786 | 596 | 107 | 489 | 385 | 66 | 38 | 441 |
| Column | 831 | 588 | 106 | 482 | 409 | 62 | 11 | 449 |

Across these 1,184 four-pickup timeouts the median fourth pickup was on command 32. The median spare budget after subtracting the shortest distance was 15 commands. Visibility uses the resource bits in the 5 × 5 view before each command. There is no observation after command 60. Neither target identity nor distance was supplied to the controller. A viable route may require many different future commands.

[Paired score](confirm.json) · [Independent physics](confirm-independent.json) · [Replay](confirm-replay.json) · [Four choices](confirm-directions.json) · [Static feasibility](confirm-feasibility.json) · [Final pickup](confirm-last-item.json) · [Assignment seal](runs/confirm/seal.json)

## Internal repeat

Primary layouts use courtyard walls. The transfer layout is diagonals. The three edited lines contain 3 + 3 + 2 bits. Of 14,848 donors, 12,661 finished and 975 sent an empty packet. All donors remain in the results.

**CX won 6,247 of 8,192 (76.26%).** C2 won 6,244. The new rule rescued 3 routes and lost 0 old wins. That is a +0.037 pp difference with a simultaneous lower bound of -1.481 pp. **5 of 12 required checks passed.**

The alternating pattern came first on 6 routes across 3 devices. C2 timed out on 6 of them, so changing the exit at those same opportunities could add at most 0.073 pp even before testing directions. The one-sided descriptive upper bound on the eligible proportion is 0.584%. Replaying all four commands and allowing deferral reduced the hindsight limit to 3 wins (0.037 pp). The locked target requires 82 net wins.

Across eight primary layouts per device, 1 of 1,024 devices gained wins and 0 lost wins on balance. The other 1,023 devices had zero net change. The unadjusted sign count alone misses the risk of an adverse device absent from the sample. The decision uses the smaller of the adjusted bootstrap lower bound (0.000 pp) and the sparse-data bound (-1.481 pp).

### Did the cooperative receiver rescue different missions?

The new trigger yielded 3 rescues in common, 0 unique to the cooperative receiver and 1 unique to the mapper. On 3 shared rescues the first changed command occurred at the same time and both pairs of full observation and command histories matched exactly (C2 with M1, CX with MX). The candidate received a valid packet on 3 of the shared rescues. The interaction was -0.012 pp. The matching histories describe behavior. They cannot establish how the receiver used a packet internally.

### Primary results against every other controller

Wins refer to the comparator. A rescue is a CX win and a comparator timeout. A loss is the reverse. The cycle-only arms are descriptive.

| Against | Wins | Success | Rescued | Tied | Lost | Δ pp | 95% interval |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C2 | 6244 | 76.22% | 3 | 8189 | 0 | +0.037 | [0.000, +0.110] |
| C0 | 6105 | 74.52% | 142 | 8050 | 0 | +1.733 | [+1.428, +2.063] |
| C1 | 6255 | 76.35% | 7 | 8170 | 15 | -0.098 | [-0.220, +0.037] |
| M0 | 6042 | 73.75% | 305 | 7787 | 100 | +2.502 | [+1.990, +3.027] |
| M1 | 6215 | 75.87% | 134 | 7956 | 102 | +0.391 | [+0.024, +0.757] |
| MX | 6219 | 75.92% | 130 | 7960 | 102 | +0.342 | [-0.024, +0.708] |
| CY | 6108 | 74.56% | 139 | 8053 | 0 | +1.697 | [+1.404, +2.014] |
| MY | 6046 | 73.80% | 301 | 7791 | 100 | +2.454 | [+1.953, +2.966] |

### Conditions and orientations

Every row compares CX and C2 on identical missions. The final column counts C2 failures where the alternating rule could act first.

| Population | Missions | CX | C2 | Rescued | Tied | Lost | Δ pp | 95% interval | ABAB first | Eligible |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Primary | 8192 | 6247 | 6244 | 3 | 8189 | 0 | +0.037 | [0.000, +0.110] | 6 | 6 |
| Rows | 4096 | 3085 | 3085 | 0 | 4096 | 0 | 0.000 | [0.000, 0.000] | 0 | 0 |
| Columns | 4096 | 3162 | 3159 | 3 | 4093 | 0 | +0.073 | [0.000, +0.220] | 6 | 6 |
| Transfer | 1024 | 727 | 727 | 0 | 1024 | 0 | 0.000 | [0.000, 0.000] | 3 | 0 |
| Transfer rows | 512 | 352 | 352 | 0 | 512 | 0 | 0.000 | [0.000, 0.000] | 1 | 0 |
| Transfer columns | 512 | 375 | 375 | 0 | 512 | 0 | 0.000 | [0.000, 0.000] | 2 | 0 |
| Healthy | 4096 | 3112 | 3110 | 3 | 4092 | 1 | +0.049 | [-0.049, +0.146] | 9 | 5 |
| Retained | 1536 | 1168 | 1166 | 2 | 1534 | 0 | +0.130 | [0.000, +0.326] | 8 | 7 |
| Random | 1536 | 1145 | 1145 | 0 | 1536 | 0 | 0.000 | [0.000, 0.000] | 0 | 0 |
| Wall opening | 1536 | 1179 | 1178 | 1 | 1535 | 0 | +0.065 | [0.000, +0.195] | 5 | 4 |
| Missing cells | 192 | 1 | 1 | 0 | 192 | 0 | 0.000 | [0.000, 0.000] | 0 | 0 |

### Nine-arm control table

Entries count complete missions. Rows and columns above are subsets of their parent populations.

| Population | Missions | C0 | C1 | C2 | CY | CX | M0 | M1 | MY | MX |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Primary | 8192 | 6105 | 6255 | 6244 | 6108 | 6247 | 6042 | 6215 | 6046 | 6219 |
| Rows | 4096 | 2980 | 3095 | 3085 | 2980 | 3085 | 2940 | 3060 | 2941 | 3061 |
| Columns | 4096 | 3125 | 3160 | 3159 | 3128 | 3162 | 3102 | 3155 | 3105 | 3158 |
| Transfer | 1024 | 705 | 728 | 727 | 705 | 727 | 698 | 722 | 698 | 722 |
| Transfer rows | 512 | 332 | 352 | 352 | 332 | 352 | 327 | 346 | 327 | 346 |
| Transfer columns | 512 | 373 | 376 | 375 | 373 | 375 | 371 | 376 | 371 | 376 |
| Healthy | 4096 | 3108 | 3113 | 3110 | 3110 | 3112 | 3173 | 3173 | 3173 | 3173 |
| Retained | 1536 | 1152 | 1168 | 1166 | 1154 | 1168 | 1125 | 1175 | 1125 | 1175 |
| Random | 1536 | 1073 | 1140 | 1145 | 1073 | 1145 | 1117 | 1149 | 1117 | 1149 |
| Wall opening | 1536 | 1145 | 1179 | 1178 | 1146 | 1179 | 1132 | 1167 | 1132 | 1167 |
| Missing cells | 192 | 1 | 1 | 1 | 1 | 1 | 2 | 2 | 2 | 2 |

### Decisions under the lock

All effect columns are percentage points. Minimum is inclusive. The one-sided lower bound must strictly exceed the margin. The starred mapper check is explanatory. The interaction is (CX − C2) − (MX − M1).

| Test | Population | Contrast | Δ | 95% interval | Lower | Sparse | Minimum | Margin | Decision |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| timing | Primary | CX-C2 | +0.037 | [0.000, +0.110] | -1.481 | yes | +1.000 | 0.000 | Miss |
| repair | Primary | CX-C0 | +1.733 | [+1.428, +2.063] | -1.099 | yes | +3.000 | 0.000 | Miss |
| prior | Primary | CX-C1 | -0.098 | [-0.220, +0.037] | -2.080 | yes | — | 0.000 | Miss |
| reference | Primary | CX-M0 | +2.502 | [+1.990, +3.027] | +1.758 | no | — | 0.000 | Pass |
| simple mapper | Primary | CX-M1 | +0.391 | [+0.024, +0.757] | -0.134 | no | — | 0.000 | Miss |
| matched mapper | Primary | CX-MX | +0.342 | [-0.024, +0.708] | -0.195 | no | — | 0.000 | Miss |
| interaction | Primary | interaction | -0.012 | [-0.037, 0.000] | -3.033 | yes | — | 0.000 | Miss |
| mapper timing * | Primary | MX-M1 | +0.049 | [0.000, +0.134] | -1.481 | yes | — | 0.000 | Miss |
| healthy timing | Healthy | CX-C2 | +0.049 | [-0.049, +0.146] | -0.248 | yes | — | -0.500 | Pass |
| healthy | Healthy | CX-M0 | -1.489 | [-2.075, -0.903] | -2.368 | no | — | -1.000 | Miss |
| retained | Retained | CX-M0 | +2.799 | [+1.367, +4.232] | +0.716 | no | — | -2.000 | Pass |
| random | Random | CX-M0 | +1.823 | [+0.586, +3.060] | +0.065 | no | — | -2.000 | Pass |
| opening | Wall opening | CX-M0 | +3.060 | [+1.758, +4.362] | +1.172 | no | — | -2.000 | Pass |

The independent convolution calculation gave the same pass or miss on 13 of 13 decisions. The prospective procedure determines the verdict.

### What happened on the primary routes

All turns include the blocked ones. The indented rows partition the alternating-first events. Differences use C2 for CX and M1 for MX. New means a next patch unseen earlier in that episode. Return requires two distinct physical positions with the original continuation returning to the start twice. Ticks and pickups are total changes on the listed routes.

| Arm | First opportunity | Fires | Old misses | Rescued | Lost | Blocked | New | No next | Returns | Δ ticks | Δ pickups |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CX | Identical first | 300 | 157 | 0 | 0 | 104 | 195 | 0 | — | 0 | 0 |
| CX | Alternating first | 6 | 6 | 3 | 0 | 1 | 5 | 0 | 6 | -69 | 18 |
| CX | ↳ No old trigger | 6 | 6 | 3 | 0 | 1 | 5 | 0 | 6 | -69 | 18 |
| CX | ↳ Old trigger displaced | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| MX | Identical first | 363 | 190 | 0 | 0 | 115 | 247 | 0 | — | 0 | 0 |
| MX | Alternating first | 6 | 6 | 4 | 0 | 1 | 5 | 0 | 6 | -92 | 23 |
| MX | ↳ No old trigger | 6 | 6 | 4 | 0 | 1 | 5 | 0 | 6 | -92 | 23 |
| MX | ↳ Old trigger displaced | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### Intervention cost on primary missions

Original wins and lost wins use the same controller with its guard disabled. Total calls exclude the shared donor. Correctness applies only on frames where the controller identified a fault mask.

| Arm | Turns | On old wins | Lost wins | Delayed wins | Added ticks on winners | Pickups | Hits | Mean moves | Calls | Identified | Correct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C0 | 0 | 0/6105 | 0 | 0 | 0 | 36999 | 18205 | 44.81 | 385303 | 320606 | 100.00% |
| C1 | 300 | 4/6105 | 0 | 0 | 0 | 37948 | 6381 | 44.47 | 374428 | 328881 | 100.00% |
| C2 | 300 | 4/6105 | 0 | 0 | 0 | 37886 | 7068 | 44.49 | 375282 | 328425 | 100.00% |
| CY | 6 | 0/6105 | 0 | 0 | 0 | 37017 | 18206 | 44.80 | 385234 | 320779 | 100.00% |
| CX | 306 | 4/6105 | 0 | 0 | 0 | 37904 | 7069 | 44.48 | 375213 | 328598 | 100.00% |
| M0 | 0 | 0/6042 | 0 | 0 | 0 | 36627 | 22513 | 44.98 | 0 | 317255 | 100.00% |
| M1 | 363 | 0/6042 | 0 | 0 | 0 | 37748 | 8567 | 44.59 | 0 | 327125 | 100.00% |
| MY | 6 | 0/6042 | 0 | 0 | 0 | 36650 | 22514 | 44.97 | 0 | 317441 | 100.00% |
| MX | 369 | 0/6042 | 0 | 0 | 0 | 37771 | 8568 | 44.58 | 0 | 327311 | 100.00% |

### Best and worst primary devices

Values are percentage-point differences from M0 on eight layouts. Ties use the identifier order in the scorer.

| Arm | Worst device | Δ pp | Best device | Δ pp |
| --- | --- | --- | --- | --- |
| C0 | cycle/repeat/row/486 | -50.000 | cycle/repeat/row/482 | +37.500 |
| C1 | cycle/repeat/column/1017 | -25.000 | cycle/repeat/row/482 | +62.500 |
| C2 | cycle/repeat/column/1017 | -25.000 | cycle/repeat/row/482 | +62.500 |
| CY | cycle/repeat/row/486 | -50.000 | cycle/repeat/row/482 | +37.500 |
| CX | cycle/repeat/column/1017 | -25.000 | cycle/repeat/row/482 | +62.500 |
| M0 | cycle/repeat/column/1 | 0.000 | cycle/repeat/row/998 | 0.000 |
| M1 | cycle/repeat/column/1 | 0.000 | cycle/repeat/row/482 | +50.000 |
| MY | cycle/repeat/column/1 | 0.000 | cycle/repeat/column/465 | +37.500 |
| MX | cycle/repeat/column/1 | 0.000 | cycle/repeat/row/482 | +50.000 |

### Four exits from each new opportunity

Each branch uses the same advice, observations and command prefix. Only the current ordinary command is forced. Best counts any successful continuation among the four. Deferral may also keep the prior rule, including a later identical trigger. This is hindsight. A deployed guard does not know which route would win.

| Population | Arm | Opportunities | Prior wins | Left wins | Best | All fail | Extra with deferral | Limit pp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Healthy | CX | 9 | 4 | 6 | 8 | 1 | 4 | +0.098 |
| Healthy | MX | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 |
| Missing cells | CX | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 |
| Missing cells | MX | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 |
| Retained | CX | 8 | 1 | 3 | 4 | 4 | 3 | +0.195 |
| Retained | MX | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 |
| Random | CX | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 |
| Random | MX | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 |
| Wall opening | CX | 5 | 1 | 2 | 3 | 2 | 2 | +0.130 |
| Wall opening | MX | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 |
| Primary | CX | 6 | 0 | 3 | 3 | 3 | 3 | +0.037 |
| Primary | MX | 6 | 0 | 4 | 4 | 2 | 4 | +0.049 |
| Transfer | CX | 3 | 3 | 3 | 3 | 0 | 0 | 0.000 |
| Transfer | MX | 3 | 3 | 3 | 3 | 0 | 0 | 0.000 |

### How late was the turn?

This additional descriptive check uses the static primary maps after scoring. A perfect navigator can see all remaining resources and use any number of future choices. Late means the shortest possible route no longer fits the remaining moves before the command. Closed means that particular command consumed the last feasible path. Feasible after a turn does not imply the original controller can finish.

| Arm | Trigger | Turns | Late | Proposal closed | Turn closed | Viable after | Timed out despite viability | Prior misses | Viable before | Viable after on misses | Old wins closed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CX | repeat | 300 | 0 | 0 | 0 | 300 | 157 | 157 | 157 | 157 | 0 |
| CX | cycle | 6 | 0 | 0 | 0 | 6 | 3 | 6 | 6 | 6 | 0 |
| MX | repeat | 363 | 0 | 0 | 0 | 363 | 190 | 190 | 190 | 190 | 0 |
| MX | cycle | 6 | 0 | 0 | 0 | 6 | 2 | 6 | 6 | 6 | 0 |

**C0** had 2,087 timeouts, 4 of them infeasible at the start. Neither rule reached 1,785 timeouts. Of these, 1,290 ended with four resources collected. The first state with insufficient time followed a median of 43 commands. At the deadline, 3 ended with a stationary repetition, 0 with a two-position shuttle, 81 with a longer repetition, and 1,701 with no repeated closing segment.

**M0** had 2,150 timeouts, 4 of them infeasible at the start. Neither rule reached 1,781 timeouts. Of these, 1,271 ended with four resources collected. The first state with insufficient time followed a median of 43 commands. At the deadline, 4 ended with a stationary repetition, 0 with a two-position shuttle, 86 with a longer repetition, and 1,691 with no repeated closing segment.

### Where was the fifth pickup?

This retrospective check selects C0 timeouts that neither rule reached. Among the routes with four pickups, the evaluator identifies the one remaining target and measures the shortest path to it. Too late and viable partition those routes at pickup four. The next three columns partition the viable set by what the sensor showed after pickup four. The final column separately counts all four-pickup timeouts with no view of that target at any decision, even before pickup four.

| Orientation | Unreached | Four pickups | Too late | Viable | No later view | Only late views | Timely view | Never seen at all |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All | 1785 | 1290 | 324 | 966 | 762 | 127 | 77 | 910 |
| Row | 909 | 652 | 153 | 499 | 383 | 71 | 45 | 445 |
| Column | 876 | 638 | 171 | 467 | 379 | 56 | 32 | 465 |

Across these 1,290 four-pickup timeouts the median fourth pickup was on command 33. The median spare budget after subtracting the shortest distance was 11 commands. Visibility uses the resource bits in the 5 × 5 view before each command. There is no observation after command 60. Neither target identity nor distance was supplied to the controller. A viable route may require many different future commands.

[Paired score](repeat.json) · [Independent physics](repeat-independent.json) · [Replay](repeat-replay.json) · [Four choices](repeat-directions.json) · [Static feasibility](repeat-feasibility.json) · [Final pickup](repeat-last-item.json) · [Assignment seal](runs/repeat/seal.json)

## Engineering and checks

| Panel | Groups | Tasks | Episodes | Commands | New-arm commands | New-arm turns | Peak worker MiB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Confirmation | 14,848 | 18,112 | 163,008 | 7,091,991 | 3,152,378 | 1,088 | 61.00 |
| Internal repeat | 14,848 | 18,112 | 163,008 | 7,321,851 | 3,254,869 | 1,362 | 60.54 |

Each group has a separate donor run. Episodes and commands in the table count receivers. New arms are CX, CY, MX and MY. The independent physical recount checks all nine arms. Full deployment replay checks every donor and receiver against the sealed rows. The native checks replay only the four new arms.

The C99 state uses 19 bytes. The measured Python bytes object occupied 52 bytes. The [native report](conformance.json) covers 14,649 guard vectors per target, and the integrated receiver on Windows ARM64, emulated x64, both sanitized builds and Node WebAssembly. The native executables repeated each step from restored state. Node checked the outputs and all 19 guard bytes at every step.

The [standalone guard](../native/README.md) is 1,867 bytes and imports no model or library. Its [separate replay](standalone.json) matched 6,407,247 commands from the original proposals and sensor inputs. The [engineering notes](../ENGINEERING.md) separate code size, working memory and persistent state.

The [timing data](timing.json) use five historical fixtures, one warm pass and four timed passes on Python 3.12.10 under x64 emulation. The transition row measures only the guard. All times below are microseconds per decision.

| Arm | Decisions | Median | p90 | p95 | p99 | Max |
| --- | --- | --- | --- | --- | --- | --- |
| C0 | 1044 | 201.80 | 451.57 | 523.94 | 1231.47 | 2561.80 |
| C1 | 1044 | 218.55 | 504.07 | 584.50 | 1150.26 | 3331.40 |
| C2 | 1044 | 224.20 | 507.68 | 576.48 | 1322.58 | 2635.00 |
| CX | 1044 | 232.40 | 520.64 | 589.00 | 1292.52 | 2730.80 |
| CY | 1044 | 225.10 | 505.71 | 577.53 | 935.64 | 2450.80 |
| M0 | 1168 | 122.15 | 286.96 | 330.44 | 449.29 | 4312.40 |
| M1 | 1168 | 153.85 | 372.89 | 440.39 | 768.37 | 2491.50 |
| MX | 1168 | 149.50 | 379.26 | 426.91 | 930.41 | 2590.00 |
| MY | 1168 | 159.35 | 381.81 | 423.04 | 776.81 | 3085.10 |
| transition | 1044 | 17.70 | 48.10 | 51.42 | 107.40 | 407.60 |

Chrome 159.0.8154.110 verified the offline recordings and checked a private live build against the recorded tapes. The live build needs the original model. It is excluded from the evidence ZIP.

| Edition | Examples | Decisions | Panels | Conditions | Widths | Console errors |
| --- | --- | --- | --- | --- | --- | --- |
| Live | 91 | 42,897 | 2 | 11 | 12 | 0 |
| Recorded | 91 | 42,897 | 2 | 11 | 12 | 0 |

[Review calculation](review.json) · [Browser receipts](browser.json) · [Reproduction](../REPRODUCE.md) · [Verdict](../VERDICT.md)
