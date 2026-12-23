# Use the standalone cycle guard

[guard.wasm](guard.wasm) is a **1,867-byte** module compiled from [cycle.c](cycle.c) and the parent [RC1 guard](../../runtime/c99/rebound.c). It has no imports, neural model, donor logic or simulator. It can filter commands proposed by an existing controller that uses the [same observation format](../DATA.md). It cannot navigate on its own.

## Check it with Node

From the root of the extracted package, run the following without a package installation or network connection. The tests use Node built-ins, the packaged module and [14,649 compressed transition vectors](guard-vectors.gz). The vectors come from the abstract input generator in [conformance.py](../conformance.py). Their uncompressed hash is fixed by the original smoke receipt. The tests cover invalid input, pickup and missing readings, reset, a restored partial window, and a spent allowance.

```powershell
node cycle/native/test_portable.mjs
```

The following example is a synthetic interface check. It starts from two empty patches that differ at one wall cell. Four proposals alternate north, south, north, south. The last proposal becomes east. The previous-command flags describe what the caller issued. They carry no information about motion.

```powershell
@'
import { readFileSync } from "node:fs";
import { createGuard } from "./cycle/native/portable.mjs";
const guard = createGuard(readFileSync("cycle/native/guard.wasm"));
let previous = -1;
for (const proposal of [0, 1, 0, 1]) {
    const obs = new Float32Array(55);
    obs[1] = proposal;
    if (previous >= 0) obs[50 + previous] = 1;
    const result = guard.step(obs, proposal);
    console.log(result);
    previous = result.action;
}
'@ | node --input-type=module
```

The final output is `{ action: 3, reason: 'cycle', spent: true }`. In an application, obtain the patch from the environment independently of the proposal. Update the original controller's last command to the **issued** command even if it was blocked. Never call the policy a second time or grant another move.

## JavaScript interface

* Create one instance per agent using `createGuard(binary)` for either trigger or `createGuard(binary, "cycle")` for alternating only. The binary can be a buffer source or a precompiled `WebAssembly.Module`. An instance has its own fixed 64 KiB WebAssembly memory page. A new episode requires `reset()`.
* Call `step(obs, proposal)` once per ordinary command. Use a 55-element Float32Array or a Uint8Array containing exactly 220 little-endian bytes. Wall entries 0–24 are 0 or 1 with −1 marking an erasure. Resource flags 25–49, previous command 50–53 and pickup 54 are binary. Commands are north 0, south 1, west 2, east 3.
* Read `action`, `reason` and `spent`. Reasons are `wait`, `unknown`, `spent`, `repeat` and `cycle`. The first substitution spends the entire allowance. An unknown patch clears the observation history and preserves the spent flag. The caller owns the 60-command limit.
* `snapshot()` returns a detached 19-byte copy. `restore(bytes)` validates its structure before use. Keep the same mode and restore the controller and environment at the same decision boundary. A guard snapshot alone cannot reconstruct a mission, authenticate a history or enforce a clock. Guard state is 19 bytes. WebAssembly memory and JavaScript runtime overhead are separate costs.

## C99 interface and rebuilding

Compile [cycle.c](cycle.c) and [rebound.c](../../runtime/c99/rebound.c) with the include path `runtime/c99`. Include [cycle.h](cycle.h) and reserve one `rb_cycle_state`. The public calls are `rb_cycle_reset`, `rb_cycle_restore` and `rb_cycle_step`. The step returns the command plus four times the event index, or a negative value on rejection. The two C files need no heap. The separate [receiver adapter](receiver.c) links to the pinned upstream model.

With Python 3.12, Clang and LLD 23.1.6 and Node 24.13.1 in PATH, rebuild into a new directory and compare digests. The rebuild uses only the standard library and the packaged sources. Other toolchains can produce different modules.

```powershell
python -B -m cycle.portable --out .work/recheck/guard.wasm --report .work/recheck/portable.json
Get-FileHash .work/recheck/guard.wasm,cycle/native/guard.wasm
```

For the optional full comparison, regenerate both decision streams using the [replay commands](../REPRODUCE.md) on AC, then rerun the build with `--full` and a fresh report path. That pass provides the guard only with the observation and original proposal at each tick. It checks the chosen command, reason, shared budget and all 19 state bytes against the stream. The original deployment and integrated native comparisons separately check how the controller produced each proposal.
