# How to read the evidence

All devices here are simulated pairs of wall-sensor faults. A **group** joins one sender mission, one receiver board and one fault pair. A **task** adds the receiver condition. A **receiver episode** runs one arm on one task. A **tick** issues one of four legal commands. A blocked move still costs a tick. The sender is run once per group and is excluded from receiver episode counts.

| Split | Groups | Tasks | Arms per task | Receiver episodes | Role |
| --- | ---: | ---: | ---: | ---: | --- |
| Smoke | 32 | 49 | 23 | 1,127 | Validate the implementation |
| Development | 3,072 | 3,616 | 23 | 83,168 | Choose one setting |
| Confirmation | 14,848 | 18,112 | 11 | 199,232 | Test that setting |
| Internal repeat | 14,848 | 18,112 | 11 | 199,232 | Test without further changes |

For an assignment, use the panel name (`smoke`, `development`, `confirm` or `repeat`) and zero-based group `id`. Add the condition and arm for an episode. Each panel starts again at zero. The primary test in each locked panel uses 8,192 tasks on 1,024 simulated devices. Secondary transfer, healthy and ordinary conditions are kept separate. The same physical board can be shared by multiple arms or ordinary conditions **within a group**. A fresh board in the [layout audit](reports/layouts.json) means a distinct occupancy pattern under its specified exclusions.

## Trace a result to its source

1. [RESULTS.md](reports/RESULTS.md) presents the decision tables. [comparisons.csv](reports/comparisons.csv) gives paired outcomes and intervals for all contrasts, including descriptive ones. `required` and `passed` refer only to registered tests. A positive Δ favors the first arm. The interaction has no single pair of win totals. Read the sparse flag before interpreting narrow intervals.
2. [units.csv.gz](reports/units.csv.gz) gives the per-arm **number of wins** over `n` tasks for each panel, regime, family and device or healthy layout. The `CL_search` and `ML_search` columns count late turns alone. Structured devices each supply a row of eight tasks and a separate transfer row of one. Rows for different ordinary conditions share the device. Do not use all rows as independent replicates.
3. [late-turns.csv](reports/late-turns.csv) has one row per late decision in CL or ML. The fixed-left arm acts at the same index. `fourth_pickup`, `guard_move` and `matching_move` count from **one**. `remaining_before` includes the proposed move. `same_location` compares physical cells at the two encounters. `same_full_patch` compares all 25 raw wall readings. `earlier_rule_displaced` means the corresponding parent would have spent its turn later. `new_patch` in JSON or `novel_patch` in CSV refers to a previously unseen wall, resource and pickup pattern on the chosen path. An absent next view is null or blank. `extra_steps` and `pickup_change` compare with CX or MX.
4. The roster is [configs](configs/)`/<panel>.jsonl.gz`. The row at position `id` names the device, maps, placement hashes and schedule. The matching [batch](reports/runs/) is `<panel>/<id // 32 as five digits>.jsonl.gz` at zero-based line `id % 32`. Read `results[condition][arm]`. A transfer record has `transfer=true` in the roster and uses the `structured` key in the raw batch.
5. Compare `<panel>-independent.json` with `<panel>-directions.jsonl.gz` in [reports](reports/) using `group`, `regime` and `arm`. The former includes all paid CL and ML actions. Its `window` may describe a potential late opportunity even if an earlier action took priority. The latter contains only actual late opportunities and all four forced continuations. The recorded prefix includes the reset word, observations through the decision and issued commands before it. `<panel>-mechanism.json` adds physical distance and visibility on static structured primary boards only. These are reviewer-only data.

[matched-turns.csv](reports/matched-turns.csv) takes the union of non-transfer structured assignments with a late substitution by CL or ML. Each physical assignment appears once in its panel. The C and M columns give the move and proposal if the corresponding arm fired late, then outcomes for the parent, fixed-left and selected rules. Deltas are relative to each receiver's own parent. The last field is their difference. The two trace comparisons cover all observed frames and issued commands. They exclude the reset word and hidden state. A blank move means no late substitution by that arm.

The following example uses only the Python standard library from the project root. It selects a recorded turn and checks the matching placement, command and paid move directly.

```python
import csv, gzip, json
from pathlib import Path

root = Path("late")
with (root / "reports/late-turns.csv").open(encoding="utf8", newline="") as f:
    turn = next(row for row in csv.DictReader(f) if row["arm"] == "CL"
                and row["regime"] == "structured")
panel, group = turn["panel"], int(turn["group"])
batch, offset = divmod(group, 32)
with gzip.open(root / f"configs/{panel}.jsonl.gz") as f:
    assignment = next(json.loads(line) for i, line in enumerate(f) if i == group)
with gzip.open(root / f"reports/runs/{panel}/{batch:05d}.jsonl.gz") as f:
    record = json.loads(f.readlines()[offset])
assert assignment["id"] == record["id"] == group
assert not assignment["transfer"] and assignment["cluster"] == turn["cluster"]
episode = record["results"]["structured"]["CL"]
assert episode["cost"] == 1 and episode["reason"] == "late"
assert episode["first"] + 1 == int(turn["guard_move"])
assert episode["path"][episode["first"]] == turn["issued"]
print(panel, group, episode["path"], episode["pickups"], episode["win"])
```

## Raw records and indexing

| Fields | Meaning |
| --- | --- |
| `cluster`, `family`, `repeat`, `transfer`, `topology` | Device identity, fault family, layout ordinal, secondary-layout flag and board generator |
| `source`, `target`, `event` | Generator seeds for sender, receiver and schedule. Some exceed the exact integer range of JavaScript numbers. Use Python or a lossless parser. |
| `mask`, `other` | Integer wall flip masks, with bit zero at the top left of the 5 × 5 window. The sender uses the first mask. Structured or random replacement uses the second on the receiver. |
| `stress`, `door` | Missing-wall eligibility and the real opening [decision index, row, column] used only in the corresponding conditions |
| `walls`, `start`, `resources` | Initial physical receiver board, start and five items. Coordinates are [row, column] from the top left. Only the evaluator sees these fields. |
| `donor` | Sender rollout, recorded actions, meter and four-byte packet in hexadecimal. All zeros encode abstention. A healthy complete word is `00000002`. The [original dictionary](../reports/DATA_DICTIONARY.md) covers inherited fields. |
| `results` | Raw condition then arm. The grid runs append the setting after a dot for each of MF, CF, ML and CL. See the [arm table](PROTOCOL.md). |
| `path`, `steps`, `pickups`, `win`, `hits` | Issued commands N/S/W/E, count, resources collected, binary success and blocked moves. At most 60 commands. |
| `packet`, `trace` | Reset word and SHA-256 of successive 220-byte little-endian observations each followed by a one-byte issued command 0–3. The trace excludes the reset word. |
| `calls`, `peak_calls`, `probes`, `probe_ticks` | Total inferences, maximum in a tick, probes and decision-index bitmask of probes. Original charges still apply on a changed command. |
| `cost`, `first`, `reason`, `exposed` | Zero or one substitution, zero-based decision (−1 if absent), reason and whether the immediate next patch differed. `exposed` can be null. |
| `agree`, `consensus`, `longest`, `unknown` | Decisions with local and donor agreement while active, agreement at substitution, longest stored identical run and missing-wall decisions |
| `found`, `identified`, `correct`, `reject`, `status` | First mask identification, number of decisions with an identification, correct ones, first rejection and receiver status. Missing indices use −1. Accuracy is evaluated against the mask offline. |

A decision index of four means four moves have elapsed. The command at that index is move five. A pickup bit reports the preceding command. In raw opportunity records `fourth` is the number of moves at pickup four, while `t` and `prior` index the current and remembered decisions. A previous command conveys no guarantee that motion succeeded. No time budget or knowledge of a true return is fed to the guard.

## Receipts and boundaries

[The commitment](configs/freeze.json) lists the prospective source and input hashes, chosen setting and upstream identities. Each `plan.json` fixes the arm list and roster. A successful batch has a compressed data file and a `.ok` marker with the compressed and uncompressed SHA-256 digests, half-open range, plan digest, counts, elapsed seconds and host metrics. The seal links all marker hashes in index order. The runner stops on an invalid assignment. It never substitutes another task.

The `*-replay.json` files summarize a second policy deployment. `new_episodes` and `new_ticks` cover the four late arms, repeated at all four settings in the grid. `new_turns` counts every substitution on those arms, including repeat and alternating rules. The private stream encodes the packet, mode and length in an eight-byte header then 97 bytes per decision. See [the lossless encoder](trial.py). The standalone module and public cases contain no model weights. Checksums confirm integrity against the recorded version. They cannot prove external replication, novelty beyond the inventoried maps, or deployment on physical hardware.
