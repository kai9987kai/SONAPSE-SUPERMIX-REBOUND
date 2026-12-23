# Reproduction guide

Work from the REBOUND project root with Git, 64-bit Python 3.12 and NumPy 2.3.5. Allow at least 700 MB free for a new checkout and more for separate builds. The optional full upstream PARALLAX cold rebuild has its own larger reserve. Local scripts never change upstream defaults. C and viewer builds are optional. The recorded HTML and ZIP verifier work without any installed model.

## 1 · Check identity

Use an existing interpreter with the pinned requirements or create an isolated environment as below. Commands assume PowerShell. Use the same Python executable throughout the study. A separate Python environment can run Playwright.

```powershell
python -B release/verify.py
py -3.12 -m venv .venv
$py = (Resolve-Path .venv/Scripts/python.exe).Path
& $py -m pip install -r requirements.txt
$env:OPENBLAS_NUM_THREADS="1"
$env:OMP_NUM_THREADS="1"
$env:MKL_NUM_THREADS="1"
$env:PYTHONDONTWRITEBYTECODE="1"
$env:PYTHONUTF8="1"
& $py -B -m bench.setup --fetch
& $py -B -m bench.freeze
& $py -B -m bench.device_review --out .work/devices.json
```

The first fetch uses the single pinned PARALLAX Git revision. With .upstream/p already present use bench.setup without --fetch. It checks the release inventory. Subsequent policy runs are offline. The lock verifier checks code and model identities before test work. A frozen study includes its original development receipts. Never replace those with a fresh run. The offline ZIP has the same relative paths and excludes upstream code. On Unix use python3.12 and equivalent exported variables.

To review the archived results **without fetching any upstream code**, use the standard library verifier followed by the NumPy review. The review checks the frozen file set, every logical shard, the two fresh replay digests, the outcome pairs, the one-sided decisions and all alternative directions. It recomputes the bootstrap distribution by convolution. This is a separate sensitivity check. The sealed Monte Carlo decisions stay unchanged. Run the independent physics program for full step-by-step reconstruction of the actual five arms.

```powershell
& $py -B -m release.review --out .work/review.json
& $py -B -m bench.report --out .work/RESULTS.md
Get-FileHash .work/RESULTS.md,reports/RESULTS.md -Algorithm SHA256
foreach ($panel in "confirm","repeat") {
  & $py -B bench/independent.py "reports/runs/$panel"
}
```

For this Windows laptop the Python Store 3.12 executable with NumPy 2.3.5 was selected explicitly. The default PATH Python had NumPy 2.4.3. Check the runtime before timing.

```powershell
& $py -c "import sys,sysconfig,numpy; print(sys.version,sysconfig.get_platform(),numpy.__version__)"
```

## 2 · Run tests and smoke

```powershell
& $py -B -m unittest discover -s tests -v
& $py -B -m bench.shards smoke --full
& $py -B bench/independent.py .work/runs/smoke
& $py -B -m bench.replay .work/runs/smoke --full
```

Smoke has 16 donors, 25 linked receiver conditions and five methods. It uses the preselection three-frame default. Study arms use four. Checks include the original two-controller traces, ambiguity, malformed data, saturated runs, state restore, no-change parity, exact previous-command semantics and injected shard corruption in a temporary directory.

## 3 · Historical evidence and development

```powershell
& $py -B -m bench.history
& $py -B -m bench.history --all --out .work/history.json
& $py -B -m bench.fixtures --out .work/fixtures
& $py -B -m bench.development --out .work/grid.json
& $py -B -m bench.learn --out .work/selector
```

The history command does fresh inference on the public examples and verifies their full recorded frames. --all adds the original 1,760-row smoke through the upstream ES-screen API and a paired recount of both complete locked studies. The selector command refits the packed ensemble on sealed train rows and validates actual controller choices. Compare the resulting selector.json to configs/selector.json. The upstream unit suite can also be run with python -B -m unittest discover -s tests -v from .upstream/p/v1. Two upstream storage tests require their own free-space reserve. See [source notes](SOURCES.md).

To verify AXIOM in a separate clean checkout of revision 1817dd936a937b3bb4e17b45033b10b26e7ee896, run the following from that repository with a new output name outside the tree.

```powershell
& $py -B -m scripts.check_motion --full --record ../motion-check.json
```

To regenerate all identities without policies, then repeat training and development simulation into new files, use AC power.

```powershell
& $py -B -m bench.cohort --out .work/new-rosters
& $py -B -m bench.shards train --full --workers 3
& $py -B -m bench.shards development --full --workers 3
& $py -B -m bench.development --runs .work/runs --out .work/new-grid.json
& $py -B -m bench.learn --runs .work/runs --out .work/new-selector
```

Compare canonical roster hashes with configs/splits.json and per-shard logical hashes with the archived markers. Elapsed times, host identity, compressed container bytes across zlib versions and seal digests involving new timing records can vary. The labels, payload, decisions and episode records are the functional comparisons. The original selection was frozen at the commit in configs/freeze.json. New arms or thresholds require a new project version and new cohorts.

The [secondary confidence comparison](extras/DESIGN.md) was added after scoring. Reproduce it only on the original train and development splits with the following command. It cannot register a new candidate or open a locked panel.

```powershell
& $py -B -m extras.compare --prefixes-only --out .work/confidence
& $py -B -m extras.compare --out .work/confidence
```

The short version replays the 62 train and 71 development opportunities once, computes all 19 table decisions and scores the archived continuations. The second command also reruns the actual selected controllers on the 71 triggered development trajectories per table. Run the longer check on AC. Compare the decisions and score fields, since the flag and number of extra replays differ.

## 4 · Bounded and full execution

The default run root is .work/runs. reports/runs contains the archived study. Run a half-open range, restart with the exact command, or fill the remaining shards with --full. The maximum is four local processes. AC loss stops eligibility for new study shards. Start long Unix runs only on mains power. There is no distributed training or shared device memory.

```powershell
& $py -B -m bench.shards confirm --range 0 2 --workers 2
& $py -B -m bench.shards confirm --full --workers 4
& $py -B -m bench.shards repeat --full --workers 4
```

For two laptops on identical code and allocations, have laptop A execute confirmation --range 0 78 and repeat --range 0 90. Laptop B uses confirmation --range 78 156 and repeat --range 90 180. Each works in its own root. Compare plan.json byte-for-byte, collect the disjoint numbered .ok and .jsonl.gz pairs into one panel directory with that plan, and never copy lock files. Reject duplicate indices, changed plans or any invalid record. To inspect a fresh bounded run, use --root with a new directory. The runner never repairs a corrupt completed shard by overwriting it. A partial write without a marker can be finished only with identical content. Use a hard-link-capable local filesystem, such as NTFS. Each 32-group marker is a durable checkpoint. Invalids block scoring.

## 5 · Seal and independently score

Full runs seal automatically. For a collected split run, seal it explicitly. The independent program reads the plan, group roster and compressed rows directly. It rebuilds sensor inputs, solves physical transitions, checks the full input/command hashes and recounts every pair without importing any controller. The study scorer repeats the audit and requires all pair totals to agree. These commands target the new run directory.

```powershell
foreach ($panel in "confirm","repeat") {
  & $py -B -m bench.shards $panel --seal
  & $py -B bench/independent.py ".work/runs/$panel"
  & $py -B -m bench.score $panel --runs .work/runs --out .work/analysis
  & $py -B -m bench.replay ".work/runs/$panel" --full --workers 3
}
```

To score the archived receipts directly, omit --runs from bench.score, set a fresh --out directory and pass reports/runs/confirm or reports/runs/repeat to the other two checks. Fresh marker timestamps alter the seal. The statistical outputs use fixed seeds. Do not pool populations. The separate command below replays all old whole-line cases using archived donors. It is descriptive.

```powershell
& $py -B -m bench.retrospective --workers 3
& $py -B -m bench.timing --out .work/timing.json
```

For interruptible verification of the archived runs, use the block wrapper. It passes every group through the frozen replay function and records progress between groups of 32. The wrapper checks each completed block against the current seal before reusing it. The diagnostics below compute reach and enumerate the four legal directions on identical first-trigger prefixes. They are evaluator-only and run after the scoring decisions.

```powershell
foreach ($panel in "confirm","repeat") {
  & $py -B -m bench.replay_blocks $panel --workers 3
  & $py -B -m bench.diagnose $panel --out ".work/$panel-reach.json"
}
& $py -B -m bench.directions --out .work/directions
```

## 6 · Native guard, browser and package

Use Clang, LLD, llvm-size and llvm-lib on Windows plus Node for the wasm32 test. The optional browser regression uses Chrome and Playwright installed in a separate environment. The live edition compiles the separately obtained PARALLAX receiver and embeds Core28. Keep this edition local. The private build checks both the module and the packed model against reports/bridge.json. The archived module was linked with LLVM 23.1.6. Another toolchain can produce a different module. Do not change the archived digests to force a match. The recorded viewer needs neither a compiler nor the private module.

```powershell
$env:Path="C:\Program Files\LLVM\bin;$env:Path"
& $py -B -m runtime.check
& $py -B -m runtime.bridge
& $py -B -m studio.build --locked --out .work/replay.html
& $py -B -m studio.build --locked --live --out .work/live.html
python -B -m studio.browser_test --live .work/live.html --replay .work/replay.html
Get-FileHash .work/replay.html,studio/index.html -Algorithm SHA256
python -B release/verify.py
```

To exercise the integrated C receiver on the saved panels, build private.wasm as above. First use two 32-group shards from each panel, then the complete streamed audit if resources permit. Use AC and at least 800 MB free. All compiler outputs, serialized input streams, partial batches and local checkpoints stay in .work. Resume with the same commands and toolchain. The native test invokes each step again from a restored copy. The WebAssembly test loads exactly the module used by the lab.

```powershell
& $py -B -m runtime.stream --first 2 --workers 2
& $py -B -m runtime.conformance --first 2 --out .work/sample.json
& $py -B -m runtime.stream --full --workers 3
& $py -B -m runtime.conformance --full --out .work/full.json
```

To build a new archive from the complete local Git checkout with the reviewed files tracked, run the two commands below. Existing manifests and packaged evidence are write-once. Identical builds are accepted. Distribution and service-specific instructions live in [release/PUBLISH.md](release/PUBLISH.md).

```powershell
& $py -B -m release.build --out .work/dist
python -B release/verify.py --zip .work/dist/SONAPSE-SUPERMIX-REBOUND-rc1.zip
```
