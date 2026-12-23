# Portable late search

The [standalone WebAssembly module](guard.wasm) implements the guard alone. It occupies 4,075 bytes on disk and has one fixed 64 KiB page, zero imports and no network dependency. The [JavaScript wrapper](portable.mjs) reads 55 float32 values or 220 little-endian bytes. It requires an explicit rule. Use the same four-byte reset advice and base receiver as the experiment for a full deployment. No checkpoint weights are in this module.

## Minimal Node example

Run from the project root. The four fabricated sensor frames here exercise the API. They are separate from the navigation evidence.

```js
import {readFileSync} from "node:fs";
import {createGuard} from "./late/native/portable.mjs";

const bytes = readFileSync("late/native/guard.wasm");
const guard = createGuard(bytes, "full-return");
let previous;
const decide = (side, proposal) => {
    const frame = new Float32Array(55);
    frame[6] = side;
    frame[54] = 1;
    if (previous !== undefined) frame[50 + previous] = 1;
    const out = guard.step(frame, proposal);
    previous = out.action;
    return out;
};
decide(1, 1);
decide(0, 0);
decide(1, 3);
const saved = guard.snapshot();
const prior = previous;
console.log(decide(0, 0)); // action 3, reason "late", spent true
guard.restore(saved);
previous = prior;
console.log(decide(0, 0)); // same decision
guard.reset();
```

The wrapper accepts an optional third boolean to select the fixed-left control. Each instance owns its own state. Copy the 32-byte snapshot with the associated original controller state for an application checkpoint. Restoring only these 32 bytes cannot reconstruct the base network, its registers, or the simulator. A mode mismatch or a malformed representational field is an error. Valid encoding alone does not authenticate history.

## C99

Include [late.h](late.h) and link [late.c](late.c), [cycle.c](../../cycle/native/cycle.c) and [rebound.c](../../runtime/c99/rebound.c). The model-free transition has no required heap. Use the caller-owned 32-byte state. The `rb_late_reset` call sets it to all zeros. Pass the 220 raw observation bytes, proposal 0/1/2/3 in north/south/west/east order and mode 1 to `rb_late_step`. Negative means invalid input and leaves guard state unchanged. Otherwise the low two bits are the issued action, and the high bits encode wait, unknown, spent, repeat, cycle and late in that order. Use `rb_late_restore` to validate a saved state before continuing. The integrated [adapter](adapter_late.c) runs the upstream receiver and commits its issued action. It expects little-endian binary32 and the pinned PARALLAX ABI. An adapter failure terminates a trial. No claim of rolling back an already executed base-network update is made.

| Mode | Key | Condition | Direction |
| --- | --- | --- | --- |
| 1 | 25 walls | Tried proposal | Least recent, selected |
| 2 | Central 9 walls | Tried proposal | Least recent, development |
| 3 | 25 walls | Any proposal | Least recent, development |
| 4 | Central 9 walls | Any proposal | Least recent, development |
| 5 through 8 | As above | As above | Always left at the late window |

## Validation

```powershell
node late/native/test_portable.mjs
python -B -m late.portable
```

The first command checks the packaged bytes against [serialized reference transitions](guard-vectors.gz). The second also rebuilds with Clang and compares module hashes. Full factual checks require replay caches from [the reproduction guide](../REPRODUCE.md). Native and integrated Wasm builds also require the pinned external controller. Keep private model-backed binaries out of the public kit.
