# Reading the records

JSON values are UTF-8, hashes are lowercase SHA-256, tick numbers in receipts are zero-based and −1 means absent. The lab numbers moves from 1. Receiver commands use NSWE = 0,1,2,3. Donor code uses NESW. A null value for a changed next view means no such comparison was possible.

## Allocation and deployment

Read the gzip JSON Lines file in configs with one group per line. Join by panel and integer id, never by id alone. The split, cluster, family, repeat, transfer and topology fields describe assignment. Cluster is the independent device unit except in the healthy population, where each layout has its own cluster. Source, target and event are integer seeds. Preserve integers above 2^53. Their native fingerprints and full hashes constrain layouts. Mask is the donor's 25-bit row-major inversion pattern. Other is the replacement. Door gives [tick,row,column] for scene, and stress adds a separate erasure challenge. Neither the seeds nor these fields enter the navigator.

In reports/runs/PANEL the plan binds the source hashes, roster, allocation, release, threshold and lock. Each numbered gzip contains a contiguous half-open interval of groups. A marker records its range, compressed and uncompressed hashes, environment, elapsed time and peak process working set to that point. The seal binds plan and ordered marker hashes. File lock handles are ephemeral and not distributed. A failure record blocks sealing.

Each group contains the evaluator wall strings (# blocked), start and five initial resources as [row,column]. All coordinates begin at zero. The donor record includes its path, probes, win, hits, detection time, full packet and upstream short-message diagnostics. Only packet is routed to a candidate. APEX ran once per group. The results object maps sensor regime to arm to record. Development suffixes such as C1.4 mean threshold four.

## Receiver record

| Key | Meaning |
|---|---|
| win, steps, pickups, hits, path | All five collected by 60, terminal command count, crystals, blocked attempts and every issued command |
| trace | SHA-256 of consecutive 220-byte observations each followed by its issued action index as one byte |
| packet, status | Reset bytes as wire-order hex and parse outcome. Mapper receives 00000000. 00000002 encodes valid all-clear. |
| calls, peak_calls, probes, probe_ticks | Total and largest per-tick neural calls, ordinary diagnostic count and little-endian bitset over ticks 0 through 7 |
| first, cost, reason | First changed command, total overrides (0 or 1) and its source, mapper or left. None means no change. |
| agree, consensus | Number of active two-proposal agreements and whether the intervention occurred on one |
| unknown, longest | Wall-erased frames and maximum exact guard streak. Disabled arms do not calculate streaks. |
| exposed | Raw patch including pickup changed on the following observation, if any. A changed view can be a sensor edit. |
| found, identified, correct, reject | First complete local estimate, ticks with an estimate, ticks matching the evaluator mask and first rejection of the packet. No correctness feedback. |

## Aggregation

The standalone recount verifies terminal physics and the complete input/action hash independently. It does not reconstruct GRU logits. Re-running a shard and comparing the logical digest checks policy identity. In the independent paired totals left and right are success counts, rescues are left-only successes, losses right-only successes, and ties include both outcomes. Each paired sum equals n.

Scored panels separate primary structured replacement, row and column slices, healthy, persistent, random, scene, transfer and missing. Slices overlap their parent and are never added to it. Each contrast includes marginal 95% intervals and a simultaneous decision lower bound in percentage points. The correction only licenses inference on the predeclared tests. Trigger rate on original wins treats an original success as a needless-intervention proxy. It cannot establish that the turn was locally unhelpful. Positive extra terminal ticks on original wins include new timeouts. Methods with no intervention have undefined conditional completion, represented as null. First-vs-mapper counts compare command strings only. Device extremes are differences in proportions in [−1,1] with device identifiers to audit both tails.

The selector training and validation examples retain feature vectors, whole-continuation hashes and eventual binary successes for C0, C1 and C2 in that order. Fitting uses outcomes of legal train rollouts only. A selected trajectory is identified by 0 for continuing, 1 for the normal guard, 2 for turning left. No outcome or evaluator label is packed into the learned input vector.

## Post-study diagnostics

The two reach files contain both structured populations and orientation subsets. A reachable miss is a C0 failure where C1 and C2 had a common first opportunity. Best observed is the number of those misses won by at least one of the two turns. The difference from achieved also accounts for losses on original winners. Agreement counts require active advice and equal local and donor network actions on that exact turn. The mapper-loss fields use M0 winning and C0 failing.

Each directions JSON Lines file covers all primary C1 triggers, including interventions on original successes. The choices object maps C0, C1 and C2 to NSWE letters. Paths contains four separate continuations with the corresponding command on the first opportunity. The public prefix hash covers the packet followed by every 220-byte frame through the decision, including previous-command indicators. A forced continuation has the cost and first fields of a changed command, while keeping the proposal has cost zero. A shared-prefix maximum joins equal histories before choosing a single action. All observed primary trigger prefixes were distinct here. Hindsight requires evaluator-only outcomes. The controller has no access to these files.

Each replay JSON matches its seal to a digest over the ordered canonical group digests, including fresh donor runs. The block wrapper uses identical comparison logic with a per-shard cache. In review.json, recorded_mc_lower_pp is the one-sided bootstrap lower tail before the sparse-sign correction. lower_bootstrap_pp is the corresponding discrete percentile computed by polynomial convolution of device net-win histograms. lower_pp also applies the sparse correction. The numerical sensitivity check never replaces a registered result.

The whole-lines directory has a separate retrospective seal, 96 pieces of 64 public historical tasks each and no new holdout claim. Id refers to the original PARALLAX confirmation group. All-agree-blocked means all 60 commands were blocked while the two active branches agreed. It is a subset of fully blocked routes.

Native vector counts include invalids that must be rejected. Conformance batches count receiver commands only. A native snapshot replay counts as a verification of that command, never a new experimental episode. The elapsed fields include process startup and checking overhead. The separate warmed Python timing file reports microseconds per step.
