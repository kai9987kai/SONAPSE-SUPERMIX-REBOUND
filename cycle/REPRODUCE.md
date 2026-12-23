# Reproduce the cycle study

Start in the directory containing `cycle`, `bench` and `SHA256SUMS`. In the combined ZIP the root documents describe RC1. This directory holds the follow-up. Both scored cohorts are now retired. Recomputing them checks the implementation and records. A new claim requires new assignments.

## Read the kit offline

Open [the recorded comparison](studio/index.html) directly in a browser. It needs no server, upstream checkout or network. Verify the two inventories with Python 3.12 and the standard library. The ZIP check expects the original filename and the matching SHA-256 sidecar next to it.

```powershell
python -B cycle/verify.py
python -B cycle/verify.py --zip dist/SONAPSE-SUPERMIX-REBOUND-CYCLES.zip
python -B release/verify.py
```

If you have an extracted copy alone use the first and last commands. The indexes establish internal consistency. Anyone receiving a copy from another person should also compare the ZIP digest against an independently obtained value. The indexes and the local Git history are not external timestamps.

The [standalone guard](native/README.md) runs without Python or a checkpoint. Use `node cycle/native/test_portable.mjs` to test the packaged WebAssembly against the same abstract vectors as the integrated receiver. Only rebuilding requires the C toolchain.

## Recount the recorded runs without a policy

Use Python 3.12 and NumPy 2.3.5 from the root [requirements file](../requirements.txt). On Windows the original research interpreter was x64 Python 3.12.10 on an ARM64 host. These PowerShell commands assume an isolated environment or an equivalent pinned interpreter.

```powershell
py -3.12 -m venv .venv
$py = (Resolve-Path .venv/Scripts/python.exe).Path
& $py -m pip install -r requirements.txt
$env:OPENBLAS_NUM_THREADS="1"
$env:OMP_NUM_THREADS="1"
$env:MKL_NUM_THREADS="1"
$env:PYTHONDONTWRITEBYTECODE="1"
$env:PYTHONUTF8="1"
& $py -B -c "import sys, numpy; print(sys.version, numpy.__version__)"
& $py -B -m cycle.review --out .work/recheck/review.json
Get-FileHash .work/recheck/review.json,cycle/reports/review.json
& $py -B -m cycle.report --out .work/recheck/tables
Get-FileHash .work/recheck/tables/RESULTS.md,cycle/reports/RESULTS.md
& $py -B -m cycle.automaton --out .work/recheck/automaton.json
& $py -B -m cycle.diagnostic --out .work/recheck/feasibility
& $py -B -m cycle.last_item --out .work/recheck/visibility
& $py -B -m cycle.studio.audit --out .work/recheck/recorded-cases.json
foreach ($panel in "confirm","repeat") {
    Get-FileHash ".work/recheck/visibility/$panel-last-item.json","cycle/reports/$panel-last-item.json"
}
Get-ChildItem .work/recheck/tables -File | ForEach-Object {
    if ((Get-FileHash $_.FullName).Hash -ne (Get-FileHash "cycle/reports/$($_.Name)").Hash) {
        throw "Table mismatch in $($_.Name)"
    }
}
```

Only the dependency install requires a package source. The review reads every stored record, verifies markers, reported pair counts, all 26 decisions, deployment digest links and every directional branch. It uses integer convolution to assess the sensitivity of the locked Monte Carlo analysis. It does not rerun the neural controllers. The report renderer formats the archived results. The following stronger check reconstructs every step using independent geometry and recomputes the locked score including resampling. Use AC power.

**The short route is a single offline command.** Run the smoke case first. The second call requires mains power and recomputes the physics and locked scores for both panels, comparing all five resulting files against the recorded bytes. The new [recheck utility](recheck.py) can use up to four workers to write checksummed blocks, then runs the original serial reader and scorer. Run from the same directory to resume. For a cold check supply a new output folder. A numerical mismatch on a different platform leaves the newly computed file for comparison.

```powershell
& $py -B -m cycle.recheck smoke --workers 2
& $py -B -u -m cycle.recheck all --workers 2
```

**For the original commands below use one worker per panel.** The frozen multiworker physics code could not send a local dictionary factory between Python processes on a cold cache. This happened after both outcome panels were sealed. The recorded analysis used the unchanged one-worker path in separate processes for the two panels. The recheck utility addresses only the transfer of results across processes. Its workers invoke the same frozen function and return only the batch number. The deployment runner uses different worker code and supports up to four workers.

```powershell
foreach ($panel in "confirm","repeat") {
    & $py -B -m cycle.score "cycle/reports/runs/$panel" --workers 1 --cache .work/recheck/physics --out .work/recheck/scores
    if ($LASTEXITCODE -ne 0) {throw "Recount stopped on $panel"}
    foreach ($suffix in ".json","-independent.json") {
        $a=(Get-FileHash ".work/recheck/scores/$panel$suffix").Hash
        $b=(Get-FileHash "cycle/reports/$panel$suffix").Hash
        if ($a -ne $b) {throw "Inspect $panel$suffix before continuing"}
    }
}
```

The [score](score.py) calls the [independent physics checker](independent.py). To run only the physical pass, use `& $py -B -m cycle.independent cycle/reports/runs/confirm --workers 1 --out .work/recheck/physics-only.json`. The independent checker imports no agent, upstream world or study scorer. Floating point bounds can differ at the last bit on a different numeric platform. Check integer outcomes, logical row digests, decisions and numeric differences separately. Never replace the original evidence.

## Reproduce the policy runs

The [parent sources](../SOURCES.md) and [setup](../bench/setup.py) pin PARALLAX to `8fa39f85664ad89b6d35033883e03b14a6f0c362`. The first setup step needs Git and network access only when the upstream checkout is absent. Keep the original checkout and archives intact. Long jobs require mains power. Have working space for the upstream checkout, regenerated streams and checkpoints in addition to the 600 MB minimum reserve enforced by the runner.

```powershell
if (!(Test-Path .upstream/p)) {
    & $py -B -m bench.setup --fetch
}
& $py -B -m bench.setup
& $py -B -m bench.freeze
& $py -B -m cycle.lock
& $py -B -m unittest discover -s tests -v
& $py -B -m unittest discover -s cycle/tests -v
& $py -B -m cycle.runner smoke --root .work/recheck/runs --full
& $py -B -m cycle.independent .work/recheck/runs/smoke --out .work/recheck/smoke-physics.json
& $py -B -m cycle.runner smoke --root cycle/reports/runs --full --replay .work/recheck/smoke-replay.json
```

Use the original input receipts to run every deployment again. The replay mode regenerates the donor, all nine receiver trajectories, physical outcomes and serialized inputs. It compares each uncompressed canonical group byte for byte with the original before marking a batch complete. The replays below populate the default private stream cache used by the native tests.

```powershell
foreach ($panel in "confirm","repeat") {
    & $py -B -u -m cycle.runner $panel --root cycle/reports/runs --full --workers 3 --replay ".work/recheck/$panel-replay.json"
    if ($LASTEXITCODE -ne 0) {throw "Replay stopped on $panel"}
    & $py -B -m cycle.directions $panel --out .work/recheck/branches
    if ($LASTEXITCODE -ne 0) {throw "Direction check stopped on $panel"}
}
```

To regenerate a separate sealed run with fresh timing metadata use `& $py -B -m cycle.runner confirm --root .work/newrun --workers 3 --full` and likewise for `repeat`. Compare the per-shard logical hashes and all outcome counts. The new seal includes host and timing records, so its digest can change. To run only one block replace `--full` with `--range 0 1`. Ranges are half-open. A stopped run resumes by repeating the same invocation. The runner checks completed blocks and skips those that match. For a cold independent deployment replay use a new cache directory with `--cache .work/cold/replay` and a new replay report path. Preserve invalid records for inspection. An interrupted machine is never grounds for removing failed missions.

## Split a deployment across two laptops

On identical inputs use disjoint half-open ranges. Each machine runs its own local Python workers. For example, use the first command on laptop A and the second on laptop B. After both have stopped, bring the two complete part directories to one machine under the indicated paths. Keep their plan, all marker and data files and any invalid logs. The collector ignores OS lock files. It rejects duplicate indices, incompatible plans, invalid groups, missing blocks and conflicting contents.

```powershell
& $py -B -m cycle.runner confirm --root .work/partA --range 0 232 --workers 2
& $py -B -m cycle.runner confirm --root .work/partB --range 232 464 --workers 2
& $py -B -m cycle.collect confirm .work/partA/confirm .work/partB/confirm --out .work/joined/confirm
& $py -B -m cycle.score .work/joined/confirm --workers 1 --out .work/joined/scores
```

Use the same ranges for the repeat, replacing the panel name throughout. The collecting laptop checks the pinned upstream revision. Collection writes a fresh output directory and its seal without replacing completed records. A single-host split and reassembly tests only file compatibility. It cannot establish hardware agreement.

## Regenerate the assignment checks

These are optional longer jobs. Allocation and legacy audits use the pinned upstream sources. The device allocation program uses write-once output and accepts a pre-existing file only when it regenerates the exact bytes. The layout generator can write into a fresh directory. The two audit commands check the archived assignments.

```powershell
& $py -B -m cycle.devices
& $py -B -m cycle.population --out .work/recheck/configs --cache .work/recheck/allocation
& $py -B -m cycle.audit devices --out .work/recheck/devices.json
& $py -B -m cycle.audit layouts --out .work/recheck/layouts.json
& $py -B -c "from cycle.timing import measure; from bench.files import save; save('.work/recheck/timing.json',measure())"
```

The [pre-run timing measurement](reports/timing.json) is frozen and machine dependent. The timing module's main command targets the study receipt, so the example writes a new measurement separately.

## Build and test the optional local live receiver

The recorded browser build is already in the kit. The live build embeds the separately retrieved model and WebAssembly receiver. Keep it local. The tested environment used Clang, LLVM tools and LLD 23.1.6, Node v24.13.1 and a separate Playwright environment with Chrome. On the original Windows ARM64 host the test covered native ARM64, emulated x64, both with bounds and undefined-behavior traps, plus Node WebAssembly. Other platforms can produce different binaries and target sets. The live builder enforces the original module and checkpoint hashes. A mismatch must be investigated separately.

```powershell
$env:Path="C:\Program Files\LLVM\bin;$env:Path"
& $py -B -m cycle.conformance --smoke --out .work/recheck/native-smoke.json
& $py -B -m cycle.conformance --full --out .work/recheck/native-full.json
& $py -B -m cycle.portable --full --out .work/recheck/guard.wasm --report .work/recheck/standalone.json
& $py -B -m cycle.studio.build --out .work/recheck/recorded.html
& $py -B -m cycle.studio.build --live --out .work/recheck/live.html
python -B -m cycle.studio.browser_test --replay .work/recheck/recorded.html --live .work/recheck/live.html --shots .work/recheck/shots --out .work/recheck/browser.json
python -B -m cycle.studio.portable_test --out .work/recheck/browser-portable.json
```

Use `--examples` with either browser build to check the historical fixtures alone. A warm conformance run can reuse verified checkpoints in `.work/cycle/checks`. Use a new extraction and working directory for a cold run. The browser checks every case in the selected library, including every alternating-first turn by CX and MX. Full deployment replay separately checks all episodes.

## Distribution boundary

The combined ZIP includes the original RC1 evidence, cycle code, standalone model-free guard, locked inputs, scores, diagnostic continuations and the recorded lab. The new manifest covers only the `cycle` tree. Neither upstream model bytes nor the private build and frame caches are in this package. From the clean release Git checkout with the original RC1 ZIP present, `& $py -B -m cycle.package --zip .work/recheck/SONAPSE-SUPERMIX-REBOUND-CYCLES.zip` recreates the combined archive. The manifest is an authoring step taken before the final inventory commit. A recipient needs only the verifier. The [parent source and licensing notes](../SOURCES.md) still apply. There has been no upload, default change or upstream merge.
