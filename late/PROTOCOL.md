# Late search after pickup four

**Prospective internal study led by Kai William Piper.** Parent `7e79a4f24037001a19e40024917c518c89fb8960` is the [cycle experiment](../cycle/VERDICT.md). Its analysis found many four-pickup timeouts without a sensor view of the last resource. This motivates a new experiment. The earlier assignments are spent. The [design](design.json), [development decision](DEVELOPMENT.md), audit receipts and runnable analysis will be committed and locked before either test panel is deployed. This is an internal commitment on one computer. The second panel is an internal repeat. No external replication is implied.

## Question and estimands

Can a single search command at the first familiar junction after four observed pickups increase five-item completion within 60 commands? Can exit recency help beyond turning left at the same opportunity? Is any benefit specific to having advice? The primary population is every non-transfer structured replacement mission, including abstentions, early interventions, timeouts and cases where the late rule has no opportunity. All effects count missions over this common denominator. Use the same layouts, schedules and donor rollout for each arm. A trigger-only analysis is descriptive.

| Code | Receiver | Recovery |
| --- | --- | --- |
| M0 | Published mapper | None, reference |
| C0 | Frozen PARALLAX benefit candidate | None |
| C1 | Candidate | Four identical frames and proposals, shadow mapper or left |
| M1 / C2 | Mapper / candidate | Four identical frames and proposals, left |
| MX / CX | Mapper / candidate | Earliest of identical or alternating windows, left |
| MF / CF | Mapper / candidate | MX / CX plus late opportunity, fixed left |
| ML / CL | Mapper / candidate | MX / CX plus late opportunity, least recently attempted apparent exit |

CL is the single designated candidate. CX is the immediate parent. CF isolates the choice of direction from opening a new opportunity. ML gives the local mapper exactly the same search code. The structured interaction is (CL − CX) − (ML − MX). A positive result versus C0 alone can be a generic repair. Keep M0 as the default. No learned model, training, new network call, extra advice, schedule input or extra probe is allowed. RC1 and cycle study choices and upstream checkpoints stay frozen.

## Observation and state

Use the [original contract](../PROTOCOL.md) and [inherited cycle rule](../cycle/PROTOCOL.md). The evaluator supplies the usual four-byte reset word for each candidate, including an all-zero abstention. Mapper arms receive four zero bytes. Each call consumes the little-endian 55-float frame and a single original proposal. The frame contains 25 wall readings, 25 resource readings, four indicators for the previous **issued** command, and a pickup flag. Missing walls are −1. All other samples must be binary. Nonfinite inputs and multiple previous-command indicators are invalid. No true position, movement outcome, calibration label, unmasked input, future state, hidden map, elapsed time or reward enters the new transition.

Advance both already-frozen detectors. A four-frame identical run includes wall, resource and pickup bits and the proposal. An alternating run requires two distinct patches and distinct commands repeating ABAB without a pickup. The fourth command is still a proposal. At either early opportunity turn left. These triggers have priority over the new rule on ties. All three causes share byte 9, a single irreversible spent bit reset only at mission start. One substitution costs one of the same 60 ordinary moves. Any blocked substitution still spends the budget.

Update a count of observed pickups, saturating at five. The bit at decision index t reports the effect of move t, counting moves from one. The current proposal is for move t+1. A late attempt requires exactly four observed pickups, no resource features on this view, at least three cardinal readings of zero, a retained raw wall key, a different immediately preceding key, and the selected proposal condition. A missing wall clears the recent keys and both early windows while preserving pickup counting and the spent bit. Preserve the bank across complete nonjunction readings. The full and core keys include the centre. Equality can join different locations and apparent exits can be walls. Neither the pickup counter nor exit history assumes a move succeeded.

The [development grid](DEVELOPMENT.md) specifies all four options and tie breaks. Read the last attempted direction from the observed indicators only to break ties between untried alternatives. Exclude the proposal. Among apparent exits prefer never attempted, then oldest attempted. The left control uses the same eligibility and can turn into an apparent wall. On a change keep the original GRU, evidence and probe charges, and commit only the issued action and its repeat count in the base controller. Register the issued command at the junction, even on an early intervention. The inherited cycle bytes retain the proposed command. No decision log feeds back.

The guard uses 19 inherited bytes, one byte for count and configuration, and 12 bytes for the junction bank. Each record holds a 25-bit or nine-bit wall key and a seven-bit code for one of 64 nonempty partial permutations of four commands. Zero means vacant. Records are in recency order. Report interpreter overhead, static data and native code separately. Validate round trips including the mode tag. No extra per-episode cache is permitted.

## Populations

The complete allocation uses [dedicated seed streams](population.py) and [split identities](configs/splits.json). Allocation and screening never consult locked rewards. Retire 32,441 earlier nonzero individual five-bit masks by exact identity, including all previously opened splits. The finite universe has 53,130 such masks. The new study consumes 11,296 more without reuse. The all-zero healthy sensor is the sole fixed exception. Compare pairs in both orders under all eight joint grid symmetries. Exclude summed Hamming distance ≤2 to the 7,094 historical PARALLAX pairs and ≤4 to 8,872 prior REBOUND pairs and all other new pairs. Rotating a single component alone is outside this rule. Independently check via shared nine-bit and eight-bit subsets of the concatenated masks.

A structured device changes eight positions on all four noncentral rows or all four noncentral columns. Split the eight changes equally between two masks and give both one common bit elsewhere. At least one change must touch the orthogonal centre line so the orientations cannot coincide. The central cell never changes between paired masks. Assign equal numbers of row and column devices. Ordinary pairs preserve the centre and have split-specific distance. These procedural fault families differ from the original pilot and prior studies.

| Split | Structured pairs × primary maps | Edits per line | Secondary map per device | Healthy | Ordinary pairs | Ordinary distance |
| --- | --- | --- | --- | ---: | ---: | ---: |
| Smoke | 8 × 2 zigzag | 2,2,2,2 | None | 8 | 8 | 4 |
| Development | 256 × 6 stairs | 3,3,1,1 | Fins | 1,024 | 256 | 6 |
| Confirmation | 1,024 × 8 terraces | 4,2,1,1 | Galleries | 4,096 | 1,536 | 8 |
| Internal repeat | 1,024 × 8 arcades | 3,2,2,1 | Spokes | 4,096 | 1,536 | 10 |

Exclude every prior occupancy grid, including 121,936 historical donor and receiver layouts, under all eight poses and up to two changed wall cells. Apply the same exclusion across all new layouts regardless of object placement or sender/receiver role. Check again with an independent interleaved-bit index. The four new donor dimension partitions are disjoint. The sender uses the pinned generator. Receiver generators change only the initial 13 × 13 wall field and placements. Randomly place a start and five resources without replacement and reject layouts with an unreachable resource. Do not reject missions based on difficulty. Keep the simulator, sensor, dynamic event and horizon unchanged. Novelty is relative to the recorded inventories.

Each ordinary pair shares its assigned map across retained corruption, random replacement and opening a real wall. One eighth also gets independent 10% missing-wall noise. Each structured device has its own independent primary maps, plus one additional transfer map outside the primary denominator when specified. Each locked split has 14,848 groups, 18,112 paired tasks, 11 arms, 199,232 receiver episodes and 464 shards. Keep row, column, transfer and missing results separate. No pooling across panels or substitution of another group.

## Estimation and gates

The [sensitivity calculation](reports/precision.json) fixes sample size before observing controller outcomes. At 3% discordance and within-device correlation 0.10 the design effect is 1.7, with about 0.250 percentage points of standard error. A normal approximation needs about 0.947 points for 80% power for a positive sign at the chosen tail probability. This does not establish power to meet the entire decision rule. No interim resizing.

Score five pickups by move 60. Report absolute successes, rescued, tied, lost, paired difference in percentage points (pp), and a marginal two-sided 95% percentile interval. Resample whole device means within row and column strata, including all eight primary layouts together. Healthy units are individual layouts. Ordinary units are devices. Use 50,000 resamples with the [inherited histogram bootstrap](../bench/stats.py). The first 64 bits of SHA-256 over the canonical JSON list of analysis seed, panel, stratum and contrast initialize NumPy's generator. Divide the interaction by two to get values in [−1,1] before construction and double the resulting effects and bounds. Apply a one-sided Bonferroni tail of 0.05/32 to the 16 registered contrasts in each of two panels. Additional intervals are descriptive. When either sign has fewer than 12 nonzero device means in any stratum, take the lower of the bootstrap and bounded-mean Chernoff lower bounds. The latter splits its tail over signs and strata. This conservatism can prevent a pass even for an all-tie comparison. Exclusion-constrained device draws are approximated as independent.

For each panel independently require every one of these 14 comparisons. Point thresholds are inclusive. Adjusted lower bounds are strict.

* CL − CX on structured tasks must reach +1 pp (82 net wins) and exclude zero from below.
* CL − CF must have a positive lower bound to attribute value to direction.
* CL − C0 must reach +3 pp (246 net wins) and have a positive lower bound.
* CL must have positive lower bounds relative to each of C1, C2, M0, M1 and ML.
* The interaction must have a positive lower bound.
* Healthy lower bounds must exceed −0.5 pp relative to CX and −1 pp relative to M0.
* Retained, random replacement and real opening lower bounds must each exceed −2 pp relative to M0.

ML − MX and ML − MF are adjusted explanatory tests. Require a development screen pass for eligibility. Also require exact disabled parity, all verification steps, no invalids, a maximum of 32 additional persistent bytes, CPU p95 below 5 ms per step for every arm and simulation worker peak below 512 MiB. No default change from this study. Report a failed or inconclusive result as measured.

## Interpretation and verification

Count repeat-first, cycle-first and late-first actions separately. Partition late turns by whether they displace a later parent trigger. For each record the fourth pickup, delay, prior encounter, proposal, change, physical return, blocked command, next-patch novelty, regained or lost success, costs and consensus. Also report calibration, uncertainty due to missing values, actual calls, steps and interference on winning paths. No physical information can influence a decision. The number of CX losses on CL late-first opportunities bounds possible extra successes for a different rule acting only on those opportunities. Give a descriptive one-sided 97.5% bounded-mean upper limit using device-level eligibility and tail 0.025 in each panel.

After scores are sealed, enumerate all four legal directions at the first late decision, retaining the same prefix and no subsequent intervention. The unchanged proposal must reproduce the original, and both factual actions must reproduce their recorded continuations. Compute the hindsight ceiling including the option of deferring to the parent. Diagnose available time, last-resource visibility and actual revisits on primary static maps. These analyses cannot promote a policy. Never tune against these outcomes.

Use write-once plans and atomic checksummed shards, retain every invalid or loss, verify the full roster and seal before scoring. Recompute physical paths, sensors, wire budgets and paired wins from saved commands in an independent implementation. Reconstruct the trigger with time-stamped strings independent of the packed policy. Redeploy the full locked panels and compare uncompressed rows byte for byte. Test the native and WebAssembly guard on factual observations and complete policy state separately. Monitor AC power before new long work. Keep all assignments retired afterward.
