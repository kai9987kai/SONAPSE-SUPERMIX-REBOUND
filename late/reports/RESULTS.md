# Results for late search after pickup four

All primary contrasts use 8,192 matched missions on 1,024 structured devices per panel. A successful mission collects all five crystals within 60 moves. CL is the selected candidate, CX keeps the earlier rules, CF turns left at the same time and ML applies the selected rule to the mapper. See the [arm definitions](../PROTOCOL.md).

![Measured net gains and hindsight limits](timing-limit.svg)

## Development

The development-only selection chose `full-return` across 3,616 paired tasks and 83,168 episodes. The [screen](../DEVELOPMENT.md) used 1,536 structured tasks, 1,024 healthy maps and 256 pairs per ordinary condition. Values in the last four columns are net wins relative to CX.

| Setting | Screen | Late | CL | CX | Rescued | Lost | Net | vs CF | Healthy turns | Healthy | Retained | Random | Opening |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| core-any | Miss | 642 | 1157 | 1177 | 6 | 26 | -20 | -6 | 459 | -13 | 1 | -1 | 2 |
| core-return | Pass | 375 | 1172 | 1177 | 4 | 9 | -5 | -1 | 263 | -3 | -1 | -2 | -1 |
| full-any | Miss | 353 | 1167 | 1177 | 2 | 12 | -10 | -1 | 283 | -11 | 1 | -1 | 1 |
| full-return | Pass | 18 | 1177 | 1177 | 0 | 0 | 0 | 0 | 9 | -1 | 0 | 0 | 0 |

| Setting | Late | Same cell | Share | Different cell | Full match | Blocked |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| core-any | 642 | 249 | 38.79% | 393 | 250 | 91 |
| core-return | 375 | 39 | 10.40% | 336 | 40 | 59 |
| full-any | 353 | 351 | 99.43% | 2 | 353 | 41 |
| full-return | 18 | 13 | 72.22% | 5 | 18 | 3 |

The second table uses structured development turns only. A physical return is to the cell of the most recent matching junction. These evaluator-only labels explain ambiguity in the observations. They were excluded from the development ranking.

## Confirmation

5 of 14 required comparisons passed. 12,677 of 14,848 donors finished. 1,033 sent an abstention. All assigned missions remain in the denominator.

Seal `d875a75dba58d7b8b60b7a671d0538b85a98fe7de80f526f5bb1d613631df15d`

### Primary outcomes

| Arm | Wins | Success | Timeouts | Paid | Repeat | Cycle | Late | Lost base wins | Base already won |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C0 | 5648 | 68.95% | 2544 | 0 | 0 | 0 | 0 | 0 | 0 |
| C1 | 5824 | 71.09% | 2368 | 378 | 0 | 0 | 0 | 1 | 7 |
| C2 | 5812 | 70.95% | 2380 | 378 | 0 | 0 | 0 | 1 | 7 |
| CX | 5817 | 71.01% | 2375 | 385 | 378 | 7 | 0 | 1 | 7 |
| CF | 5817 | 71.01% | 2375 | 488 | 378 | 7 | 103 | 3 | 57 |
| CL | 5819 | 71.03% | 2373 | 488 | 378 | 7 | 103 | 3 | 57 |
| M0 | 5604 | 68.41% | 2588 | 0 | 0 | 0 | 0 | 0 | 0 |
| M1 | 5798 | 70.78% | 2394 | 428 | 0 | 0 | 0 | 0 | 0 |
| MX | 5803 | 70.84% | 2389 | 435 | 428 | 7 | 0 | 0 | 0 |
| MF | 5803 | 70.84% | 2389 | 540 | 428 | 7 | 105 | 2 | 51 |
| ML | 5805 | 70.86% | 2387 | 540 | 428 | 7 | 105 | 2 | 51 |

Repeat and cycle are reason codes for the combined rules. C1, C2 and M1 record their fallback type instead. Base means the corresponding unguarded controller. A paid command on a base win measures exposure to disruption.

| Arm | Mean moves | Mean pickups | Blocked | Calls | Probes | Agreement at turn | Changed next patch | Post-turn wins | Mask accuracy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C0 | 46.812 | 4.387 | 22729 | 403324 | 1047 | 0 | 0 | 0 | 100.00% |
| C1 | 46.459 | 4.531 | 7753 | 391377 | 1049 | 184 | 269 | 183 | 100.00% |
| C2 | 46.472 | 4.521 | 8724 | 392439 | 1053 | 184 | 254 | 171 | 100.00% |
| CX | 46.462 | 4.525 | 8724 | 392357 | 1053 | 184 | 261 | 176 | 100.00% |
| CF | 46.469 | 4.525 | 8742 | 392415 | 1053 | 184 | 342 | 226 | 100.00% |
| CL | 46.466 | 4.526 | 8733 | 392386 | 1053 | 184 | 351 | 228 | 100.00% |
| M0 | 46.949 | 4.352 | 26574 | 0 | 0 | 0 | 0 | 0 | 100.00% |
| M1 | 46.546 | 4.518 | 9421 | 0 | 0 | 0 | 303 | 194 | 100.00% |
| MX | 46.536 | 4.522 | 9421 | 0 | 0 | 0 | 310 | 199 | 100.00% |
| MF | 46.543 | 4.522 | 9440 | 0 | 0 | 0 | 391 | 250 | 100.00% |
| ML | 46.54 | 4.522 | 9431 | 0 | 0 | 0 | 400 | 252 | 100.00% |

Mask accuracy is conditional on an identified mask. An immediate patch change can reflect a pickup or event. A first-time patch counts separately in the trigger review.

### Primary paired effects

| Comparison | Left wins | Right wins | Rescued | Tied | Lost | Δ pp | 95% interval | Sparse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| CL-CX | 5819 | 5817 | 4 | 8186 | 2 | +0.024 | -0.037 to +0.085 | yes |
| CL-CF | 5819 | 5817 | 2 | 8190 | 0 | +0.024 | 0.000 to +0.061 | yes |
| CL-C0 | 5819 | 5648 | 174 | 8015 | 3 | +2.087 | +1.746 to +2.441 | yes |
| CL-C1 | 5819 | 5824 | 12 | 8163 | 17 | -0.061 | -0.195 to +0.073 | yes |
| CL-C2 | 5819 | 5812 | 9 | 8181 | 2 | +0.085 | 0.000 to +0.183 | yes |
| CL-M0 | 5819 | 5604 | 317 | 7773 | 102 | +2.625 | +2.100 to +3.149 | no |
| CL-M1 | 5819 | 5798 | 131 | 7951 | 110 | +0.256 | -0.122 to +0.635 | no |
| CL-MX | 5819 | 5803 | 126 | 7956 | 110 | +0.195 | -0.183 to +0.562 | no |
| CL-MF | 5819 | 5803 | 124 | 7960 | 108 | +0.195 | -0.171 to +0.562 | no |
| CL-ML | 5819 | 5805 | 122 | 7962 | 108 | +0.171 | -0.195 to +0.537 | no |
| ML-MX | 5805 | 5803 | 4 | 8186 | 2 | +0.024 | -0.037 to +0.085 | yes |
| ML-MF | 5805 | 5803 | 2 | 8190 | 0 | +0.024 | 0.000 to +0.061 | yes |
| ML-M0 | 5805 | 5604 | 203 | 7987 | 2 | +2.454 | +2.087 to +2.832 | yes |
| MX-M0 | 5803 | 5604 | 199 | 7993 | 0 | +2.429 | +2.075 to +2.808 | yes |
| MX-M1 | 5803 | 5798 | 5 | 8187 | 0 | +0.061 | 0.000 to +0.146 | yes |
| CX-C0 | 5817 | 5648 | 170 | 8021 | 1 | +2.063 | +1.733 to +2.417 | yes |
| CX-C2 | 5817 | 5812 | 5 | 8187 | 0 | +0.061 | 0.000 to +0.146 | yes |
| CF-CX | 5817 | 5817 | 2 | 8188 | 2 | 0.000 | -0.049 to +0.049 | yes |
| MF-MX | 5803 | 5803 | 2 | 8188 | 2 | 0.000 | -0.049 to +0.049 | yes |
| interaction | — | — | — | — | — | 0.000 | 0.000 to 0.000 | yes |

Positive differences favor the left arm. Interaction is (CL − CX) − (ML − MX). Marginal two-sided 95% intervals come from 50,000 device-cluster resamples. Sparse marks a stratum with fewer than twelve positive or twelve negative device changes. An all-tie bootstrap interval does not certify no harm.

### Registered comparisons

| Regime | Contrast | Δ pp | Min Δ | Adjusted lower | Must exceed | Decision | Convolution lower | Agrees |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| structured | CL-CX | +0.024 | 1 | -1.647 | 0 | Miss | -1.647 | Yes |
| structured | CL-CF | +0.024 | — | -1.521 | 0 | Miss | -1.521 | Yes |
| structured | CL-C0 | +2.087 | 3 | -1.131 | 0 | Miss | -1.131 | Yes |
| structured | CL-C1 | -0.061 | — | -2.199 | 0 | Miss | -2.199 | Yes |
| structured | CL-C2 | +0.085 | — | -1.647 | 0 | Miss | -1.647 | Yes |
| structured | CL-M0 | +2.625 | — | +1.843 | 0 | Pass | +1.843 | Yes |
| structured | CL-M1 | +0.256 | — | -0.317 | 0 | Miss | -0.317 | Yes |
| structured | CL-ML | +0.171 | — | -0.391 | 0 | Miss | -0.391 | Yes |
| structured | interaction | 0.000 | — | -3.042 | 0 | Miss | -3.042 | Yes |
| structured | ML-MX * | +0.024 | — | -1.647 | 0 | Miss | -1.647 | Yes |
| structured | ML-MF * | +0.024 | — | -1.521 | 0 | Miss | -1.521 | Yes |
| healthy | CL-CX | -0.073 | — | -0.457 | -0.5 | Pass | -0.457 | Yes |
| healthy | CL-M0 | -0.635 | — | -1.465 | -1 | Miss | -1.465 | Yes |
| persistent | CL-M0 | +5.208 | — | +2.995 | -2 | Pass | +2.995 | Yes |
| random | CL-M0 | +2.409 | — | +0.456 | -2 | Pass | +0.456 | Yes |
| scene | CL-M0 | +4.492 | — | +2.344 | -2 | Pass | +2.344 | Yes |

Asterisks mark the two explanatory mapper comparisons. Each lower tail uses 0.05 / 32, including both panels and both explanatory tests. The sparse safeguard can widen a bound. Convolution recomputes the empirical bootstrap distribution as a sensitivity check. Decisions use the locked draws and unrounded values.

### Generalisation and controls

| Population | N | Units | CL | CX | Rescued | Lost | Δ pp | 95% interval | vs CF | vs C0 | vs M0 | vs ML |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Structured | 8192 | 1024 | 5819 | 5817 | 4 | 2 | +0.024 | -0.037 to +0.085 | +0.024 | +2.087 | +2.625 | +0.171 |
| Row edits | 4096 | 512 | 2931 | 2929 | 3 | 1 | +0.049 | -0.049 to +0.146 | +0.024 | +2.905 | +3.296 | +0.439 |
| Column edits | 4096 | 512 | 2888 | 2888 | 1 | 1 | 0.000 | -0.073 to +0.073 | +0.024 | +1.270 | +1.953 | -0.098 |
| Held-out layout | 1024 | 1024 | 918 | 918 | 5 | 5 | 0.000 | -0.586 to +0.586 | -0.098 | +3.711 | +4.199 | +0.098 |
| Transfer rows | 512 | 512 | 460 | 458 | 4 | 2 | +0.391 | -0.586 to +1.367 | 0.000 | +6.836 | +7.031 | 0.000 |
| Transfer columns | 512 | 512 | 458 | 460 | 1 | 3 | -0.391 | -1.172 to +0.391 | -0.195 | +0.586 | +1.367 | +0.195 |
| Healthy | 4096 | 4096 | 2967 | 2970 | 2 | 5 | -0.073 | -0.195 to +0.049 | +0.024 | +0.244 | -0.635 | -0.562 |
| Retained | 1536 | 1536 | 1072 | 1072 | 0 | 0 | 0.000 | 0.000 to 0.000 | 0.000 | +0.911 | +5.208 | +1.693 |
| Random replacement | 1536 | 1536 | 1028 | 1028 | 0 | 0 | 0.000 | 0.000 to 0.000 | 0.000 | +3.646 | +2.409 | -0.716 |
| Wall opening | 1536 | 1536 | 1081 | 1080 | 1 | 0 | +0.065 | 0.000 to +0.195 | 0.000 | +2.083 | +4.492 | +1.432 |
| Missing walls | 192 | 192 | 0 | 0 | 0 | 0 | 0.000 | 0.000 to 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |

Left wins, right wins, rescues, losses and intervals refer to CL against CX. The final columns give CL differences in percentage points. Transfer uses one secondary layout per structured device. The row and column subsets partition their parent cohorts. They are never added to the main denominator.

### One-move budget across all conditions

| Arm | Episodes | Moves | Changes | Of these, late | Max changes | Max moves | Probes | Max probes | Calls | Max calls per move |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C0 | 18112 | 844706 | 0 | 0 | 0 | 60 | 2132 | 2 | 901440 | 2 |
| C1 | 18112 | 839125 | 665 | 0 | 1 | 60 | 2133 | 2 | 879979 | 2 |
| C2 | 18112 | 839518 | 665 | 0 | 1 | 60 | 2140 | 2 | 882780 | 2 |
| CX | 18112 | 839294 | 718 | 0 | 1 | 60 | 2140 | 2 | 881796 | 2 |
| CF | 18112 | 839533 | 1056 | 338 | 1 | 60 | 2140 | 2 | 882035 | 2 |
| CL | 18112 | 839520 | 1056 | 338 | 1 | 60 | 2140 | 2 | 882022 | 2 |
| M0 | 18112 | 845991 | 0 | 0 | 0 | 60 | 0 | 0 | 0 | 0 |
| M1 | 18112 | 839567 | 870 | 0 | 1 | 60 | 0 | 0 | 0 | 0 |
| MX | 18112 | 839494 | 885 | 0 | 1 | 60 | 0 | 0 | 0 | 0 |
| MF | 18112 | 839732 | 1231 | 346 | 1 | 60 | 0 | 0 | 0 | 0 |
| ML | 18112 | 839719 | 1231 | 346 | 1 | 60 | 0 | 0 | 0 | 0 |

Each arm ran once on all 18,112 paired tasks. Maxima for changes, moves and probes are per episode. A change replaces the proposal within the ordinary move limit. The late count excludes earlier repeat and alternating turns. Calls include the original proposal cost even when the guard intervenes.

### Timing and action costs

| Base | Opportunity | N | Parent misses | Rescued | Lost | vs left + | vs left − | Blocked | Left blocked | Novel | No next | Δ moves | Δ pickups |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C | Repeat first | 378 | 207 | 0 | 0 | 0 | 0 | 124 | 124 | 251 | 0 | 0 | 0 |
| C | Cycle first | 7 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 0 | 0 | 0 |
| C | Late first | 103 | 53 | 4 | 2 | 2 | 0 | 9 | 18 | 68 | 4 | 29 | 2 |
| C | actual return | 103 | 53 | 4 | 2 | 2 | 0 | 9 | 18 | 68 | 4 | 29 | 2 |
| C | alias | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C | different command | 47 | 28 | 2 | 0 | 2 | 0 | 1 | 10 | 31 | 2 | 4 | 2 |
| C | displaced later guard | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C | full match | 103 | 53 | 4 | 2 | 2 | 0 | 9 | 18 | 68 | 4 | 29 | 2 |
| C | last ten commands | 19 | 18 | 0 | 0 | 0 | 0 | 1 | 2 | 7 | 4 | 0 | 0 |
| C | on fourth bit | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C | previously untriggered | 103 | 53 | 4 | 2 | 2 | 0 | 9 | 18 | 68 | 4 | 29 | 2 |
| C | repeated proposal | 103 | 53 | 4 | 2 | 2 | 0 | 9 | 18 | 68 | 4 | 29 | 2 |
| C | same command | 56 | 25 | 2 | 2 | 0 | 0 | 8 | 8 | 37 | 2 | 25 | 0 |
| C | untried exit | 102 | 52 | 4 | 2 | 2 | 0 | 9 | 18 | 68 | 4 | 29 | 2 |
| M | Repeat first | 428 | 234 | 0 | 0 | 0 | 0 | 125 | 125 | 300 | 0 | 0 | 0 |
| M | Cycle first | 7 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 0 | 0 | 0 |
| M | Late first | 105 | 54 | 4 | 2 | 2 | 0 | 10 | 19 | 68 | 6 | 31 | 2 |
| M | actual return | 105 | 54 | 4 | 2 | 2 | 0 | 10 | 19 | 68 | 6 | 31 | 2 |
| M | alias | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| M | different command | 48 | 30 | 2 | 0 | 2 | 0 | 1 | 10 | 30 | 3 | 4 | 2 |
| M | displaced later guard | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| M | full match | 105 | 54 | 4 | 2 | 2 | 0 | 10 | 19 | 68 | 6 | 31 | 2 |
| M | last ten commands | 22 | 21 | 0 | 0 | 0 | 0 | 3 | 4 | 8 | 6 | 0 | 0 |
| M | on fourth bit | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| M | previously untriggered | 105 | 54 | 4 | 2 | 2 | 0 | 10 | 19 | 68 | 6 | 31 | 2 |
| M | repeated proposal | 105 | 54 | 4 | 2 | 2 | 0 | 10 | 19 | 68 | 6 | 31 | 2 |
| M | same command | 57 | 24 | 2 | 2 | 0 | 0 | 9 | 9 | 38 | 3 | 27 | 0 |
| M | untried exit | 104 | 53 | 4 | 2 | 2 | 0 | 10 | 19 | 68 | 6 | 31 | 2 |

The first three rows per controller partition paid turns. Following rows describe overlapping subsets of late turns. Novel means the next observed patch had never appeared on that route. Changes are relative to the parent CX or MX.

### Four commands from the identical history

| Population | Arm | Late turns | Parent misses | Actual wins | Parent wins | Any wins | All fail | Net | Possible extra | Upper Δ pp |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Structured | CL | 103 | 53 | 52 | 50 | 57 | 46 | 2 | 7 | +0.085 |
| Structured | ML | 105 | 54 | 53 | 51 | 58 | 47 | 2 | 7 | +0.085 |
| Held-out layout | CL | 109 | 26 | 83 | 83 | 89 | 20 | 0 | 6 | +0.586 |
| Held-out layout | ML | 108 | 28 | 79 | 80 | 86 | 22 | -1 | 6 | +0.586 |
| Healthy | CL | 53 | 18 | 32 | 35 | 37 | 16 | -3 | 2 | +0.049 |
| Healthy | ML | 59 | 21 | 35 | 38 | 40 | 19 | -3 | 2 | +0.049 |
| Retained | CL | 21 | 8 | 13 | 13 | 13 | 8 | 0 | 0 | 0.000 |
| Retained | ML | 21 | 10 | 12 | 11 | 12 | 9 | 1 | 1 | +0.065 |
| Random replacement | CL | 26 | 13 | 13 | 13 | 14 | 12 | 0 | 1 | +0.065 |
| Random replacement | ML | 27 | 14 | 13 | 13 | 14 | 13 | 0 | 1 | +0.065 |
| Wall opening | CL | 26 | 12 | 15 | 14 | 15 | 11 | 1 | 1 | +0.065 |
| Wall opening | ML | 26 | 12 | 16 | 14 | 16 | 10 | 2 | 2 | +0.130 |
| Missing walls | CL | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 |
| Missing walls | ML | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 |

Any wins counts opportunities with at least one successful continuation among four legal actions, including the original proposal. Possible extra counts parent misses that could be won with hindsight. The reviewer may defer to the parent on other missions. These are finite limits for the recorded opportunities with the fixed continuation.

### C routes on the primary maps

99 devices reached 103 late turns. The observed upper bound from parent losses alone was 0.647 pp. Its descriptive one-sided 97.5% device upper limit was 1.581 pp.

Of 2,375 parent timeouts, 851 had fewer than four pickups, 59 had four with an earlier intervention and no late turn, 53 had a late turn available, and 1,412 had four with no intervention by either rule.

| Parent timeout | Count | Feasible at four | No further view | Feasible and no view | Never seen anytime | In-time view | No more moves |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| reached | 53 | 46 | 45 | 40 | 43 | 0 | 0 |
| spent | 59 | 38 | 49 | 30 | 45 | 2 | 3 |
| unreached | 1412 | 994 | 1127 | 801 | 1023 | 49 | 39 |

| Timing at late turns | Minimum | Median | Maximum |
| --- | ---: | ---: | ---: |
| changed move | 12 | 38 | 60 |
| delay | 1 | 6 | 44 |
| fourth move | 9 | 24 | 55 |
| gap | 2 | 4 | 26 |
| slack | -16 | 8 | 43 |

| Late turns | Count | Parent wins | Wins | Rescued | Lost | Viable | Closer | Blocked | Visible next | Possible extra |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 103 | 50 | 52 | 4 | 2 | 77 | 43 | 9 | 1 | 7 |
| blocked | 9 | 3 | 3 | 0 | 0 | 8 | 0 | 9 | 0 | 0 |
| closer | 43 | 18 | 21 | 3 | 0 | 31 | 43 | 0 | 1 | 4 |
| expired | 26 | 0 | 0 | 0 | 0 | 0 | 12 | 1 | 0 | 0 |
| familiar full | 103 | 50 | 52 | 4 | 2 | 77 | 43 | 9 | 1 | 7 |
| farther | 51 | 29 | 28 | 1 | 2 | 38 | 0 | 0 | 0 | 3 |
| goal seen before | 13 | 8 | 8 | 0 | 0 | 10 | 4 | 0 | 0 | 1 |
| goal unknown | 90 | 42 | 44 | 4 | 2 | 67 | 39 | 9 | 1 | 6 |
| proposal tried | 103 | 50 | 52 | 4 | 2 | 77 | 43 | 9 | 1 | 7 |
| same place | 103 | 50 | 52 | 4 | 2 | 77 | 43 | 9 | 1 | 7 |
| viable | 77 | 50 | 52 | 4 | 2 | 77 | 31 | 8 | 1 | 7 |

### M routes on the primary maps

102 devices reached 105 late turns. The observed upper bound from parent losses alone was 0.659 pp. Its descriptive one-sided 97.5% device upper limit was 1.599 pp.

Of 2,389 parent timeouts, 853 had fewer than four pickups, 79 had four with an earlier intervention and no late turn, 54 had a late turn available, and 1,403 had four with no intervention by either rule.

| Parent timeout | Count | Feasible at four | No further view | Feasible and no view | Never seen anytime | In-time view | No more moves |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| reached | 54 | 49 | 46 | 42 | 44 | 0 | 0 |
| spent | 79 | 53 | 67 | 43 | 60 | 2 | 2 |
| unreached | 1403 | 985 | 1124 | 798 | 1021 | 50 | 40 |

| Timing at late turns | Minimum | Median | Maximum |
| --- | ---: | ---: | ---: |
| changed move | 12 | 38 | 60 |
| delay | 1 | 6 | 44 |
| fourth move | 9 | 25 | 55 |
| gap | 2 | 4 | 26 |
| slack | -17 | 11 | 43 |

| Late turns | Count | Parent wins | Wins | Rescued | Lost | Viable | Closer | Blocked | Visible next | Possible extra |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 105 | 51 | 53 | 4 | 2 | 77 | 41 | 10 | 1 | 7 |
| blocked | 10 | 3 | 3 | 0 | 0 | 7 | 0 | 10 | 0 | 0 |
| closer | 41 | 18 | 21 | 3 | 0 | 31 | 41 | 0 | 1 | 4 |
| expired | 28 | 0 | 0 | 0 | 0 | 0 | 10 | 3 | 0 | 0 |
| familiar full | 105 | 51 | 53 | 4 | 2 | 77 | 41 | 10 | 1 | 7 |
| farther | 54 | 30 | 29 | 1 | 2 | 39 | 0 | 0 | 0 | 3 |
| goal seen before | 14 | 8 | 8 | 0 | 0 | 10 | 3 | 0 | 0 | 1 |
| goal unknown | 91 | 43 | 45 | 4 | 2 | 67 | 38 | 10 | 1 | 6 |
| proposal tried | 105 | 51 | 53 | 4 | 2 | 77 | 41 | 10 | 1 | 7 |
| same place | 105 | 51 | 53 | 4 | 2 | 77 | 41 | 10 | 1 | 7 |
| viable | 77 | 51 | 53 | 4 | 2 | 77 | 31 | 7 | 1 | 7 |

### Advice and overlap

The complete CL and ML observation and command traces matched on 6,778 of 8,192 primary tasks. Relative to their own parents, the controllers shared 4 rescues and 2 losses. CL alone rescued 0 and lost 0. ML alone rescued 0 and lost 0.

Feasible means a shortest path to the remaining item still fit the deadline. Slack is the number of unused commands beyond that path at the decision. A visible item within range need not be accessible by a direct move. Physical motion, position and post-run branch outcomes are evaluator-only.

| Change from own parent | Shared | Also identical histories and turn | CL only | ML only |
| --- | ---: | ---: | ---: | ---: |
| Rescued | 4 | 4 | 0 | 0 |
| Lost | 2 | 2 | 0 | 0 |

Identical means CX matched MX and CL matched ML over their respective complete observation and issued-command traces, with the same move, proposal and substitution. Reset advice is excluded from these trace digests.

### When does a mission qualify?

This supplementary review follows only the existing CX and MX paths. Each row counts missions meeting every condition so far at a single decision. We stop before an earlier intervention and count each mission once per row. The last column counts initially feasible timeouts with enough moves left when they first reached that row. No alternate policy is scored.

| CX path | Reached | Parent win | Timeout, viable at four | Timeout, too late at four | Timeout, still viable |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fourth pickup | 7341 | 5817 | 1078 | 446 | 1078 |
| Has a next decision | 7299 | 5817 | 1078 | 404 | 1078 |
| Recovery still free | 7067 | 5641 | 1040 | 386 | 1040 |
| Last item out of view | 5417 | 4016 | 1040 | 361 | 1040 |
| At least three apparent exits | 4946 | 3589 | 1037 | 320 | 1001 |
| Different preceding wall view | 4946 | 3589 | 1037 | 320 | 1001 |
| Matching junction seen before | 3113 | 1870 | 1009 | 234 | 801 |
| Still in the three-key bank | 2577 | 1563 | 833 | 181 | 594 |
| Proposal already tried | 103 | 50 | 46 | 7 | 27 |

| MX path | Reached | Parent win | Timeout, viable at four | Timeout, too late at four | Timeout, still viable |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fourth pickup | 7339 | 5803 | 1087 | 449 | 1087 |
| Has a next decision | 7297 | 5803 | 1087 | 407 | 1087 |
| Recovery still free | 7021 | 5604 | 1034 | 383 | 1034 |
| Last item out of view | 5379 | 3986 | 1034 | 359 | 1034 |
| At least three apparent exits | 4912 | 3561 | 1031 | 320 | 998 |
| Different preceding wall view | 4912 | 3561 | 1031 | 320 | 998 |
| Matching junction seen before | 3095 | 1854 | 1005 | 236 | 795 |
| Still in the three-key bank | 2562 | 1546 | 833 | 183 | 595 |
| Proposal already tried | 105 | 51 | 49 | 5 | 26 |

The fourth-pickup row includes pickups on the final move. Later rows require an available decision. Matching walls can occur at different cells. The historical-key check uses an unlimited log only in this review. The deployed guard retains three keys. Feasibility uses the true static board and remaining item, both hidden from the controller.

## Internal repeat

4 of 14 required comparisons passed. 12,678 of 14,848 donors finished. 983 sent an abstention. All assigned missions remain in the denominator.

Seal `662fb0233c3ec74a3b6ffe56ae81805123e8df41fc66afc9f1435e12a7295323`

### Primary outcomes

| Arm | Wins | Success | Timeouts | Paid | Repeat | Cycle | Late | Lost base wins | Base already won |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C0 | 5739 | 70.06% | 2453 | 0 | 0 | 0 | 0 | 0 | 0 |
| C1 | 5878 | 71.75% | 2314 | 337 | 0 | 0 | 0 | 0 | 4 |
| C2 | 5868 | 71.63% | 2324 | 337 | 0 | 0 | 0 | 0 | 4 |
| CX | 5869 | 71.64% | 2323 | 341 | 337 | 4 | 0 | 0 | 4 |
| CF | 5875 | 71.72% | 2317 | 522 | 337 | 4 | 181 | 3 | 48 |
| CL | 5878 | 71.75% | 2314 | 522 | 337 | 4 | 181 | 4 | 48 |
| M0 | 5737 | 70.03% | 2455 | 0 | 0 | 0 | 0 | 0 | 0 |
| M1 | 5859 | 71.52% | 2333 | 312 | 0 | 0 | 0 | 0 | 1 |
| MX | 5860 | 71.53% | 2332 | 316 | 312 | 4 | 0 | 0 | 1 |
| MF | 5864 | 71.58% | 2328 | 485 | 312 | 4 | 169 | 5 | 42 |
| ML | 5867 | 71.62% | 2325 | 485 | 312 | 4 | 169 | 6 | 42 |

Repeat and cycle are reason codes for the combined rules. C1, C2 and M1 record their fallback type instead. Base means the corresponding unguarded controller. A paid command on a base win measures exposure to disruption.

| Arm | Mean moves | Mean pickups | Blocked | Calls | Probes | Agreement at turn | Changed next patch | Post-turn wins | Mask accuracy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C0 | 44.157 | 4.462 | 20258 | 382658 | 958 | 0 | 0 | 0 | 100.00% |
| C1 | 43.818 | 4.578 | 8240 | 370591 | 964 | 204 | 216 | 143 | 100.00% |
| C2 | 43.828 | 4.567 | 9501 | 371915 | 966 | 204 | 192 | 133 | 100.00% |
| CX | 43.824 | 4.568 | 9502 | 371881 | 966 | 204 | 195 | 134 | 100.00% |
| CF | 43.817 | 4.569 | 9601 | 371822 | 966 | 204 | 276 | 184 | 100.00% |
| CL | 43.81 | 4.569 | 9560 | 371764 | 966 | 204 | 317 | 187 | 100.00% |
| M0 | 44.144 | 4.467 | 19489 | 0 | 0 | 0 | 0 | 0 | 100.00% |
| M1 | 43.852 | 4.573 | 8600 | 0 | 0 | 0 | 193 | 123 | 100.00% |
| MX | 43.847 | 4.574 | 8601 | 0 | 0 | 0 | 196 | 124 | 100.00% |
| MF | 43.841 | 4.574 | 8694 | 0 | 0 | 0 | 271 | 169 | 100.00% |
| ML | 43.832 | 4.575 | 8655 | 0 | 0 | 0 | 310 | 172 | 100.00% |

Mask accuracy is conditional on an identified mask. An immediate patch change can reflect a pickup or event. A first-time patch counts separately in the trigger review.

### Primary paired effects

| Comparison | Left wins | Right wins | Rescued | Tied | Lost | Δ pp | 95% interval | Sparse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| CL-CX | 5878 | 5869 | 13 | 8175 | 4 | +0.110 | +0.012 to +0.208 | yes |
| CL-CF | 5878 | 5875 | 4 | 8187 | 1 | +0.037 | -0.012 to +0.098 | yes |
| CL-C0 | 5878 | 5739 | 143 | 8045 | 4 | +1.697 | +1.404 to +2.002 | yes |
| CL-C1 | 5878 | 5878 | 26 | 8140 | 26 | 0.000 | -0.183 to +0.183 | yes |
| CL-C2 | 5878 | 5868 | 14 | 8174 | 4 | +0.122 | +0.024 to +0.232 | yes |
| CL-M0 | 5878 | 5737 | 253 | 7827 | 112 | +1.721 | +1.257 to +2.185 | no |
| CL-M1 | 5878 | 5859 | 135 | 7941 | 116 | +0.232 | -0.146 to +0.610 | no |
| CL-MX | 5878 | 5860 | 134 | 7942 | 116 | +0.220 | -0.159 to +0.598 | no |
| CL-MF | 5878 | 5864 | 127 | 7952 | 113 | +0.171 | -0.208 to +0.549 | no |
| CL-ML | 5878 | 5867 | 123 | 7957 | 112 | +0.134 | -0.232 to +0.500 | no |
| ML-MX | 5867 | 5860 | 13 | 8173 | 6 | +0.085 | -0.012 to +0.195 | yes |
| ML-MF | 5867 | 5864 | 4 | 8187 | 1 | +0.037 | -0.012 to +0.098 | yes |
| ML-M0 | 5867 | 5737 | 136 | 8050 | 6 | +1.587 | +1.294 to +1.892 | yes |
| MX-M0 | 5860 | 5737 | 123 | 8069 | 0 | +1.501 | +1.221 to +1.794 | yes |
| MX-M1 | 5860 | 5859 | 1 | 8191 | 0 | +0.012 | 0.000 to +0.037 | yes |
| CX-C0 | 5869 | 5739 | 130 | 8062 | 0 | +1.587 | +1.306 to +1.880 | yes |
| CX-C2 | 5869 | 5868 | 1 | 8191 | 0 | +0.012 | 0.000 to +0.037 | yes |
| CF-CX | 5875 | 5869 | 9 | 8180 | 3 | +0.073 | -0.012 to +0.159 | yes |
| MF-MX | 5864 | 5860 | 9 | 8178 | 5 | +0.049 | -0.037 to +0.134 | yes |
| interaction | — | — | — | — | — | +0.024 | 0.000 to +0.061 | yes |

Positive differences favor the left arm. Interaction is (CL − CX) − (ML − MX). Marginal two-sided 95% intervals come from 50,000 device-cluster resamples. Sparse marks a stratum with fewer than twelve positive or twelve negative device changes. An all-tie bootstrap interval does not certify no harm.

### Registered comparisons

| Regime | Contrast | Δ pp | Min Δ | Adjusted lower | Must exceed | Decision | Convolution lower | Agrees |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| structured | CL-CX | +0.110 | 1 | -1.736 | 0 | Miss | -1.736 | Yes |
| structured | CL-CF | +0.037 | — | -1.584 | 0 | Miss | -1.584 | Yes |
| structured | CL-C0 | +1.697 | 3 | -1.360 | 0 | Miss | -1.360 | Yes |
| structured | CL-C1 | 0.000 | — | -2.464 | 0 | Miss | -2.464 | Yes |
| structured | CL-C2 | +0.122 | — | -1.736 | 0 | Miss | -1.736 | Yes |
| structured | CL-M0 | +1.721 | — | +1.025 | 0 | Pass | +1.025 | Yes |
| structured | CL-M1 | +0.232 | — | -0.342 | 0 | Miss | -0.342 | Yes |
| structured | CL-ML | +0.134 | — | -0.427 | 0 | Miss | -0.427 | Yes |
| structured | interaction | +0.024 | — | -3.042 | 0 | Miss | -3.042 | Yes |
| structured | ML-MX * | +0.085 | — | -1.826 | 0 | Miss | -1.826 | Yes |
| structured | ML-MF * | +0.037 | — | -1.584 | 0 | Miss | -1.584 | Yes |
| healthy | CL-CX | -0.098 | — | -0.611 | -0.5 | Miss | -0.611 | Yes |
| healthy | CL-M0 | -0.732 | — | -1.538 | -1 | Miss | -1.538 | Yes |
| persistent | CL-M0 | +3.320 | — | +1.237 | -2 | Pass | +1.237 | Yes |
| random | CL-M0 | +3.971 | — | +1.888 | -2 | Pass | +1.823 | Yes |
| scene | CL-M0 | +2.279 | — | +0.391 | -2 | Pass | +0.326 | Yes |

Asterisks mark the two explanatory mapper comparisons. Each lower tail uses 0.05 / 32, including both panels and both explanatory tests. The sparse safeguard can widen a bound. Convolution recomputes the empirical bootstrap distribution as a sensitivity check. Decisions use the locked draws and unrounded values.

### Generalisation and controls

| Population | N | Units | CL | CX | Rescued | Lost | Δ pp | 95% interval | vs CF | vs C0 | vs M0 | vs ML |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Structured | 8192 | 1024 | 5878 | 5869 | 13 | 4 | +0.110 | +0.012 to +0.208 | +0.037 | +1.697 | +1.721 | +0.134 |
| Row edits | 4096 | 512 | 2958 | 2953 | 6 | 1 | +0.122 | 0.000 to +0.269 | 0.000 | +2.539 | +2.051 | -0.122 |
| Column edits | 4096 | 512 | 2920 | 2916 | 7 | 3 | +0.098 | -0.049 to +0.244 | +0.073 | +0.854 | +1.392 | +0.391 |
| Held-out layout | 1024 | 1024 | 922 | 921 | 1 | 0 | +0.098 | 0.000 to +0.293 | +0.098 | +1.660 | +2.441 | +0.586 |
| Transfer rows | 512 | 512 | 460 | 459 | 1 | 0 | +0.195 | 0.000 to +0.586 | +0.195 | +2.344 | +2.930 | +0.586 |
| Transfer columns | 512 | 512 | 462 | 462 | 0 | 0 | 0.000 | 0.000 to 0.000 | 0.000 | +0.977 | +1.953 | +0.586 |
| Healthy | 4096 | 4096 | 2991 | 2995 | 5 | 9 | -0.098 | -0.269 to +0.073 | -0.049 | -0.049 | -0.732 | -0.659 |
| Retained | 1536 | 1536 | 1091 | 1092 | 1 | 2 | -0.065 | -0.326 to +0.130 | 0.000 | +0.456 | +3.320 | +0.846 |
| Random replacement | 1536 | 1536 | 1067 | 1067 | 0 | 0 | 0.000 | 0.000 to 0.000 | 0.000 | +6.771 | +3.971 | -0.130 |
| Wall opening | 1536 | 1536 | 1100 | 1100 | 1 | 1 | 0.000 | -0.195 to +0.195 | 0.000 | +1.367 | +2.279 | +0.716 |
| Missing walls | 192 | 192 | 2 | 2 | 0 | 0 | 0.000 | 0.000 to 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |

Left wins, right wins, rescues, losses and intervals refer to CL against CX. The final columns give CL differences in percentage points. Transfer uses one secondary layout per structured device. The row and column subsets partition their parent cohorts. They are never added to the main denominator.

### One-move budget across all conditions

| Arm | Episodes | Moves | Changes | Of these, late | Max changes | Max moves | Probes | Max probes | Calls | Max calls per move |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C0 | 18112 | 798596 | 0 | 0 | 0 | 60 | 2033 | 2 | 859216 | 2 |
| C1 | 18112 | 792597 | 632 | 0 | 1 | 60 | 2038 | 2 | 836426 | 2 |
| C2 | 18112 | 792846 | 632 | 0 | 1 | 60 | 2040 | 2 | 838243 | 2 |
| CX | 18112 | 792808 | 640 | 0 | 1 | 60 | 2040 | 2 | 838157 | 2 |
| CF | 18112 | 792844 | 1047 | 407 | 1 | 60 | 2040 | 2 | 838066 | 2 |
| CL | 18112 | 792823 | 1047 | 407 | 1 | 60 | 2040 | 2 | 837888 | 2 |
| M0 | 18112 | 797936 | 0 | 0 | 0 | 60 | 0 | 0 | 0 | 0 |
| M1 | 18112 | 792502 | 664 | 0 | 1 | 60 | 0 | 0 | 0 | 0 |
| MX | 18112 | 792468 | 668 | 0 | 1 | 60 | 0 | 0 | 0 | 0 |
| MF | 18112 | 792460 | 1070 | 402 | 1 | 60 | 0 | 0 | 0 | 0 |
| ML | 18112 | 792412 | 1070 | 402 | 1 | 60 | 0 | 0 | 0 | 0 |

Each arm ran once on all 18,112 paired tasks. Maxima for changes, moves and probes are per episode. A change replaces the proposal within the ordinary move limit. The late count excludes earlier repeat and alternating turns. Calls include the original proposal cost even when the guard intervenes.

### Timing and action costs

| Base | Opportunity | N | Parent misses | Rescued | Lost | vs left + | vs left − | Blocked | Left blocked | Novel | No next | Δ moves | Δ pickups |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C | Repeat first | 337 | 204 | 0 | 0 | 0 | 0 | 145 | 145 | 191 | 0 | 0 | 0 |
| C | Cycle first | 4 | 3 | 0 | 0 | 0 | 0 | 1 | 1 | 3 | 0 | 0 | 0 |
| C | Late first | 181 | 137 | 13 | 4 | 4 | 1 | 58 | 99 | 61 | 3 | -117 | 9 |
| C | actual return | 146 | 114 | 13 | 3 | 4 | 1 | 26 | 67 | 58 | 2 | -127 | 10 |
| C | alias | 35 | 23 | 0 | 1 | 0 | 0 | 32 | 32 | 3 | 1 | 10 | -1 |
| C | different command | 81 | 61 | 4 | 3 | 4 | 1 | 25 | 66 | 28 | 1 | -32 | 1 |
| C | displaced later guard | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C | full match | 181 | 137 | 13 | 4 | 4 | 1 | 58 | 99 | 61 | 3 | -117 | 9 |
| C | last ten commands | 41 | 39 | 0 | 1 | 0 | 0 | 15 | 24 | 6 | 3 | 0 | -1 |
| C | on fourth bit | 2 | 1 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 0 | 0 | 0 |
| C | previously untriggered | 181 | 137 | 13 | 4 | 4 | 1 | 58 | 99 | 61 | 3 | -117 | 9 |
| C | repeated proposal | 181 | 137 | 13 | 4 | 4 | 1 | 58 | 99 | 61 | 3 | -117 | 9 |
| C | same command | 100 | 76 | 9 | 1 | 0 | 0 | 33 | 33 | 33 | 2 | -85 | 8 |
| C | untried exit | 181 | 137 | 13 | 4 | 4 | 1 | 58 | 99 | 61 | 3 | -117 | 9 |
| M | Repeat first | 312 | 189 | 0 | 0 | 0 | 0 | 119 | 119 | 192 | 0 | 0 | 0 |
| M | Cycle first | 4 | 3 | 0 | 0 | 0 | 0 | 1 | 1 | 3 | 0 | 0 | 0 |
| M | Late first | 169 | 128 | 13 | 6 | 4 | 1 | 54 | 93 | 59 | 3 | -125 | 7 |
| M | actual return | 137 | 105 | 13 | 5 | 4 | 1 | 25 | 64 | 56 | 2 | -132 | 8 |
| M | alias | 32 | 23 | 0 | 1 | 0 | 0 | 29 | 29 | 3 | 1 | 7 | -1 |
| M | different command | 77 | 58 | 4 | 3 | 4 | 1 | 22 | 61 | 27 | 1 | -44 | 1 |
| M | displaced later guard | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| M | full match | 169 | 128 | 13 | 6 | 4 | 1 | 54 | 93 | 59 | 3 | -125 | 7 |
| M | last ten commands | 35 | 33 | 0 | 1 | 0 | 0 | 15 | 23 | 6 | 3 | 0 | -1 |
| M | on fourth bit | 2 | 1 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 0 | 0 | 0 |
| M | previously untriggered | 169 | 128 | 13 | 6 | 4 | 1 | 54 | 93 | 59 | 3 | -125 | 7 |
| M | repeated proposal | 169 | 128 | 13 | 6 | 4 | 1 | 54 | 93 | 59 | 3 | -125 | 7 |
| M | same command | 92 | 70 | 9 | 3 | 0 | 0 | 32 | 32 | 32 | 2 | -81 | 6 |
| M | untried exit | 169 | 128 | 13 | 6 | 4 | 1 | 54 | 93 | 59 | 3 | -125 | 7 |

The first three rows per controller partition paid turns. Following rows describe overlapping subsets of late turns. Novel means the next observed patch had never appeared on that route. Changes are relative to the parent CX or MX.

### Four commands from the identical history

| Population | Arm | Late turns | Parent misses | Actual wins | Parent wins | Any wins | All fail | Net | Possible extra | Upper Δ pp |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Structured | CL | 181 | 137 | 53 | 44 | 58 | 123 | 9 | 14 | +0.171 |
| Structured | ML | 169 | 128 | 48 | 41 | 55 | 114 | 7 | 14 | +0.171 |
| Held-out layout | CL | 5 | 2 | 4 | 3 | 4 | 1 | 1 | 1 | +0.098 |
| Held-out layout | ML | 6 | 3 | 3 | 3 | 3 | 3 | 0 | 0 | 0.000 |
| Healthy | CL | 121 | 92 | 25 | 29 | 37 | 84 | -4 | 8 | +0.195 |
| Healthy | ML | 122 | 96 | 23 | 26 | 32 | 90 | -3 | 6 | +0.146 |
| Retained | CL | 40 | 28 | 11 | 12 | 14 | 26 | -1 | 2 | +0.130 |
| Retained | ML | 39 | 30 | 9 | 9 | 9 | 30 | 0 | 0 | 0.000 |
| Random replacement | CL | 25 | 18 | 7 | 7 | 8 | 17 | 0 | 1 | +0.065 |
| Random replacement | ML | 32 | 24 | 8 | 8 | 9 | 23 | 0 | 1 | +0.065 |
| Wall opening | CL | 35 | 25 | 10 | 10 | 13 | 22 | 0 | 3 | +0.195 |
| Wall opening | ML | 34 | 27 | 7 | 7 | 8 | 26 | 0 | 1 | +0.065 |
| Missing walls | CL | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 |
| Missing walls | ML | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 |

Any wins counts opportunities with at least one successful continuation among four legal actions, including the original proposal. Possible extra counts parent misses that could be won with hindsight. The reviewer may defer to the parent on other missions. These are finite limits for the recorded opportunities with the fixed continuation.

### C routes on the primary maps

170 devices reached 181 late turns. The observed upper bound from parent losses alone was 1.672 pp. Its descriptive one-sided 97.5% device upper limit was 3.002 pp.

Of 2,323 parent timeouts, 630 had fewer than four pickups, 49 had four with an earlier intervention and no late turn, 137 had a late turn available, and 1,507 had four with no intervention by either rule.

| Parent timeout | Count | Feasible at four | No further view | Feasible and no view | Never seen anytime | In-time view | No more moves |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| reached | 137 | 130 | 122 | 116 | 120 | 12 | 0 |
| spent | 49 | 42 | 41 | 35 | 38 | 2 | 0 |
| unreached | 1507 | 1234 | 1267 | 1041 | 1159 | 73 | 15 |

| Timing at late turns | Minimum | Median | Maximum |
| --- | ---: | ---: | ---: |
| changed move | 16 | 43 | 60 |
| delay | 0 | 15 | 43 |
| fourth move | 7 | 24 | 50 |
| gap | 2 | 8 | 30 |
| slack | -18 | 6 | 38 |

| Late turns | Count | Parent wins | Wins | Rescued | Lost | Viable | Closer | Blocked | Visible next | Possible extra |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| alias | 35 | 12 | 11 | 0 | 1 | 20 | 2 | 32 | 0 | 1 |
| all | 181 | 44 | 53 | 13 | 4 | 124 | 114 | 58 | 0 | 14 |
| blocked | 58 | 15 | 13 | 0 | 2 | 34 | 0 | 58 | 0 | 0 |
| closer | 114 | 22 | 34 | 13 | 1 | 81 | 114 | 0 | 0 | 13 |
| expired | 57 | 0 | 0 | 0 | 0 | 0 | 33 | 24 | 0 | 0 |
| familiar full | 181 | 44 | 53 | 13 | 4 | 124 | 114 | 58 | 0 | 14 |
| farther | 9 | 7 | 6 | 0 | 1 | 9 | 0 | 0 | 0 | 1 |
| goal seen before | 14 | 1 | 2 | 1 | 0 | 8 | 9 | 4 | 0 | 1 |
| goal unknown | 167 | 43 | 51 | 12 | 4 | 116 | 105 | 54 | 0 | 13 |
| proposal tried | 181 | 44 | 53 | 13 | 4 | 124 | 114 | 58 | 0 | 14 |
| same place | 146 | 32 | 42 | 13 | 3 | 104 | 112 | 26 | 0 | 13 |
| viable | 124 | 44 | 53 | 13 | 4 | 124 | 81 | 34 | 0 | 14 |

### M routes on the primary maps

158 devices reached 169 late turns. The observed upper bound from parent losses alone was 1.562 pp. Its descriptive one-sided 97.5% device upper limit was 2.857 pp.

Of 2,332 parent timeouts, 626 had fewer than four pickups, 53 had four with an earlier intervention and no late turn, 128 had a late turn available, and 1,525 had four with no intervention by either rule.

| Parent timeout | Count | Feasible at four | No further view | Feasible and no view | Never seen anytime | In-time view | No more moves |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| reached | 128 | 121 | 114 | 108 | 113 | 10 | 0 |
| spent | 53 | 42 | 42 | 32 | 35 | 3 | 2 |
| unreached | 1525 | 1244 | 1282 | 1044 | 1174 | 77 | 17 |

| Timing at late turns | Minimum | Median | Maximum |
| --- | ---: | ---: | ---: |
| changed move | 16 | 43 | 60 |
| delay | 0 | 15 | 43 |
| fourth move | 7 | 23 | 50 |
| gap | 2 | 8 | 30 |
| slack | -18 | 6 | 38 |

| Late turns | Count | Parent wins | Wins | Rescued | Lost | Viable | Closer | Blocked | Visible next | Possible extra |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| alias | 32 | 9 | 8 | 0 | 1 | 17 | 2 | 29 | 0 | 1 |
| all | 169 | 41 | 48 | 13 | 6 | 118 | 105 | 54 | 0 | 14 |
| blocked | 54 | 11 | 9 | 0 | 2 | 30 | 0 | 54 | 0 | 0 |
| closer | 105 | 22 | 33 | 13 | 2 | 78 | 105 | 0 | 0 | 13 |
| expired | 51 | 0 | 0 | 0 | 0 | 0 | 27 | 24 | 0 | 0 |
| familiar full | 169 | 41 | 48 | 13 | 6 | 118 | 105 | 54 | 0 | 14 |
| farther | 10 | 8 | 6 | 0 | 2 | 10 | 0 | 0 | 0 | 1 |
| goal seen before | 12 | 2 | 2 | 1 | 1 | 8 | 7 | 4 | 0 | 1 |
| goal unknown | 157 | 39 | 46 | 12 | 5 | 110 | 98 | 50 | 0 | 13 |
| proposal tried | 169 | 41 | 48 | 13 | 6 | 118 | 105 | 54 | 0 | 14 |
| same place | 137 | 32 | 40 | 13 | 5 | 101 | 103 | 25 | 0 | 13 |
| viable | 118 | 41 | 48 | 13 | 6 | 118 | 78 | 30 | 0 | 14 |

### Advice and overlap

The complete CL and ML observation and command traces matched on 6,897 of 8,192 primary tasks. Relative to their own parents, the controllers shared 13 rescues and 4 losses. CL alone rescued 0 and lost 0. ML alone rescued 0 and lost 2.

Feasible means a shortest path to the remaining item still fit the deadline. Slack is the number of unused commands beyond that path at the decision. A visible item within range need not be accessible by a direct move. Physical motion, position and post-run branch outcomes are evaluator-only.

| Change from own parent | Shared | Also identical histories and turn | CL only | ML only |
| --- | ---: | ---: | ---: | ---: |
| Rescued | 13 | 11 | 0 | 0 |
| Lost | 4 | 4 | 0 | 2 |

Identical means CX matched MX and CL matched ML over their respective complete observation and issued-command traces, with the same move, proposal and substitution. Reset advice is excluded from these trace digests.

### When does a mission qualify?

This supplementary review follows only the existing CX and MX paths. Each row counts missions meeting every condition so far at a single decision. We stop before an earlier intervention and count each mission once per row. The last column counts initially feasible timeouts with enough moves left when they first reached that row. No alternate policy is scored.

| CX path | Reached | Parent win | Timeout, viable at four | Timeout, too late at four | Timeout, still viable |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fourth pickup | 7562 | 5869 | 1406 | 287 | 1406 |
| Has a next decision | 7547 | 5869 | 1406 | 272 | 1406 |
| Recovery still free | 7364 | 5735 | 1364 | 265 | 1364 |
| Last item out of view | 5927 | 4308 | 1364 | 255 | 1363 |
| At least three apparent exits | 5475 | 3911 | 1349 | 215 | 1292 |
| Different preceding wall view | 5473 | 3909 | 1349 | 215 | 1292 |
| Matching junction seen before | 3489 | 2046 | 1300 | 143 | 1073 |
| Still in the three-key bank | 2907 | 1727 | 1061 | 119 | 840 |
| Proposal already tried | 181 | 44 | 130 | 7 | 80 |

| MX path | Reached | Parent win | Timeout, viable at four | Timeout, too late at four | Timeout, still viable |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fourth pickup | 7566 | 5860 | 1407 | 299 | 1407 |
| Has a next decision | 7547 | 5860 | 1407 | 280 | 1407 |
| Recovery still free | 7372 | 5736 | 1365 | 271 | 1365 |
| Last item out of view | 5926 | 4302 | 1365 | 259 | 1364 |
| At least three apparent exits | 5472 | 3905 | 1349 | 218 | 1299 |
| Different preceding wall view | 5470 | 3903 | 1349 | 218 | 1299 |
| Matching junction seen before | 3489 | 2037 | 1305 | 147 | 1077 |
| Still in the three-key bank | 2893 | 1712 | 1058 | 123 | 838 |
| Proposal already tried | 169 | 41 | 121 | 7 | 77 |

The fourth-pickup row includes pickups on the final move. Later rows require an available decision. Matching walls can occur at different cells. The historical-key check uses an unlimited log only in this review. The deployed guard retains three keys. Feasibility uses the true static board and remaining item, both hidden from the controller.

## CPU and validation

| Panel | Tasks | Episodes | Commands | Late-arm commands | Run h | Replay h | Run MiB | Replay MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Confirmation | 18112 | 199232 | 9246199 | 3358504 | 1.369 | 1.15 | 59.1 | 61.91 |
| Internal repeat | 18112 | 199232 | 8730292 | 3170539 | 1.348 | 1.12 | 59.04 | 61.71 |

Hours sum per-shard elapsed seconds across workers. They measure neither wall time nor summed CPU instruction time. MiB values are peak working sets of individual simulation workers.

| Arm | Calls timed | p50 μs | p95 μs | p99 μs | Max μs |
| --- | ---: | ---: | ---: | ---: | ---: |
| C0 | 1044 | 424.35 | 600.045 | 910.298 | 2273.3 |
| C1 | 1044 | 465.3 | 707.605 | 1399.748 | 4695.6 |
| C2 | 1044 | 449.8 | 628.815 | 876.414 | 2152.2 |
| CF | 1088 | 502.0 | 693.45 | 1047.584 | 2741.6 |
| CL | 1088 | 493.35 | 698.53 | 1039.378 | 3736.0 |
| CX | 1044 | 449.65 | 641.505 | 766.922 | 1499.5 |
| M0 | 1168 | 262.8 | 390.015 | 772.173 | 2606.7 |
| M1 | 1168 | 318.3 | 441.33 | 684.249 | 1689.0 |
| MF | 1168 | 349.35 | 485.385 | 713.961 | 2044.3 |
| ML | 1168 | 354.55 | 477.925 | 635.642 | 1327.4 |
| MX | 1168 | 321.45 | 495.62 | 711.892 | 1539.8 |
| transition | 1088 | 59.3 | 82.53 | 200.605 | 2061.8 |

One warm run and four timed passes on the historical fixtures. See [engineering details](../ENGINEERING.md).

## Audit files

[Paired comparisons](comparisons.csv) · [Every late turn](late-turns.csv) · [Matched primary turns](matched-turns.csv) · [Independent unit totals](units.csv.gz) · [Reproduction](../REPRODUCE.md)
