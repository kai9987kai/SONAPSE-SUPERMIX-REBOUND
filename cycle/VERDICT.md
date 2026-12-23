# REBOUND · The detector found real loops, but too few to qualify

**Keep the original mapper (M0) as the reference.** The new rule saved 13 primary missions on confirmation and three on the internal repeat. Every one of those missions was also rescued by adding the same rule to the mapper without advice. The cooperative receiver passed **5 of 12 required comparisons** on each panel. Both panels required all 12.

[Open the recorded lab](studio/index.html) · [Inspect all results](reports/RESULTS.md) · [Reproduce the study](REPRODUCE.md)

## What one move bought

The receiver compares four consecutive sensor patches and proposed commands. When two distinct patches and commands alternate twice without a pickup, it can replace the fourth command with a left turn. The old four-identical-frame rule is still active. Whichever rule acts first spends the **only intervention within 60 moves**, even against a wall. The receiver sees no collision flag or true position. The change needs 19 serialized bytes, no extra neural call, and no additional advice.

| Primary missions per panel | Identical only (C2) | Either trigger (CX) | Rescued / tied / lost | Gain in pp | Marginal 95% in pp | Adjusted lower in pp |
|---|---:|---:|---:|---:|---:|---:|
| Confirmation, 8,192 | 6,443 | 6,456 | 13 / 8,179 / 0 | +0.159 | +0.049 to +0.293 | −1.481 |
| Internal repeat, 8,192 | 6,244 | 6,247 | 3 / 8,189 / 0 | +0.037 | 0 to +0.110 | −1.481 |

The [prospective timing test](PROTOCOL.md) required a gain of at least one percentage point, or 82 net wins, **and** a positive adjusted lower bound on each panel. Both requirements failed twice. The first panel's marginal interval excluded zero. The decision accounts for 26 comparisons and rare adverse devices. Its lower bound allows for harm absent from these observations.

![The alternating rule reached 22 of the 82 required failures on confirmation and 6 on repeat.](reports/timing-limit.svg)

The new trigger reached only 22 and 6 previous timeouts. All were genuine two-position returns, with no later identical-frame turn displaced. An ideal choice of direction cannot help a mission on which this new window never occurs. After scoring, the evaluator tried all four commands at each new opportunity, keeping the original continuation. Even with hindsight, only **17 and 3** missions could be rescued this way. This limit applies to these opportunities and these controllers.

The 22 confirmation events came from 14 devices. Eight devices benefited. On the repeat, six events came from three devices and all three gains came from [one column device](reports/device-effects.csv), number 465. Column faults accounted for 21 of 22 events and all six on repeat. Each primary population was balanced between rows and columns. The analysis resampled devices with all eight of their layouts together.

## Matched controls

| Controller and recovery | Confirmation wins | Repeat wins |
|---|---:|---:|
| M0 · Original mapper | 6,302 | 6,042 |
| M1 · Mapper, identical only | 6,428 | 6,215 |
| MY · Mapper, alternating only | 6,318 | 6,046 |
| MX · Mapper, either | 6,444 | 6,219 |
| C0 · Original cooperative receiver | 6,333 | 6,105 |
| C1 · RC1 shadow mapper, otherwise left | 6,449 | 6,255 |
| C2 · Cooperative, identical only | 6,443 | 6,244 |
| CY · Cooperative, alternating only | 6,346 | 6,108 |
| **CX · Cooperative, either** | **6,456** | **6,247** |

Against C0, CX added 123 and 142 wins. The identical-only turn already accounted for 110 and 139 of those gains. Against RC1, CX was ahead by seven wins on confirmation and behind by eight on repeat.

The no-advice mapper gained 16 and four wins from the new trigger. At each shared rescue, the controllers turned at the same time and their entire observation and command histories matched within each rule. The [matched turn log](reports/matched-turns.csv) shows this for every affected primary assignment. The extra timing benefit to the cooperative receiver relative to the mapper was −0.037 and −0.012 percentage points. The study shows no incremental benefit specific to cooperation.

The healthy timing comparison gained two net wins on both panels and cleared its own margin. On the repeat that net change included three rescues **and one lost win**. Against M0, CX lost 23 and 61 net healthy wins out of 4,096, missing its adjusted one-point margin twice. Retained sensors, random replacements and wall openings cleared their margins. With 10% wall readings missing, CX completed just 3/192 and 1/192. That stress test was descriptive.

## Check the mechanism in the [lab](studio/index.html)

| Case | What to inspect |
|---|---|
| Confirmation #282 | At command seven, north–south–north–south becomes north–south–north–east. CX finishes in 43 commands. C2 ends with one pickup. |
| Confirmation #2881 | At command ten the east turn is blocked. Only west finishes, in 38 commands. |
| Confirmation #4065 | At command 55 the remaining route is already too long. Every exit fails. |
| Repeat #1178, healthy | A blocked turn at command seven leaves CX one pickup short. C2 finishes on command 60. West would finish in 58. |
| Repeat #2233, transfer | The east–south pattern repeats on different physical cells. Both controllers finish in 32 commands. |

Select **First split**, hide the evaluator maps, and inspect the four patches. Restore the maps and choose **Outcome** to compare the branches. The alternate futures are available only to the reviewer.

## The larger failure population

Neither rule fired on 1,617 of 1,859 original cooperative timeouts on confirmation or 1,785 of 2,087 on repeat. Most were one pickup short. The following numbers are retrospective and use the evaluator's knowledge of which item remained.

| C0 timeouts missed by both rules | Confirmation | Repeat |
|---|---:|---:|
| Four of five collected | 1,184 | 1,290 |
| A shortest route still fit after pickup four | 971 | 966 |
| Of those viable routes, no subsequent view of the last item | 794 | 762 |
| Of those viable routes, first subsequent view too late | 128 | 127 |
| Of those viable routes, at least one timely view | 49 | 77 |
| Last item never seen at any decision, among **all** four-pickup timeouts | 890 | 910 |

**Next experiment.** After four observed pickups, test a late search rule when the sensor first shows a familiar junction with no resource in view. Try a less recently attempted exit using only recent patches, the pickup bit and issued commands. Compare with a fixed left turn at exactly the same opportunity, and give the mapper the same rule. Keep one shared intervention, the 60-move horizon and a 32-byte state cap. Develop on new data and freeze the rule before two fresh panels. The shortest-path counts cannot say how many of these missions one move will rescue.

## Scope and records

These devices are simulated sensor masks. Each panel used 1,024 fresh structured pairs and eight primary layouts per pair, plus transfer and separate control assignments. The earlier two-line family could not supply enough new pairs. Confirmation used three-line edits of 4+3+1 on pinwheel maps. The repeat used 3+3+2 on courtyard maps. Compare arms within each panel. All assignments are retired for future claims.

Both panels ran locally on one Windows ARM64 host. No new model was fitted. No external replication, physical deployment or publication took place. The [implementation and checks](ENGINEERING.md) distinguish inherited components, new work and failed attempts. The [data dictionary](DATA.md), [study lock](configs/freeze.json), [device audit](reports/devices.json), [layout audit](reports/layouts.json) and [raw batches](reports/runs/) support review.
