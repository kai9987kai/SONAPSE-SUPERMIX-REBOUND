# Failure register

## The new benchmark changes the question

Whole-line edits can preserve translation ambiguities. The original pool left only 12 row and 53 column pairs after retirement, before additional similarity filters. A planned 384-pair aligned gapped cohort ran out of sufficiently distinct candidates at index 296. The smaller 272-pair count was selected while generating inputs, before running any policy. The repeat could use 384 offset pairs. The gapped topology changes the observation ambiguity. On those two structured populations even the original candidate won 6 and 7 more missions than M0. The 140-mission historical deficit was population-specific. No evidence here establishes that it disappears on fresh whole-line tasks.

## A turn can destroy a success

* **Confirmation #2521, row replacement.** The original would move east on command 9. The guard mistook a repeated view for a possible block and went north. The new view was novel. The controller collected four items by 60 while the original won in 32. The lost 28 turns count in the cost. South and west also succeeded in the post-study inspection. This is the default loss in the four-direction viewer.
* **Confirmation #4231, healthy.** A turn on command 57 lost a healthy win. In this population 30 of 36 substituted commands displaced an original action that would have moved. Nineteen turns touched already winning episodes. The healthy decision failed again in the repeat even though C1 lost no original healthy win there.
* **Repeat #4385, wall opening.** The turn on command 4 cost a win, with a 25-command penalty. Aggregate guardrails can pass with individual reversals.
* **Historical #2851.** The four-frame intervention won on command 60. Requiring six frames exhausted the remaining budget. The original pair agreed north for every blocked command. The mapper won on command 57 without the new intervention. This case is a demonstration.

A fresh patch after an intervention provides evidence, but the trajectory can still deteriorate. On confirmation 45 structured interventions exposed a new patch and 32 substitutions were themselves blocked. Twenty-three of the original commands would have moved. In the repeat none of the 85 original commands would have moved. That gap in false obstruction guesses is one reason to avoid treating the studies as interchangeable.

## Controls limited the claim

The left-only C2 action had the same net disadvantage of two missions relative to C1 in both panels. Against M1, the net advantage was nine and four. Neither comparison passed. On the old 6,144 whole-line tasks M1 led C1 by 112 missions. The best historical controller remains an exploratory result. M0 stays the policy reference.

The original statement about 16 fully blocked cases describes a subset. Out of 203 all-blocked C0 missions the mapper won 57. Requiring agreement on every blocked step gives 94 cases, of which M0 won 16. C1 rescued five of those 16, and 21 of all 94. The full historical C1 gain over C0 was 126 rescues less six losses. It still finished 20 wins behind M0.

## Learning failed the selection test

There were just 62 training opportunities across 55 clusters. Each of five separate fits, their 140-byte ensemble, the shuffled ensemble and fixed C1 scored 452/576 on structured development. The single fits varied in how often they chose left. Their final success counts had zero range. Individual shuffled controls scored 448–452. Agreement alone and a zero vector both scored 443. A simple trust rule scored 446. The ensemble failed the required gain over C1 and C2 and the strict improvement over shuffled labels. No learned controller entered confirmation or repeat. There is no evidence for a uniquely learned improvement.

## A one-byte confidence bank did not add wins

After scoring, a [separate development exercise](extras/DESIGN.md) compared 19 rules on the same 71 reachable opportunities. The ten-byte guard gained one state byte and a fixed 136-byte lookup table per rule. The decision was limited to keeping the proposal or applying the original guard. The [prefix comparison](reports/confidence-prefixes.json) scored the archived continuations. These are reused development data. The choices have no role in the locked findings.

| Rule | Structured wins / 576 | Structured interventions | All interventions |
|---|---:|---:|---:|
| Never or zero increments | 443 | 0 | 0 |
| Agreement decay | 443 | 7 | 22 |
| Current-frame cue | 446 | 19 | 62 |
| Single counter | 446 | 19 | 63 |
| Saturating counter | 446 | 19 | 62 |
| Three-bit bank | 446 | 18 | 60 |
| Bank without the message-bit test | 446 | 18 | 59 |
| Five learned transition tables, range | 452 | 24–26 | 69–71 |
| Five shuffled tables, range | 446–452 | 19–26 | 63–71 |
| Always apply the original guard | 452 | 26 | 71 |

Four of five shuffled tables matched the original guard. Removing the message-bit cue from the bank cost one random-replacement win and changed no structured outcome. This small comparison provides no reason to deploy the extra state.

## Missing readings and scarce losses

At 10% per-cell erasure the observed sensor packet was incomplete on 7,121/7,637 and 7,089/7,639 C1 ticks. Streaks broke before intervention. Local mask coverage fell to three complete identifications and then zero. All arms collapsed. These are secondary 128-mission subsets. The near-total failure warrants a separate sensor study and prevents a general robustness claim.

Even the observed 50–0 repeat repair against C0 does not justify a zero-harm claim. Many devices contributed ties. The predeclared finite-sample bound protects against unobserved adverse devices and is conservative. The [offline probability calculation](reports/review.json) changed none of the 16 decisions. The unadjusted bootstrap lower tail differed by one mission for repeat M1. Its decision remained governed by the sparse-device rule.

## Scope of verification

Two upstream storage-dependent tests stopped at their original reserve before exercising their functional assertions. The [log](reports/upstream-tests-public.txt) records both errors. No cold rebuild or full upstream retraining was attempted. REBOUND's own restart, corruption and release checks are separate. A second local sample, replays, a policy-independent scorer and architecture parity do not constitute independent external reproduction.
