# SONAPSE × SUPERMIX · REBOUND

**Can an agent tell when two agreeing memories are keeping it stuck?**

REBOUND is a CPU-only navigation experiment and an offline teaching lab. A simulated agent has 60 commands to collect five crystals. It sees a 5×5 patch and remembers what it asked to do. It gets no collision signal. A second agent can send four bytes before the first move.

The new controller checks for four matching views and proposals. Once per mission it can replace a command. The guard holds **10 bytes** of additional persistent state, sends no messages and uses no extra neural inference. The original mapper stays the reference.

[Open the recorded lab](studio/index.html) · [Verdict](VERDICT.md) · [Matched results](reports/RESULTS.md) · [Validation](reports/VALIDATION.md) · [Run it](REPRODUCE.md) · [Data dictionary](reports/DATA_DICTIONARY.md)

![Three controllers sharing the historical maze on the fourth command](studio/preview.png)

## Try it in one minute

Open **studio/index.html** locally in a modern browser. The single file works offline. If you have the private build, **REBOUND-Live.html** also runs the real receiver in WebAssembly with a recorded donor packet.

1. Load historical **#2851**. Choose **First split**. The mapper tries west, while both neural branches recommend north.
2. Choose **Guard turn**. On move 4 the sender's advice is still active. REBOUND sends west and eventually wins on command 60. Turn off the evaluator layer to see why the receiver cannot be certain it was stuck.
3. Open **Study results → Compare four directions**. On confirmation **#2521**, change the slider from **Decision** to **Outcome**. Three directions finish. The guard picks the fourth.

Use Space to play, the arrow keys to step and Home to restart. Compare the same map, save a snapshot and import it later. The viewer checks its checksum and reconstructs the state. The live version also supports alternative thresholds, wall openings and deterministic crystal shuffles. Edits start new demonstrations. They never enter the study files.

## Result

| Structured missions | Original candidate | Mapper | Mapper + left | Candidate + left | REBOUND |
|---|---:|---:|---:|---:|---:|
| Confirmation / 1,632 | 1,257 | 1,251 | 1,273 | 1,280 | 1,282 |
| Internal repeat / 2,304 | 1,960 | 1,953 | 2,006 | 2,008 | 2,010 |

The improvement over the candidate was **+1.53 and +2.17 percentage points** on new gapped-line devices. Both studies missed the required +3 points and passed **3/8** gates. A timed left turn ended only two wins behind REBOUND on each panel. Healthy non-inferiority failed twice. The [paired report](reports/RESULTS.md) contains denominators, losses, uncertainty and guardrails.

A later diagnostic tried every command at each trigger, with the same one-command budget and subsequent controller. On confirmation the best possible gain with complete hindsight was **37 wins**. The target needed **49**. A better direction selector alone could never have cleared it on these tasks. The local mapper remains the deployment reference. The two internal panels are now spent.

![The post-study comparison of every direction on the same lost mission](studio/directions.png)

## Quick checks

The recorded lab, archived outcomes and native guard source ship without upstream policy code or checkpoints. From the root of an extracted archive, verify the checked inventory with Python alone. The second check uses Python 3.12 and NumPy 2.3.5, runs offline and requires no upstream models.

```powershell
python -B release/verify.py
python -B -m release.review
```

For a full setup, use the [reproduction guide](REPRODUCE.md). Install the pinned requirement and obtain the exact PARALLAX dependency once. The first fetch needs network access. All subsequent research runs are local. Use AC for the long jobs. No cloud account, GPU, training service or upstream default change is required.

```python
from src.controller import Navigator

agent = Navigator("C1", 4)
agent.reset(packet)                 # exactly four bytes at reset
decision = agent.step(observation)  # 55 little-endian float32 values, 220 bytes
issued = decision.action            # 0 north, 1 south, 2 west, 3 east
```

Call the simulator once with the issued action. Even a blocked action becomes the next previous command. The packet is the only donor input. The script does not supply an agent with coordinates, movements, real masks or future views. The [controller card](MODEL_CARD.md) defines state, the C99 API and operational limits.

## What came from where

| Area | Inherited | New implementation and checks |
|---|---|---|
| Agent | PARALLAX benefit, mapper and calibration. APEX W4 sender and PICO Core28 receiver. | [Adapter](src/controller.py), [guard](src/guard.py), factual command accounting, exact disabled parity and two hidden-motion counterexamples |
| Recovery | AXIOM's executed-movement loop study motivates a small recovery action. | A different observation-only trigger. No transfer of its movement proof. [Design record](ADR.md) |
| Simulation | Pinned GridWorld, Timeline, donor and command meter | [Allocation](bench/cohort.py), [new layouts](bench/layout.py), checksummed shards, independent observation and movement reconstruction, full policy replay |
| Learning | Unchanged base checkpoints | Five tiny [selector](src/optional/confidence.py) fits, zero/heuristic/shuffled controls and an exploratory [counter comparison](extras/DESIGN.md) |
| Evidence | Official receipts, historical trajectories and original masks | [Frozen protocol](PROTOCOL.md), device-level intervals and [model-free review](release/review.py) with a separate four-direction diagnostic |
| Runtime | External receiver C library and its packed model loader | [Separate C99 state](runtime/c99/README.md), native and WebAssembly checks, recorded and private simulation modes |
| Release | Individually attributed inputs | [Source register](SOURCES.md), checksummed local archive and [distribution instructions](release/PUBLISH.md) |

## Evidence levels

| Stage | What the local run established |
|---|---|
| Historical | 8,867 upstream inventory entries verified. 1,760 original smoke rows and five cases replayed. Full prior study recount and a separate 6,144-case whole-line diagnostic. Two upstream tests hit the disk reserve. |
| Smoke | 16 donors, 125 receiver episodes, 5,115 commands, plus restart and damaged-file checks |
| Train and development | 21,840 and 22,848 receiver episodes across the threshold grid. C1 selected before opening either new panel. C3 did not qualify. |
| Confirmation | 272 new structured device pairs, six primary layouts each and 2,048 independent healthy maps. 35,760 receiver episodes across all regimes and arms. |
| Internal repeat | 384 further structured pairs, six primary layouts each and 2,048 separate healthy maps. 39,680 receiver episodes. |
| Engineering | [30 tests passed](reports/tests.txt). All 75,440 locked receiver episodes replayed exactly. All 652 post-study directional continuations checked independently. [Native](reports/native.json) and [browser](reports/browser.json) receipts. |
| External reproduction | None. The public whole-line population, new study and alternative continuations are distinct evidence. |

Research lead **Kai William Piper**. This local research candidate applies to synthetic navigation. Read [negative findings](NEGATIVE_RESULTS.md) and [limitations](LIMITATIONS.md) before reusing results. The pinned upstream repositories stay separate. This project neither republishes their checkpoints nor assigns them a new license.
