# Reproduce late search after pickup four

Use the directory containing `bench`, `cycle`, `late` and `SHA256SUMS` as the working directory. The root documents describe the first study. The [cycle study](../cycle/README.md) describes the second. All four rosters of this third study are spent. Reproduction checks the same assignments.

## Quick inspection with no model

Open [the recorded lab](studio/index.html) directly in a browser. Use Python 3.12 and the standard library to check an extracted kit. To check the ZIP supply the original name with its matching `.sha256` file beside it. Node can run the portable guard separately.

```powershell
python -B late/verify.py
python -B late/verify.py --zip dist/SONAPSE-SUPERMIX-REBOUND-LATE.zip
node late/native/test_portable.mjs
```

The ZIP check covers the RC1, cycle and late studies, strict entry membership, digest links to the protocol, run seals, native and browser coverage. The folder check verifies indexed files and allows local work products. Obtain a separate copy of the digest for provenance. An internal hash alone cannot establish an independent timestamp.

## Numeric environment

The research interpreter was CPython 3.12.10 x64 running on Windows ARM64 with NumPy 2.3.5. The following PowerShell examples use `$py` for that environment. Skip installation when using an equivalent interpreter. Only installation needs a package source. Run long jobs on mains power and reserve additional disk space for private caches. The deployment runner checks for a 1 GB free-space reserve.

```powershell
py -3.12 -m venv .venv
$py = (Resolve-Path .venv/Scripts/python.exe).Path
& $py -m pip install -r requirements.txt
$env:OPENBLAS_NUM_THREADS = "1"
$env:OMP_NUM_THREADS = "1"
$env:MKL_NUM_THREADS = "1"
$env:PYTHONDONTWRITEBYTECODE = "1"
$env:PYTHONUTF8 = "1"
& $py -B -c "import sys, numpy; print(sys.version, numpy.__version__)"
```

## Offline audit and independent scoring

No original model, simulator or Git checkout is needed for this section. Use a fresh verification directory. The [review](review.py) reads all 398,464 locked outcomes, checks paired effects, budgets, native and replay coverage, reconstructs the physical consequences of the four commands at each late opportunity and recomputes bootstrap sensitivity by convolution. The [case audit](studio/audit.py) compares recorded browser data with the original evidence. The report generator uses the sealed analysis.

```powershell
& $py -B -m late.review --out .work/recheck/review.json
if ($LASTEXITCODE) { throw "Review failed" }
& $py -B -m late.studio.audit --out .work/recheck/recorded-cases.json
if ($LASTEXITCODE) { throw "Case audit failed" }
foreach ($panel in "confirm","repeat") {
    & $py -B -m late.coverage $panel --out .work/recheck
    if ($LASTEXITCODE) { throw "Eligibility audit failed" }
}
& $py -B -m late.report --out .work/recheck/tables
if ($LASTEXITCODE) { throw "Summary failed" }
Get-ChildItem -File .work/recheck,.work/recheck/tables | ForEach-Object {
    if ((Get-FileHash $_.FullName).Hash -ne (Get-FileHash "late/reports/$($_.Name)").Hash) {
        throw "Check the difference in $($_.Name)"
    }
}
```

A stronger check reconstructs every factual episode from recorded commands, including the sensor, pickup, command history, packet, geometry, eligibility and paired outcome. It independently checks development ranking, recomputes the locked scores with the original 50,000 resamples per contrast, reruns the visibility analysis and compares the output bytes. The independent physical implementation never calls the controller. Numeric operations on another platform can differ at the final bit. Keep mismatches for inspection and compare integer results separately.

```powershell
foreach ($panel in "smoke","development","confirm","repeat") {
    & $py -B -u -m late.recheck $panel --workers 2 --out .work/recheck/physics-audit
    if ($LASTEXITCODE) { throw "Independent check failed on $panel" }
}
```

Repeat the command after a stop. Completed blocks are keyed to the seal, inputs and checker. For a cold check use an empty output path. For just one scored population, the underlying command is `& $py -B -m late.score late/reports/runs/confirm --workers 2 --cache .work/recheck/physics --out .work/recheck/scores`.

## Restore the original upstream dependency

Only the next sections need the external PARALLAX v1 checkout, pinned to `8fa39f85664ad89b6d35033883e03b14a6f0c362`. Review [sources and permissions](../SOURCES.md) before fetching. Setup checks the original release. Running the freeze commands with the recorded locks in place verifies them. Preserve every archived file. Use a distinct output path for machine-dependent measurements.

```powershell
if (!(Test-Path .upstream/p)) {
    & $py -B -m bench.setup --fetch
    if ($LASTEXITCODE) { throw "Pinned upstream unavailable" }
}
foreach ($module in "bench.setup","bench.freeze","cycle.lock","late.lock") {
    & $py -B -m $module
    if ($LASTEXITCODE) { throw "Check failed for $module" }
}
foreach ($suite in "tests","cycle/tests","late/tests") {
    & $py -B -m unittest discover -s $suite -v
    if ($LASTEXITCODE) { throw "Tests failed for $suite" }
}
& $py -B -m bench.history --all --out .work/recheck/fixtures.json
& $py -B -u -m late.runner smoke --full --root .work/recheck/runs
& $py -B -m late.independent .work/recheck/runs/smoke --out .work/recheck/smoke.json
& $py -B -m late.selection late/reports/runs/development --out .work/recheck/selection.json
Get-FileHash .work/recheck/selection.json,late/reports/development.json
```

The historical check replays the old fixtures and recounts the published baselines. The fast paired smoke run uses 32 groups and 23 arms, including every development setting. `.work/recheck/runs/smoke/00000.ok` should give `logical` equal to `7c4ceda64cccc1dbababd44baf53a3d645b107d000e3f41c96828bcb38ef967c`. Its elapsed time and seal can change.

## Sealed reruns and diagnostic branches

```powershell
foreach ($panel in "smoke","development","confirm","repeat") {
    & $py -B -u -m late.runner $panel --root late/reports/runs --full --workers 2 --replay ".work/recheck/$panel-replay.json"
    if ($LASTEXITCODE) { throw "Deployment replay stopped on $panel" }
}
foreach ($panel in "confirm","repeat") {
    & $py -B -m late.directions $panel --workers 2 --out .work/recheck/branches
    if ($LASTEXITCODE) { throw "Branch check failed on $panel" }
    & $py -B -m late.diagnostic $panel --out .work/recheck/branches
    if ($LASTEXITCODE) { throw "Mechanism check failed on $panel" }
}
Get-ChildItem -File .work/recheck/branches | ForEach-Object {
    if ((Get-FileHash $_.FullName).Hash -ne (Get-FileHash "late/reports/$($_.Name)").Hash) {
        throw "Inspect $($_.Name)"
    }
}
```

Replay rebuilds the donor and all receiver trajectories, compares the canonical uncompressed data byte for byte and saves lossless frame streams for the new arms in `.work/late/replay`. Keep the default cache for the full native checks. Use `--cache .work/cold/replay` and fresh result paths for separate cold replay. The four-way audit uses original scores and rosters, never changes a primary outcome, and tests directions from the same prefix.

To run a **separate** deployment replace the replay command with `& $py -B -u -m late.runner confirm --workers 2 --root .work/separate --full`, and likewise for `repeat`. `--full` verifies finished batches, completes missing ones and seals. `--range` takes a half-open interval of batch numbers. `--seal` verifies an already complete roster. Compare each `logical` field because timings and host data belong to the new seal. Invalid groups stop the run. Never drop, replace or resample one.

The following example splits the confirmation workload between two matching environments. Run one range per host and bring the two complete panel directories together under the indicated local paths. Copy plans, data, markers and any invalid records. The collector checks missing or overlapping blocks, incompatible plans and changed bytes. Use another destination for the repeat. The [local exercise](reports/collection.json) covered both merge orders on one laptop.

```powershell
& $py -B -m late.runner confirm --workers 2 --range 0 232 --root .work/partA
& $py -B -m late.runner confirm --workers 2 --range 232 464 --root .work/partB
& $py -B -m late.collect confirm .work/partA/confirm .work/partB/confirm --out .work/joined/confirm
& $py -B -m late.score .work/joined/confirm --workers 2 --out .work/joined/scores
```

## Regenerate inventories and recheck separation

Regenerate the mask inventory separately and compare it before using the identical archived mask list to generate both roles' boards. The independent audits use the original assignments. The new timing measurement depends on the host.

```powershell
& $py -B -c "from late.devices import allocate; from bench.files import save; save('.work/regen/configs/devices.json',allocate())"
if ((Get-FileHash .work/regen/configs/devices.json).Hash -ne (Get-FileHash late/configs/devices.json).Hash) { throw "Device list drift" }
& $py -B -u -m late.population --out .work/regen/configs --cache .work/regen/allocation
if ($LASTEXITCODE) { throw "Allocation failed" }
Get-ChildItem -File .work/regen/configs | ForEach-Object {
    if ((Get-FileHash $_.FullName).Hash -ne (Get-FileHash "late/configs/$($_.Name)").Hash) { throw "Mismatch in $($_.Name)" }
}
& $py -B -m late.audit devices --out .work/regen/devices.json
& $py -B -m late.audit layouts --out .work/regen/layouts.json
& $py -B -c "from late.timing import measure; from bench.files import save; save('.work/regen/timing.json',measure())"
```

## Native receiver and browser lab

The recorded lab is ready to open. Rebuilding both versions requires the pinned upstream receiver. Use Clang, LLD and LLVM tools 23.1.6, Node 24.13.1 and the Windows native build environment described in [engineering](ENGINEERING.md). The original Playwright environment was separate and used installed Chrome. `python` below denotes the interpreter with Playwright and the numeric dependencies. The private live file embeds the original model locally. Never include it in a distribution.

```powershell
$env:Path="C:\Program Files\LLVM\bin;$env:Path"
& $py -B -m late.conformance --smoke --out .work/recheck/native-smoke.json
& $py -B -m late.conformance --full --out .work/recheck/native-full.json
& $py -B -m late.portable --full --out .work/recheck/guard.wasm --report .work/recheck/standalone.json
& $py -B -m late.studio.build --out .work/recheck/recorded.html --also-live .work/recheck/live.html
& $py -B -m late.studio.audit --file .work/recheck/recorded.html --out .work/recheck/studio-check.json
python -B -m late.studio.browser_test --replay .work/recheck/recorded.html --live .work/recheck/live.html --shots .work/recheck/shots --out .work/recheck/browser.json
python -B -m late.studio.portable_test --out .work/recheck/browser-portable.json
```

The integrated receiver checks require the full replay cache. `--examples` on the lab builder creates a shorter historical and development preview. The private live build enforces the original module and model hashes. The public standalone Wasm component is a guard only. See [its API and C99 integration](native/README.md). For packaging or verification of a separate export see [distribution](DISTRIBUTION.md).
