# The late turn helped a few missions and missed the target

**Keep the original mapper M0 as the reference.** On two fresh panels, the selected late-search rule added **2 and 9 net wins** over the previous detector. Each panel required at least 82. The advised receiver passed **5 of 14** required comparisons on confirmation and **4 of 14** on the internal repeat. Both panels required all 14. No controller was promoted.

[Inspect a route](studio/index.html) · [All measured effects](reports/RESULTS.md) · [Protocol](PROTOCOL.md) · [Reproduction](REPRODUCE.md)

![Actual and hindsight gains compared with the 82-win target](reports/timing-limit.svg)

## What changed

The original repeat and alternating-cycle rules have first choice of the one recovery command. If the move is still available after four observed pickups, CL can act on a familiar junction when no crystal is visible. It requires at least three apparent exits, a 5 × 5 wall view matching one of three remembered junctions, a different preceding wall view and a proposal previously tried there. It then selects the least recently attempted apparent alternative, preferring untried ones. A blocked attempt still spends the move. The same 32 bytes hold both earlier detectors, pickup count and junction memory. No further probe, packet, inference allowance or move was added.

The [development comparison](reports/RESULTS.md#development) explains the choice. The selected rule tied its parent on 1,536 structured development missions. Removing the tried-proposal condition while keeping the full wall view lost ten net structured wins and eleven healthy wins. All four settings and their negative outcomes are preserved. Only the selected setting reached the two locked panels.

## What the extra opportunity bought

Every column represents 8,192 matched structured missions on 1,024 fresh simulated devices. Partial progress counts as a timeout. The internal repeat used a different device family and different layouts. Compare arms within each panel.

| Compared with earlier rules CX | Confirmation | Internal repeat |
| --- | ---: | ---: |
| Successful missions with late search CL | 5,819 | 5,878 |
| Successful missions with CX | 5,817 | 5,869 |
| Rescued / tied / lost | 4 / 8,186 / 2 | 13 / 8,175 / 4 |
| Net percentage points | +0.024 | +0.110 |
| Marginal 95% device interval, pp | −0.037 to +0.085 | +0.012 to +0.208 |
| Adjusted lower bound, pp | −1.647 | −1.736 |
| Paid late turns | 103 | 181 |
| Parent timeouts reached by those turns | 53 | 137 |
| Still physically feasible at the turn | 27 | 80 |
| Maximum additional wins with hindsight | 7 | 14 |

The repeat has a positive marginal interval. The registered decision uses simultaneous one-sided bounds across 32 tests, with a conservative safeguard when a device family has few changes of either sign. Neither adjusted lower bound cleared zero. Both point estimates missed the one-point minimum as well. See [the frozen comparison rules](PROTOCOL.md#estimation-and-gates).

We replayed all four directions from the same history at every late turn for both receivers across all conditions. A reviewer with full hindsight could pick the best action or defer to the earlier policy. Even this advantage could recover at most **7 of 8,192** and **14 of 8,192** extra primary wins. At 46 and 123 candidate opportunities all four directions failed. These limits apply only to the recorded times and frozen continuation. They say nothing about the best possible timing for a different rule.

## Attribution and other tradeoffs

| Successful structured missions | Confirmation | Internal repeat |
| --- | ---: | ---: |
| M0 · original mapper | 5,604 | 5,737 |
| M1 · mapper with identical-view turn | 5,798 | 5,859 |
| MX · mapper with earlier rules | 5,803 | 5,860 |
| MF · mapper with fixed left at the late opportunity | 5,803 | 5,864 |
| ML · mapper with late search | 5,805 | 5,867 |
| C0 · original advised receiver | 5,648 | 5,739 |
| C1 · identical-view mapper fallback | 5,824 | 5,878 |
| C2 · identical-view left turn | 5,812 | 5,868 |
| CX · earlier rules | 5,817 | 5,869 |
| CF · fixed left at the late opportunity | 5,817 | 5,875 |
| CL · late search | **5,819** | **5,878** |

The complete CL policy beat M0 on structured maps by 215 and 141 net wins, clearing the adjusted structured comparison twice. Against C0 the gains were 171 and 139, below the required 246. CX already supplied 169 and 130 of those net gains. CL trailed C1 by five then tied it. Against the timing-matched CF, CL gained two and three net wins with adjusted lower bounds below zero.

The mapper without advice rescued every mission that late search rescued for the advised receiver, relative to their respective parents. On confirmation the two pairs of controllers followed identical observation and command histories for all six changed outcomes. On repeat they shared thirteen rescues and four losses. ML lost two further mapper wins, groups 5131 and 13966. This accounts for the entire +0.024 pp interaction on repeat. There were no extra candidate-only rescues. These records give no evidence of an advantage specific to advice. See [the matched turn log](reports/matched-turns.csv).

Healthy performance worsened. CL finished 2,967 and 2,991 of 4,096 healthy missions, down three and four wins from CX and down 26 and 30 from M0. The adjusted half-point margin against CX passed only on confirmation. The one-point margin against M0 failed twice. Retained corruption, random replacement and real openings met their margins on both panels. With independent 10% missing wall readings CL finished **0 of 192** and **2 of 192**. The missing-wall tests are descriptive. The separate transfer layouts produced zero and one net additional CL wins over CX.

## Where the chances disappeared

On the parent routes, 1,078 and 1,406 timeouts still had enough moves to reach the final crystal at pickup four. On those routes 594 and 840 reached an eligible remembered junction while a shortest route was still possible, before applying the tried-proposal condition. Only 27 and 80 qualified in time after adding that condition. This [supplementary count](coverage.py) used the completed CX paths. It does not show how a policy acting earlier would perform. Many routes that passed the earlier checks were already winning.

The true cell matched the remembered cell on 103 of 103 late turns on confirmation and 146 of 181 on repeat. On repeat, 32 of the 35 mismatched returns led to a blocked command. The chosen exit was blocked on 9 and 58 turns overall, against 18 and 99 for fixed left. Reducing blocked turns did little for completion. Only one turn on confirmation and none on repeat revealed the final crystal in the very next recorded view.

## Five cases to try

Use a case link below, or open [the lab](studio/index.html) and filter **All turns** by panel and group number. Choose **Pickup 4**, then **Guard turn**. Use **Outcome** with the reviewer maps visible to see the four continuations.

| Case | What to check |
| --- | --- |
| [Confirmation #5201](studio/index.html#confirm-5201-structured-CL) | The fourth pickup is at move 17. On move 19 the north proposal becomes east. Only east finishes, on move 26. |
| [Confirmation #3767](studio/index.html#confirm-3767-structured-CL) | The east turn on move 32 loses a mission the original south command finishes on move 60. |
| [Confirmation #1521](studio/index.html#confirm-1521-structured-CL) | The chosen west and fixed east both fail. Only north finishes, on move 49. |
| [Repeat #186](studio/index.html#repeat-186-structured-CL) | At move 37 the east proposal becomes south. South alone finishes, on move 46. |
| [Repeat #2897](studio/index.html#repeat-2897-structured-CL) | Two different cells have the same wall signature. The west turn at move 39 is blocked. Only the original south command finishes, on move 60. |

## Next experiment

Test a single alternative trigger after pickup four. Require **two returns to remembered junctions while the final item stays out of view**, allowing a new proposed exit on the second return. Reset this count when a crystal is visible or a wall reading is missing. Compare with CL, with a fixed left turn at the same time, and with the same change on the mapper. Keep the shared one-move limit and 32-byte state. This focuses on repeated search while avoiding the indiscriminate first-return rule that lost wins in development. It is an untested hypothesis.

Audit the next populations before selecting their sizes. The recorded inventory now retires 43,737 of the 53,130 possible nonzero five-bit masks. Only 9,393 remain before pair and proximity exclusions. A further study cannot simply repeat this study's 11,296-mask allocation. All assignments used here are retired.

## Scope

The panels used four-line edits on terraces and arcades, with galleries and spokes as transfer layouts. A device is a simulated sensor-mask pair. This was one local CPU experiment with internal repetition. No new weights were fitted. The package contains no physical trial, external replication, public upload or change of default. [Engineering checks](ENGINEERING.md) and [case records](DATA.md) explain what can be verified independently.
