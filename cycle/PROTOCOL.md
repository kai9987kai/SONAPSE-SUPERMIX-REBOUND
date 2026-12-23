# REBOUND · Two observations and two commands

Prospective follow-up to the [RC1 verdict](../VERDICT.md), local study led by Kai William Piper. Parent commit `ef9947cf42947e47334ddb45980a1fade03653f1`. The question is whether a second observable trigger can reach missed failures without disrupting winning routes. [design.json](design.json) specifies the arms, integer allocations, hypotheses, thresholds and seeds. This is one experiment with a separate internal repeat. It is an internal lock on one machine. There is no public preregistration or external replication.

## Decisions before opening the new panels

Keep the original mapper as the reference. Take the first available intervention. Do not search windows, action directions, learned weights, strata or sample sizes on either panel. The four-frame rule in RC1 was chosen using the old development split. This study adds the shortest two complete repetitions of a period-two observation and proposal pattern. No learning or new checkpoint is involved. Both patterns can first affect command 4. The engineering fixtures include previously used development 543, training 558 and the original PARALLAX examples. These and the new smoke set have zero inferential weight.

Each participant starts with its original PARALLAX state, its original two-probe allowance, at most two neural calls per tick, and 60 ordinary commands. Success requires all five resources by the last command. Use the same sender, initial world, resource locations, exogenous events and disturbance draws for all methods. Run APEX once per group. Each candidate gets the single four-byte donor packet, including a possible abstention. Each mapper receives four zero bytes, following the original no-advice control. Include unsuccessful donors. No additional messages, lookahead, probes, resets, map, collision or executed-motion inputs.

A patch comprises the 25 wall bits, 25 resource bits and pickup bit in the 55 little-endian float32 observation. The previous-command indicators affect the original controller and are checked independently. They do not imply movement. The extra state holds the last two complete patches and proposals, the identical count, the alternating count and a shared spent bit in **19 bytes**. Signed zeros compare equal. A missing wall breaks both streaks and leaves spent status intact. Reject malformed frames. A pickup breaks the alternating sequence and cannot participate as either patch. The existing repeat detector retains its exact RC1 pickup semantics.

| Pattern | At the current proposal |
|---|---|
| Identical | Four consecutive equal patch and proposal pairs |
| Alternating | The most recent four pairs are exactly (A,p), (B,q), (A,p), (B,q) with A ≠ B, p ≠ q and no pickup on any frame. A and B are complete raw patches. The two commands need not be opposites. |

Until the first change all preceding proposals were issued. The fourth is a proposal that can be replaced on the same tick. A direct left turn maps north, south, west, east to west, east, south, north. One changed command spends **the entire budget across both predicates** even if the move is blocked. The original evidence, GRUs, mapper and charges advance once. The last command and repeat counter commit the actual output. The guard cannot infer that motion occurred. Score the whole factual continuation.

| Arm | Controller | When it can turn | Command |
|---|---|---|---|
| M0 | Original mapper | Never | Original |
| C0 | Original candidate | Never | Original |
| C1 | RC1 candidate | Identical | Existing shadow mapper, else left |
| M1 | Mapper | Identical | Left |
| C2 | Candidate | Identical | Left |
| MX | Mapper | First of either | Left |
| **CX** | **Candidate** | **First of either** | **Left** |
| MY | Mapper | Alternating only | Left |
| CY | Candidate | Alternating only | Left |

The primary timing comparison is CX against C2, holding the fallback direction fixed. MX against M1 measures the same change on the mapper. The interaction subtracts the second paired change from the first. It tests differential benefit, without attributing any difference to a particular internal representation. CY and MY isolate the alternate trigger. CX and MX must each exactly match the full trajectory of the single-trigger arm that would have acted first, or the unchanged original when neither acted. Run all nine policies independently.

## Populations and assignment

All PARALLAX pilot and v1 identities used in the RC1 screening and all five RC1 rosters are retired. The new design uses three noncentral parallel lines on the 5 by 5 sensor. The original whole-line and RC1 two-line geometries cannot supply the desired distinct pairs. An outcome-free feasibility trial could allocate only 64 pairs of the proposed 5+3 two-line type in 60,000 draws. No policy was called in that screening. The final new populations have different geometry from both earlier studies. Overall success rates cannot be compared across studies as if only the detector had changed.

Each nonzero mask has five inverted bits. Structured primary and transfer devices have eight changed positions, four private to each mask and one shared cell outside those eight. The centre never changes between devices. Rows and columns receive half the pairs each. Confirmation toggles 4, 3 and 1 cells on three distinct lines. The repeat toggles 3, 3 and 2. The smoke design toggles 3, 2 and 1 and shares two cells. Ordinary pairs use a fixed Hamming distance and preserve the centre. Healthy is the fixed zero-mask condition.

Retire all 22,169 individual nonzero masks by equality. Reject both orders and all eight joint grid symmetries within total Hamming distance two of any of the 7,094 historical PARALLAX pairs. Use distance four as the exclusion radius for all 3,736 prior REBOUND pairs and between all newly drawn devices, including across splits and conditions. An individual rotated component alone is not the unit of retirement. The [second audit](audit.py) uses shared nine-bit and eight-bit subsets. Healthy zeros are the single predefined exception. Novelty is limited to the inventoried sources.

Retire 62,480 earlier wall layouts. Within the new study and against that inventory reject equal maps and maps differing by at most two occupancy bits under any rotation or reflection. Include both source and receiver roles and ignore object labels. Hazards count as impassable. Split donor dimension pairs into three disjoint sets for this experiment. Donors use the original generator and deployment. The new receiver generators set only the initial 13 by 13 walls and points. Verify reachability. The original simulator supplies the observation, events, transition, reward and terminal logic. No outcome-based filtering. See [the layout rules](boards.py) and [split hashes](configs/splits.json).

| Panel | Structured devices × primary maps | Secondary map per device | Clean | Ordinary devices | Ordinary XOR distance |
|---|---:|---|---:|---:|---:|
| Smoke | 8 × 2 elbows | None | 8 | 8 | 4 |
| Confirmation | 1,024 × 8 pinwheel | Parallel halls | 4,096 | 1,536 | 6 |
| Internal repeat | 1,024 × 8 courtyard | Diagonals | 4,096 | 1,536 | 10 |

Each ordinary group shares its donor and map across retained, random replacement and real wall opening. One in eight also has 10% independently erased wall readings. A real opening uses the nearest initial interior wall at a preassigned tick. Each locked panel therefore has 14,848 donors and 18,112 receiver tasks, 163,008 episodes across nine arms. Each of the 464 shards has 32 donor groups. Keep transfer, missing readings, and row and column subgroups descriptive. Never pool the two panels or substitute a secondary population.

## Precision and inference

The [planning calculation](reports/precision.json) uses a sensitivity range of 1–5% discordant missions and intradevice correlation 0–0.25. At 3% and 0.10, eight layouts per device give a design effect of 1.7. With 1,024 devices the paired standard error is about 0.250 pp and the one-sided normal approximation needs about 0.93 pp for 80% power to establish a positive sign. This is a planning scenario. A rare event can make a one-point gain impossible. A bound on rare adverse devices can also keep a real but small effect from passing. The approximation does not predict the chance of passing all gates. No interim resizing.

Count wins, rescues, joint wins and losses, ties, calls, paid turns, timeouts, changed commands, pickups and interference on winning routes. The paired effect is a percentage-point difference. Preserve all failures. For each contrast follow the [RC1 cluster procedure](../bench/stats.py). Resample whole devices separately by orientation for structured and transfer conditions, single independent maps for healthy and whole devices for ordinary conditions. A draw includes all eight primary maps of a device together. Report the marginal two-sided 95% percentile interval from 50,000 resamples. Seed with the first 64 bits of SHA-256 over the canonical JSON list of analysis seed, panel, stratum and contrast. The interaction uses half the difference of the paired changes to stay in [−1,1] before rescaling the effect and bounds by two.

There are 13 prespecified one-sided comparisons in each panel. Use family error 0.05 across all 26, including the explanatory mapper timing comparison. Lower-tail probability is 0.05/26. For fewer than 12 positive or fewer than 12 negative device means in any stratum, take the smaller of the paired bootstrap lower bound and the RC1 bounded-mean Chernoff bound. The latter separates positive and negative components and splits the tail budget over signs and strata. Never treat zero observed losses as proof of safety. These estimates approximate the excluded, sampled-without-replacement devices by independent draws. They concern the fixed implementations and these generators only.

## Predeclared decisions

* Timing needs CX minus C2 of at least **+1 pp** and an adjusted lower bound above zero. This requires at least 82 net additional wins out of 8,192. Healthy timing needs a lower bound above −0.5 pp versus C2.
* Promotion also requires CX minus C0 at least **+3 pp** and a positive adjusted lower bound, plus positive adjusted lower bounds against C1, M0, M1 and MX. Require a positive adjusted lower bound for the interaction. MX versus M1 is a separately adjusted explanatory test. Its sign is not a CX promotion requirement.
* Healthy needs a lower bound above −1 pp versus M0. Retained, random and opening each need a lower bound above −2 pp versus M0. Point thresholds are inclusive and lower bounds are strict.
* All 12 mandatory comparisons must pass separately on each panel. Engineering requires exact input and replay checks, a single substitution at most, at most 32 additional persistent bytes, CPU p95 under 5 ms and peak simulation worker below 512 MiB. Keep all defaults unchanged. No external replication, deployed safety or general intelligence claim.

## What the detector could possibly change

Reconstruct the first identical and first alternating windows from each unguarded controller's own observation and command tape. If the identical rule fired first, the single move is already spent. If the alternating window never arose, CX cannot differ from C2. Count the remaining alternating-first opportunities separately for old routes that never fired and for ones whose later identical trigger is displaced. Among them **only losses of the old timed-turn arm can become new wins**. Their number divided by the full denominator gives a finite upper bound on incremental improvement by changing the direction at the same new opportunities while preserving existing behavior elsewhere. Report its descriptive one-sided Chernoff upper bound on device-mean eligibility using tail 0.025 per primary panel. Keep this separate from the promotion tests. It cannot certify behavior on other populations.

Use evaluator-only physical positions after scoring to distinguish genuine returns to two distinct positions from repeated observations on other trajectories. List blocked turns, subsequently novel views, displaced old recoveries, lost wins and remaining failures. If practical, after sealing the scores enumerate the four ordinary actions at each new first opportunity, using the unchanged subsequent controller and one-command allowance. Such hindsight analysis and any interactive examples are diagnostic only.

## Integrity and replay

The protocol, code, scorer, assignments, device audits, inherited source identities and model fingerprints must be committed before the prospective lock is created. The lock is required by the runner for both panels. A first run and an exact replay of the smoke assignments must agree. Validate all checksums and stop on any invalid group. Each shard is created once and restartable. Pause before starting a new long shard on battery. Never delete, overwrite or selectively replace outcomes. Require a separate policy-free physical recount, direct window checks and paired totals for all arms. Then rerun all deployments including sender and compare the complete canonical rows byte for byte. CPU and browser engineering checks are distinct from statistical evidence.
