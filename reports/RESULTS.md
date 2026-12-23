# REBOUND · Matched results

**Decision — retain M0.** Both new panels miss five of the eight prespecified tests. The primary repair threshold, superiority over the mapper, both attribution tests and healthy non-inferiority all fail. Retained, random and wall opening clear their margins.

M0 is the original mapper. C0 is PARALLAX benefit with mapper fallback. C1 is REBOUND. M1 gives the mapper the same one-turn allowance. C2 replaces C1’s fallback by a timed left turn. Each success means all five crystals by command 60. A timeout scores zero. [Protocol](../PROTOCOL.md) · [data dictionary](DATA_DICTIONARY.md)

Each difference is C1 minus the indicated base in percentage points. A rescue is a C1-only win, a loss a base-only win. Ties include joint failures. The two-sided 95% intervals are marginal paired bootstrap intervals. The two L columns are one-sided lower bounds at a tail of 0.05/16, using 50,000 resamples of devices within orientation or independent maps as appropriate. A star marks the sparse-sign rule. With fewer than 12 device means of either sign in any stratum the decision also takes the smaller of that bound and a bounded-mean Chernoff lower bound. A positive marginal interval alone cannot pass a gate.

Require at least +3 pp and decision L above zero against C0, and L above zero against M0, M1 and C2 on structured replacement. Against M0 require L above −1 on healthy and above −2 on retained, random and wall opening. Both panels must pass separately.

## Confirmation · 3/8 gates

4,976 donors, 4,331 successful, 253 silent. 35,760 receiver deployments, 1,570,242 commands. Peak worker 58.09 MiB. 1126.2 seconds summed across completed shard durations, with overlapping workers. [Score](confirm.json) · [independent recount](confirm-independent.json) · [full replay](confirm-replay.json) · [sealed inputs and rows](runs/confirm/)

| C1 versus | Units | n | C1 | Base | Rescue | Tie | Loss | Δ pp | 95% pp | Boot L | Decision L | Gate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Gapped lines / C0 | 272 | 1632 | 1282 | 1257 | 26 | 1605 | 1 | +1.532 | [+0.919, +2.267] | +0.674 | -5.343 ★ | Miss |
| Gapped lines / M0 | 272 | 1632 | 1282 | 1251 | 45 | 1573 | 14 | +1.900 | [+0.980, +2.880] | +0.613 | -7.411 ★ | Miss |
| Gapped lines / M1 | 272 | 1632 | 1282 | 1273 | 22 | 1597 | 13 | +0.551 | [-0.184, +1.287] | -0.429 | -7.581 ★ | Miss |
| Gapped lines / C2 | 272 | 1632 | 1282 | 1280 | 2 | 1630 | 0 | +0.123 | [+0.000, +0.306] | +0.000 | -5.125 ★ | Miss |
| Healthy / M0 | 2048 | 2048 | 1636 | 1647 | 23 | 1991 | 34 | -0.537 | [-1.270, +0.195] | -1.562 | -1.562 | Miss |
| Retained / M0 | 1024 | 1024 | 822 | 785 | 59 | 943 | 22 | +3.613 | [+1.953, +5.371] | +1.270 | +1.270 | Pass |
| Random / M0 | 1024 | 1024 | 807 | 770 | 48 | 965 | 11 | +3.613 | [+2.148, +5.078] | +1.660 | +0.014 ★ | Pass |
| Wall opening / M0 | 1024 | 1024 | 830 | 813 | 35 | 971 | 18 | +1.660 | [+0.293, +3.027] | -0.293 | -0.293 | Pass |

### Wins on each population

| Population | n | M0 | C0 | M1 | C2 | C1 | C1 rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gapped lines | 1632 | 1251 | 1257 | 1273 | 1280 | 1282 | 78.55% |
| Rows | 816 | 622 | 623 | 637 | 642 | 643 | 78.80% |
| Columns | 816 | 629 | 634 | 636 | 638 | 639 | 78.31% |
| Healthy | 2048 | 1647 | 1632 | 1650 | 1636 | 1636 | 79.88% |
| Retained | 1024 | 785 | 816 | 821 | 821 | 822 | 80.27% |
| Random | 1024 | 770 | 765 | 811 | 808 | 807 | 78.81% |
| Wall opening | 1024 | 813 | 823 | 831 | 830 | 830 | 81.05% |
| Transfer | 272 | 146 | 151 | 156 | 157 | 157 | 57.72% |
| Transfer rows | 136 | 65 | 69 | 74 | 75 | 75 | 55.15% |
| Transfer columns | 136 | 81 | 82 | 82 | 82 | 82 | 60.29% |
| Wall erasures | 128 | 2 | 2 | 2 | 2 | 2 | 1.56% |

Rows and columns partition their parent. Transfer adds one layout per primary device. Healthy units are individual maps. Retained, random and wall opening share 1,024 tasks. Erasures reuse a 128-task subset under a further edit.

### Family and transfer differences

| C1 versus | Units | n | C1 | Base | Rescue | Tie | Loss | Δ pp | 95% pp |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Rows / C0 | 136 | 816 | 643 | 623 | 21 | 794 | 1 | +2.451 | [+1.225, +3.799] |
| Rows / M0 | 136 | 816 | 643 | 622 | 30 | 777 | 9 | +2.574 | [+1.103, +4.167] |
| Columns / C0 | 136 | 816 | 639 | 634 | 5 | 811 | 0 | +0.613 | [+0.123, +1.225] |
| Columns / M0 | 136 | 816 | 639 | 629 | 15 | 796 | 5 | +1.225 | [+0.123, +2.328] |
| Transfer / C0 | 272 | 272 | 157 | 151 | 6 | 266 | 0 | +2.206 | [+0.735, +4.044] |
| Transfer / M0 | 272 | 272 | 157 | 146 | 13 | 257 | 2 | +4.044 | [+1.471, +6.985] |
| Transfer rows / C0 | 136 | 136 | 75 | 69 | 6 | 130 | 0 | +4.412 | [+1.471, +8.088] |
| Transfer rows / M0 | 136 | 136 | 75 | 65 | 10 | 126 | 0 | +7.353 | [+3.676, +11.765] |
| Transfer columns / C0 | 136 | 136 | 82 | 82 | 0 | 136 | 0 | +0.000 | [+0.000, +0.000] |
| Transfer columns / M0 | 136 | 136 | 82 | 81 | 3 | 131 | 2 | +0.735 | [-2.206, +3.676] |
| Wall erasures / C0 | 128 | 128 | 2 | 2 | 0 | 128 | 0 | +0.000 | [+0.000, +0.000] |
| Wall erasures / M0 | 128 | 128 | 2 | 2 | 0 | 128 | 0 | +0.000 | [+0.000, +0.000] |

### Structured deployment costs

| Arm | Steps | Items | Blocked | Timeouts | Calls | Probes | Agreed frames | Rejected | Turns | Then won | Wins lost |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M0 | 44.07 | 4.564 | 3474 | 381 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C0 | 44.15 | 4.566 | 3350 | 375 | 75728 | 163 | 2894 | 1463 | 0 | 0 | 0 |
| M1 | 43.88 | 4.660 | 1489 | 359 | 0 | 0 | 0 | 0 | 80 | 38 | 1 |
| C2 | 43.90 | 4.660 | 1387 | 352 | 73715 | 162 | 1648 | 1491 | 78 | 38 | 1 |
| C1 | 43.88 | 4.671 | 1160 | 350 | 73460 | 163 | 1533 | 1495 | 78 | 40 | 1 |

Steps and items are means over all missions. Other columns count events or episodes. A turn is a single command replacement. Then won includes original wins. Wins lost compares each armed controller to its own unchanged base.

### What C1 changed

| Population | Turns | No turn | Agree | Then won | Would move | Still blocked | Changed | Novel | No next | On wins | % wins | Lost | Slower | Extra moves |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Gapped lines | 78 | 1554 | 34 | 40 | 23 | 32 | 46 | 45 | 0 | 15 | 1.19% | 1 | 13 | 42 |
| Rows | 51 | 765 | 28 | 26 | 9 | 16 | 35 | 35 | 0 | 6 | 0.96% | 1 | 5 | 33 |
| Columns | 27 | 789 | 6 | 14 | 14 | 16 | 11 | 10 | 0 | 9 | 1.42% | 0 | 8 | 9 |
| Healthy | 36 | 2012 | 8 | 23 | 30 | 17 | 19 | 13 | 0 | 19 | 1.16% | 1 | 14 | 27 |
| Retained | 26 | 998 | 6 | 15 | 10 | 10 | 15 | 10 | 1 | 9 | 1.10% | 0 | 6 | 9 |
| Random | 91 | 933 | 41 | 47 | 10 | 31 | 59 | 57 | 1 | 5 | 0.65% | 0 | 4 | 7 |
| Wall opening | 35 | 989 | 1 | 21 | 15 | 11 | 24 | 22 | 1 | 14 | 1.70% | 0 | 9 | 12 |
| Transfer | 27 | 245 | 9 | 8 | 8 | 12 | 15 | 14 | 0 | 2 | 1.32% | 0 | 2 | 2 |
| Wall erasures | 0 | 128 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 | 0 | 0 |

Would move counts false obstruction guesses using the original action at the shared prefix. Still blocked counts blocked substitutions, even if the original could move. Changed compares the next patch to the last. Novel compares it to the entire prior history. On wins counts interventions on original successes, an imperfect proxy for needless turns. Slower and extra moves charge only positive delays on original wins, including new timeouts.

| Population | Ticks | Unknown | Identified | Correct | Accuracy | Coverage | Mean longest | Same path | Split at 1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Gapped lines | 71609 | 0 | 64932 | 64932 | 100.00% | 90.68% | 1.78 | 1329 | 245 |
| Rows | 35936 | 0 | 32587 | 32587 | 100.00% | 90.68% | 1.94 | 628 | 154 |
| Columns | 35673 | 0 | 32345 | 32345 | 100.00% | 90.67% | 1.61 | 701 | 91 |
| Healthy | 88247 | 0 | 80863 | 80863 | 100.00% | 91.63% | 1.13 | 1612 | 175 |
| Retained | 44016 | 0 | 40269 | 40269 | 100.00% | 91.49% | 1.37 | 699 | 203 |
| Random | 44326 | 0 | 39326 | 39326 | 100.00% | 88.72% | 2.80 | 753 | 207 |
| Wall opening | 44046 | 0 | 38627 | 38627 | 100.00% | 87.70% | 1.44 | 704 | 203 |
| Transfer | 13458 | 0 | 11899 | 11899 | 100.00% | 88.42% | 2.33 | 206 | 45 |
| Wall erasures | 7637 | 7121 | 3 | 3 | 100.00% | 0.04% | 1.05 | 125 | 3 |

Calibration accuracy conditions on complete local identifications. Coverage reports their fraction of all frames. Unknown counts frames containing wall erasures. Mean longest is the average maximum matching run per episode. Same path and first-move divergence use M0. The score JSON contains every first-divergence bin, reason and event.

Structured extremes versus M0 were -16.67 pp on `confirm/column/153` and +50.00 pp on `confirm/row/60`, six missions each. Mean intervention move 12.13 on a 1-based clock. The mapper supplied 16 substitutions. The left rule supplied 62. C1 and C2 actually chose different directions on 11 of 78 occasions.

### Post-study ceiling at the fixed trigger

| Population | C0 misses | No turn | In reach | Agree rescued | Agree misses | Net gain | Best of 3 | All 4 | 3 pp needs | Ceiling pp |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Gapped lines | 375 | 312 | 63 | 15 | 34 | 25 | 26 | 37 | 49 | +2.267 |
| Rows | 193 | 148 | 45 | 13 | 28 | 20 | 21 | 28 | 25 | +3.431 |
| Columns | 182 | 164 | 18 | 2 | 6 | 5 | 5 | 9 | 25 | +1.103 |

Best of 3 gives a reviewer the best completed C0, C1 or C2 trajectory on each mission. All 4 enumerates every legal direction at the same opportunity, then follows the original policy. The gain is relative to C0. These are descriptive upper bounds with future information. The three-point requirement applies to the pooled orientation strata within this panel only. [Reach](confirm-reach.json) · [four-direction audit](confirm-directions.json) · [continuations](confirm-directions.jsonl.gz)

## Internal repeat · 3/8 gates

5,760 donors, 4,998 successful, 287 silent. 39,680 receiver deployments, 1,643,768 commands. Peak worker 58.06 MiB. 502.8 seconds summed across completed shard durations, with overlapping workers. [Score](repeat.json) · [independent recount](repeat-independent.json) · [full replay](repeat-replay.json) · [sealed inputs and rows](runs/repeat/)

| C1 versus | Units | n | C1 | Base | Rescue | Tie | Loss | Δ pp | 95% pp | Boot L | Decision L | Gate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Gapped lines / C0 | 384 | 2304 | 2010 | 1960 | 50 | 2254 | 0 | +2.170 | [+1.562, +2.821] | +1.345 | -3.412 ★ | Miss |
| Gapped lines / M0 | 384 | 2304 | 2010 | 1953 | 71 | 2219 | 14 | +2.474 | [+1.649, +3.299] | +1.345 | -4.918 ★ | Miss |
| Gapped lines / M1 | 384 | 2304 | 2010 | 2006 | 18 | 2272 | 14 | +0.174 | [-0.304, +0.651] | -0.477 | -5.433 ★ | Miss |
| Gapped lines / C2 | 384 | 2304 | 2010 | 2008 | 3 | 2300 | 1 | +0.087 | [-0.087, +0.260] | -0.130 | -3.862 ★ | Miss |
| Healthy / M0 | 2048 | 2048 | 1780 | 1784 | 18 | 2008 | 22 | -0.195 | [-0.830, +0.391] | -1.025 | -1.025 | Miss |
| Retained / M0 | 1024 | 1024 | 888 | 841 | 59 | 953 | 12 | +4.590 | [+3.027, +6.152] | +2.441 | +2.441 | Pass |
| Random / M0 | 1024 | 1024 | 879 | 844 | 52 | 955 | 17 | +3.418 | [+1.855, +4.980] | +1.270 | +1.270 | Pass |
| Wall opening / M0 | 1024 | 1024 | 895 | 864 | 45 | 965 | 14 | +3.027 | [+1.562, +4.492] | +1.074 | +1.074 | Pass |

### Wins on each population

| Population | n | M0 | C0 | M1 | C2 | C1 | C1 rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gapped lines | 2304 | 1953 | 1960 | 2006 | 2008 | 2010 | 87.24% |
| Rows | 1152 | 967 | 975 | 1011 | 1015 | 1014 | 88.02% |
| Columns | 1152 | 986 | 985 | 995 | 993 | 996 | 86.46% |
| Healthy | 2048 | 1784 | 1779 | 1784 | 1780 | 1780 | 86.91% |
| Retained | 1024 | 841 | 880 | 877 | 886 | 888 | 86.72% |
| Random | 1024 | 844 | 818 | 887 | 881 | 879 | 85.84% |
| Wall opening | 1024 | 864 | 882 | 884 | 894 | 895 | 87.40% |
| Transfer | 384 | 304 | 304 | 324 | 322 | 324 | 84.38% |
| Transfer rows | 192 | 149 | 148 | 164 | 161 | 162 | 84.38% |
| Transfer columns | 192 | 155 | 156 | 160 | 161 | 162 | 84.38% |
| Wall erasures | 128 | 1 | 1 | 1 | 1 | 1 | 0.78% |

Rows and columns partition their parent. Transfer adds one layout per primary device. Healthy units are individual maps. Retained, random and wall opening share 1,024 tasks. Erasures reuse a 128-task subset under a further edit.

### Family and transfer differences

| C1 versus | Units | n | C1 | Base | Rescue | Tie | Loss | Δ pp | 95% pp |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Rows / C0 | 192 | 1152 | 1014 | 975 | 39 | 1113 | 0 | +3.385 | [+2.344, +4.514] |
| Rows / M0 | 192 | 1152 | 1014 | 967 | 56 | 1087 | 9 | +4.080 | [+2.604, +5.556] |
| Columns / C0 | 192 | 1152 | 996 | 985 | 11 | 1141 | 0 | +0.955 | [+0.434, +1.562] |
| Columns / M0 | 192 | 1152 | 996 | 986 | 15 | 1132 | 5 | +0.868 | [+0.174, +1.649] |
| Transfer / C0 | 384 | 384 | 324 | 304 | 20 | 364 | 0 | +5.208 | [+3.125, +7.552] |
| Transfer / M0 | 384 | 384 | 324 | 304 | 25 | 354 | 5 | +5.208 | [+2.604, +8.073] |
| Transfer rows / C0 | 192 | 192 | 162 | 148 | 14 | 178 | 0 | +7.292 | [+3.646, +10.938] |
| Transfer rows / M0 | 192 | 192 | 162 | 149 | 16 | 173 | 3 | +6.771 | [+2.604, +10.938] |
| Transfer columns / C0 | 192 | 192 | 162 | 156 | 6 | 186 | 0 | +3.125 | [+1.042, +5.729] |
| Transfer columns / M0 | 192 | 192 | 162 | 155 | 9 | 181 | 2 | +3.646 | [+0.521, +7.292] |
| Wall erasures / C0 | 128 | 128 | 1 | 1 | 0 | 128 | 0 | +0.000 | [+0.000, +0.000] |
| Wall erasures / M0 | 128 | 128 | 1 | 1 | 0 | 128 | 0 | +0.000 | [+0.000, +0.000] |

### Structured deployment costs

| Arm | Steps | Items | Blocked | Timeouts | Calls | Probes | Agreed frames | Rejected | Turns | Then won | Wins lost |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M0 | 41.48 | 4.662 | 5436 | 351 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C0 | 41.37 | 4.676 | 5028 | 344 | 100033 | 210 | 3709 | 2097 | 0 | 0 | 0 |
| M1 | 41.00 | 4.791 | 1963 | 298 | 0 | 0 | 0 | 0 | 89 | 53 | 0 |
| C2 | 40.98 | 4.789 | 2013 | 296 | 97286 | 210 | 2362 | 2130 | 85 | 49 | 0 |
| C1 | 40.96 | 4.795 | 1836 | 294 | 97074 | 209 | 2250 | 2133 | 85 | 51 | 0 |

Steps and items are means over all missions. Other columns count events or episodes. A turn is a single command replacement. Then won includes original wins. Wins lost compares each armed controller to its own unchanged base.

### What C1 changed

| Population | Turns | No turn | Agree | Then won | Would move | Still blocked | Changed | Novel | No next | On wins | % wins | Lost | Slower | Extra moves |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Gapped lines | 85 | 2219 | 45 | 51 | 0 | 28 | 57 | 56 | 0 | 1 | 0.05% | 0 | 0 | 0 |
| Rows | 54 | 1098 | 29 | 40 | 0 | 11 | 43 | 42 | 0 | 1 | 0.10% | 0 | 0 | 0 |
| Columns | 31 | 1121 | 16 | 11 | 0 | 17 | 14 | 14 | 0 | 0 | 0.00% | 0 | 0 | 0 |
| Healthy | 4 | 2044 | 4 | 1 | 0 | 0 | 4 | 3 | 0 | 0 | 0.00% | 0 | 0 | 0 |
| Retained | 13 | 1011 | 5 | 8 | 0 | 4 | 9 | 7 | 0 | 0 | 0.00% | 0 | 0 | 0 |
| Random | 90 | 934 | 55 | 62 | 0 | 12 | 78 | 78 | 0 | 1 | 0.12% | 0 | 0 | 0 |
| Wall opening | 26 | 998 | 1 | 15 | 0 | 4 | 22 | 21 | 0 | 2 | 0.23% | 1 | 1 | 25 |
| Transfer | 29 | 355 | 11 | 20 | 0 | 8 | 21 | 21 | 0 | 0 | 0.00% | 0 | 0 | 0 |
| Wall erasures | 0 | 128 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 | 0 | 0 |

Would move counts false obstruction guesses using the original action at the shared prefix. Still blocked counts blocked substitutions, even if the original could move. Changed compares the next patch to the last. Novel compares it to the entire prior history. On wins counts interventions on original successes, an imperfect proxy for needless turns. Slower and extra moves charge only positive delays on original wins, including new timeouts.

| Population | Ticks | Unknown | Identified | Correct | Accuracy | Coverage | Mean longest | Same path | Split at 1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Gapped lines | 94374 | 0 | 85612 | 85612 | 100.00% | 90.72% | 1.77 | 1906 | 331 |
| Rows | 47221 | 0 | 43236 | 43236 | 100.00% | 91.56% | 1.63 | 892 | 214 |
| Columns | 47153 | 0 | 42376 | 42376 | 100.00% | 89.87% | 1.91 | 1014 | 117 |
| Healthy | 83426 | 0 | 76393 | 76393 | 100.00% | 91.57% | 1.01 | 1700 | 152 |
| Retained | 41926 | 0 | 38139 | 38139 | 100.00% | 90.97% | 1.26 | 734 | 194 |
| Random | 42458 | 0 | 38445 | 38445 | 100.00% | 90.55% | 1.92 | 750 | 218 |
| Wall opening | 41586 | 0 | 36508 | 36508 | 100.00% | 87.79% | 1.35 | 735 | 194 |
| Transfer | 15943 | 0 | 14067 | 14067 | 100.00% | 88.23% | 2.26 | 295 | 67 |
| Wall erasures | 7639 | 7089 | 0 | 0 | — | 0.00% | 1.04 | 126 | 2 |

Calibration accuracy conditions on complete local identifications. Coverage reports their fraction of all frames. Unknown counts frames containing wall erasures. Mean longest is the average maximum matching run per episode. Same path and first-move divergence use M0. The score JSON contains every first-divergence bin, reason and event.

Structured extremes versus M0 were -33.33 pp on `repeat/row/242` and +50.00 pp on `repeat/row/4`, six missions each. Mean intervention move 4.08 on a 1-based clock. The mapper supplied 20 substitutions. The left rule supplied 65. C1 and C2 actually chose different directions on 13 of 85 occasions.

### Post-study ceiling at the fixed trigger

| Population | C0 misses | No turn | In reach | Agree rescued | Agree misses | Net gain | Best of 3 | All 4 | 3 pp needs | Ceiling pp |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Gapped lines | 344 | 260 | 84 | 27 | 45 | 50 | 51 | 76 | 70 | +3.299 |
| Rows | 177 | 124 | 53 | 20 | 29 | 39 | 40 | 49 | 35 | +4.253 |
| Columns | 167 | 136 | 31 | 7 | 16 | 11 | 11 | 27 | 35 | +2.344 |

Best of 3 gives a reviewer the best completed C0, C1 or C2 trajectory on each mission. All 4 enumerates every legal direction at the same opportunity, then follows the original policy. The gain is relative to C0. These are descriptive upper bounds with future information. The three-point requirement applies to the pooled orientation strata within this panel only. [Reach](repeat-reach.json) · [four-direction audit](repeat-directions.json) · [continuations](repeat-directions.jsonl.gz)

## Retrospective whole lines

| Slice | n | M0 | C0 | M1 | C2 | C1 | C1 rescue | Tie | C1 loss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All | 6144 | 4746 | 4606 | 4838 | 4682 | 4726 | 126 | 6012 | 6 |
| Rows | 2048 | 1581 | 1499 | 1634 | 1555 | 1575 | 78 | 1968 | 2 |
| Columns | 4096 | 3165 | 3107 | 3204 | 3127 | 3151 | 48 | 4044 | 4 |
| Always blocked and agreeing | 94 | 16 | 0 | 32 | 22 | 21 | 21 | 73 | 0 |
| Of those, mapper won | 16 | 16 | 0 | 16 | 5 | 5 | 5 | 11 | 0 |

These are old public PARALLAX confirmation missions with their original archived donors. The last three columns compare C1 to C0. There are no fresh gates here. [Retrospective summary](whole-lines/summary.json) · [original receipts](history.json)

## Development selection

| Arm | Gapped / 576 | Healthy / 256 | Retained / 256 | Random / 256 | Opening / 256 | Turns |
|---|---:|---:|---:|---:|---:|---:|
| C0 | 443 | 204 | 203 | 188 | 201 | 0 |
| C1.2 | 452 | 204 | 207 | 199 | 206 | 185 |
| C1.3 | 451 | 204 | 206 | 199 | 208 | 108 |
| C1.4 | 452 | 204 | 206 | 199 | 209 | 71 |
| C1.6 | 452 | 204 | 206 | 199 | 207 | 55 |
| C2.2 | 451 | 202 | 207 | 199 | 206 | 185 |
| C2.3 | 451 | 204 | 206 | 198 | 208 | 108 |
| C2.4 | 451 | 204 | 206 | 198 | 209 | 71 |
| C2.6 | 451 | 204 | 206 | 198 | 207 | 55 |
| M0 | 432 | 213 | 196 | 190 | 199 | 0 |
| M1.2 | 449 | 211 | 203 | 201 | 200 | 221 |
| M1.3 | 449 | 213 | 203 | 201 | 205 | 129 |
| M1.4 | 450 | 213 | 203 | 201 | 207 | 93 |
| M1.6 | 450 | 213 | 203 | 201 | 204 | 77 |

C1 at two, four and six frames tied on primary wins. The four-frame option won 818 control missions against 816 for either tie. No erasure outcomes entered the choice. [Threshold grid](development.json) · [selection plan](../DEVELOPMENT.md)

| Selector | Gapped / 576 | Turns | Shadow rule | Left | Healthy | Retained | Random | Opening |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 103 | 452 | 26 | 20 | 6 | 204 | 206 | 199 | 209 |
| 137 | 452 | 26 | 26 | 0 | 204 | 206 | 199 | 209 |
| 211 | 452 | 26 | 26 | 0 | 204 | 206 | 199 | 209 |
| 41 | 452 | 26 | 26 | 0 | 204 | 206 | 199 | 209 |
| 67 | 452 | 26 | 24 | 2 | 204 | 206 | 199 | 209 |
| C0 | 443 | 0 | 0 | 0 | 204 | 203 | 188 | 201 |
| C1 | 452 | 26 | 26 | 0 | 204 | 206 | 199 | 209 |
| C2 | 451 | 26 | 0 | 26 | 204 | 206 | 198 | 209 |
| C3 | 452 | 26 | 21 | 5 | 204 | 206 | 199 | 209 |
| agreement | 443 | 7 | 7 | 0 | 204 | 203 | 197 | 201 |
| shuffle103 | 452 | 26 | 25 | 1 | 204 | 206 | 199 | 209 |
| shuffle137 | 448 | 20 | 20 | 0 | 204 | 206 | 197 | 209 |
| shuffle211 | 452 | 26 | 21 | 5 | 204 | 206 | 198 | 209 |
| shuffle41 | 452 | 26 | 26 | 0 | 204 | 206 | 199 | 209 |
| shuffle67 | 451 | 26 | 11 | 15 | 204 | 206 | 198 | 209 |
| shuffled | 452 | 26 | 23 | 3 | 204 | 206 | 199 | 209 |
| trust | 446 | 14 | 14 | 0 | 204 | 206 | 191 | 209 |
| zero | 443 | 0 | 0 | 0 | 204 | 203 | 188 | 201 |

Numerical labels are single training seeds. C3 is the five-fit ensemble. Shuffled combines five fits to permuted labels, and zero scores abstain. Shadow rule includes a left turn when proposals coincide. C3 tied C1 and shuffled at 452/576. It was excluded before both locked studies. [Fit, coefficients and eligibility](../configs/selector.json)

## Engineering cost

| Path | Frames | Median µs | p90 | p95 | p99 | Maximum |
|---|---:|---:|---:|---:|---:|---:|
| C0 | 1044 | 155.00 | 189.97 | 210.59 | 446.30 | 1646.30 |
| C1 | 1044 | 172.55 | 211.30 | 244.20 | 568.08 | 3728.60 |
| C2 | 1044 | 170.90 | 212.54 | 245.90 | 561.13 | 1129.30 |
| M0 | 1168 | 100.70 | 130.06 | 138.00 | 238.69 | 1149.10 |
| M1 | 1168 | 121.35 | 152.70 | 161.16 | 406.21 | 972.30 |
| guard_only | 1044 | 16.70 | 17.10 | 17.80 | 26.94 | 812.20 |

Five historical fixtures, one warm and four measured passes. The measurement includes policy validation and decision, excludes rendering, simulation and I/O, and times the guard separately. CPU contention and power modes can affect these observations. The logical 10 bytes occupy 43 bytes as a Python bytes object. [Timing](timing.json) · [runtime memory boundaries](../MODEL_CARD.md)
