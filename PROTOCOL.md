# REBOUND 1 · Prospective controller comparison

Research lead Kai William Piper. Internal local lock. This protocol concerns the newly generated cohorts only. The assignments and device retirement policy were created before the development grid. Selection follows [DEVELOPMENT.md](DEVELOPMENT.md). Confirmation and repeat require a separate internal freeze of the code, scorer, endpoints, payloads and allocations. There is no public preregistration or independent external replication.

## Question and task

Does a bounded repeated-view intervention improve all-five success over both the original candidate and the mapper when the sensor changes between sender and recipient? Does its choice of direction add value over turning left and over giving a similar intervention to the mapper?

A donor deployment uses the pinned APEX W4 pilot. It pays for east and south at the beginning and finishes normally. Deliver its one four-byte estimate, including a possible zero abstention, to each candidate at reset. The no-message mapper receives the absent word, ignores it and is charged the identical donor. Count failed donors, never condition on a correct packet or donor success. APEX has its own executed-motion input. The recipient has none.

For each PICO task all arms start at the same point among five reachable crystals. Score 1 for collecting all five within 60 commands, including move 60. Count failures as zero at 60. The command order is north, south, west, east. On each tick the policy receives exactly 220 little-endian bytes encoding 25 wall, 25 resource, four previous-command indicators and pickup as 55 float32 values. A command can be blocked. Never supply position, collisions, true masks, future frames, event time, family, RNG or evaluator scores. No learning online. No extra neural calls. At most two original diagnostics in the first eight ticks. The guard can replace at most one proposal over the whole run. It consumes the same movement tick, including on failure. If a proposal incurred an original diagnostic charge, it stays charged.

## Arms

| Arm | Base | Decision |
|---|---|---|
| M0 | Frozen local sliding mapper | Unmodified |
| C0 | Frozen benefit + mapper fallback | Unmodified |
| C1 | C0 | On first trigger issue the shadow mapper's action, turning left if identical |
| M1 | M0 | Same trigger, left turn since its mapper is the proposer |
| C2 | C0 | Same trigger time as C1, always turn left |
| C3 | C0 | Eligible only after the declared development gate. Five int8 fits choose continue, C1 or C2 once. Abstention spends eligibility. |

No command substitution occurs until the same walls, resources, pickup and proposal occur on **four consecutive frames**. The first matching frame counts as one. The previous-command one-hot is validated separately. Binary signed zeros canonicalize together. A wall value of −1 resets streak evidence while preserving spent status. Reject invalid one-hots, other non-binary values, infinities and NaNs. The exact 51-bit patch avoids fingerprint collisions. Streak counts saturate at 60. Left maps NSWE to WESN. A changed next patch is recorded only when a subsequent observation exists. It need not mean that the intervention caused movement.

The controller advances its ordinary histories once. The issued command and factual repeat count replace the proposed values before the next tick. Calibration and the shadow mapper read that same command next tick. Never restore an abandoned branch in evaluation. Activation, rejection, abstention and original probes remain observable separately. M1 has no GRU or advisory input and can differ in trigger time. Only C2 matches the C1 timing exactly.

## Populations and retirement

The upstream pilot, smoke, profile, development, confirmation, repeat and reverse inputs are retired. In the original whole-line XOR pool there were only 12 row and 53 column pair candidates left before additional similarity screening. Using the old confirmation to fill the gap would not provide fresh evidence. Both new structured endpoints therefore concern **gapped lines**, with one omitted cell on each of two noncentral parallel lines. Each mask has five inverted cells, four partitioning the eight toggled positions and one shared outside them. Preserve the center bit between the masks. This changes the old translation ambiguity. Direct comparisons of aggregate difficulty across studies have no causal interpretation.

The machine design is [design.json](configs/design.json). [Split hashes](configs/splits.json) cover canonical ordered group JSON. Compressed bytes and generator source are committed separately. Draw groups without using any outcomes. No source or recipient map repeats. Screen wall occupancy alone, ignoring point labels and treating hazards as blocked. Reject at most two differing cells under any grid reflection or rotation against historical and already assigned boards, including across roles. Partition APEX's rectangular dimensions into distinct unordered size sets by split. Keep its original deployment routine. Initialize new 13×13 worlds with the pinned GridWorld, set walls, start and resources, then use its native view, moves and terminal logic. Check reachability before enrollment. No outcomes select layouts.

Reject reused individual nonzero device masks, both orders of an old pair and within two total bit differences of an available old pair under joint square symmetries. Among new pairs require more than four total bit differences in either orientation under those symmetries. Compare pairs as a whole. An individual rotated mask alone is not the retirement unit. Healthy zero masks define a fixed condition. Use the pilot evidence and bridge single masks for individual exclusion. Use stress and twins also for pair checks. All retirement claims concern this inventory, not unknown private uses.

| Split | New structured devices × primary layouts | Clean layouts | Ordinary devices | Receiver generator | Extra topology |
|---|---:|---:|---:|---|---|
| Smoke | 4 × 2 | 4 | 4 | Mirror | — |
| Train | 384 × 2 | 192 | 192 | Islands | — |
| Development | 192 × 3 | 256 | 256 | Slats | — |
| Confirmation | 272 × 6 | 2,048 | 1,024 | Baffles | Braided tree |
| Repeat | 384 × 6 | 2,048 | 1,024 | Rooms | Lattice |

Half the structured pairs in each panel are row faults and half columns. Smoke toggles two cells per line. Train and development toggle three per line with offset and aligned subsets respectively. Confirmation gaps are aligned, repeat gaps are offset. The original 384-pair aligned design exhausted its stricter similarity pool at index 296 during input construction. The 272-pair choice preceded any new policy execution. No sequential changes or conditional increases.

Each structured test device also gets one new transfer layout. Score it separately, with the same device as cluster. Each independent ordinary device has one shared map and donor under retained (persistent), new random mask, and real wall-opening conditions. The random pair is drawn conditionally on a common center bit and Hamming distances 2, 4, 6, 8 and 10 respectively across the five splits. This changes overlap between confirmation and repeat. Use the upstream nearest interior wall rule at a preassigned tick 2–5. An extra one in eight ordinary groups has 10% random wall erasures under the retained mask (zero-indexed i divisible by 8). Missing and transfer are secondary. All randomness uses explicit seeds and namespaces. The experiment targets these generated layouts and fixed checkpoints.

## Frozen analysis

[Decision configuration](configs/decisions.json) lists the eight one-sided tests per panel. A ninth comparison to C1 is required if C3 qualifies. The chosen policy is C1 unless C3 clears the entire development gate. Never select a winning seed. The primary effect is the mean paired success change in percentage points. Equal replication gives equal device weights. Recount every arm and both directions from commands. Compare every own-base prefix before the first divergence, check the entire observation/action digest on unchanged routes, require timing parity, and fail on any missing, invalid or duplicate record. Verify all donor messages and regenerated trajectories in replay checks. Keep timeouts. A failed shard does not make a successful replacement cohort. Keep the failure marker and suspend scoring.

Compute 50,000 empirical paired cluster resamples per contrast, stratified by row and column. One draw carries the full mean across six layouts, with replacement within its original orientation and the original stratum weights. Ordinary and healthy independent units are single devices and maps respectively. Transfer uses one map per device. Use histogram multinomial draws with NumPy's default_rng seeded by the first 64 bits of SHA-256 over compact JSON [seed, panel, stratum, comparison]. Show marginal two-sided 95% percentile intervals. Lower-tail decision probability is 0.05 divided by the number of prespecified contrasts **across both studies**, allowing dependence between comparisons. Use the floor order statistic at that tail probability times draws minus one, with zero-based indexing.

When either sign has fewer than 12 nonzero device means in any stratum, also invert a bounded-mean Chernoff bound on the positive and negative components separately. Divide the tail allocation equally across signs and strata. Subtract the upper harm bound from the lower gain bound, weight strata and take the smaller of that result and the bootstrap lower bound. Even all ties leave possible harm. Intervals describe generated-device sampling under independence assumptions. Exclusion and sampling without replacement are approximated by independent draws. They do not cover variation between training checkpoints. Descriptive secondary estimates never create new promotion tests.

## Decision

Both panels must pass separately. For structured replacement require ≥3 pp point gain and adjusted lower >0 against C0, positive adjusted lower against M0, M1 and C2, and against C1 if C3 qualifies. Require healthy adjusted lower >−1 pp versus M0 and retained, random and scene each >−2 pp versus M0. Equality at a lower margin fails. No aggregation rescue, no transfer substitution and no promotion from a historical replay.

Engineering requires exact disabled and no-trigger parity, round trips, finite inputs, 60-command limit, ≤32 additional fixed persistent bytes, optional learned payload ≤512 bytes, exact native event parity and a CPU budget. Require each worker below 512 MiB peak and p95 below 5 ms per Python receiver tick on the recorded host in a warmed deterministic historical timing run. Include observation validation and decision, exclude rendering, simulation and file I/O. Publish raw timing summaries separately. Report worst and best devices by mean gain over M0, false or unnecessary interference on own-base wins, losses, steps, pickups, calls, probes, packet use, calibration on identified ticks, agreement, first divergence and changed next patches.

At a changed command the own-base route has the identical prefix. Record whether that baseline command would be blocked and whether the new one is blocked. Count a false obstruction hypothesis when the original would move. Independently check whether the following patch is new to this history. With no next observation leave novelty undefined. Do not infer causal value from novelty alone.

A repair versus C0 alone leaves M0 as reference. A gain without matched-control evidence gets no special cooperative attribution. A failed repeat or imprecise guardrail bars promotion. Never change upstream defaults. A second internal sample is not external replication.
