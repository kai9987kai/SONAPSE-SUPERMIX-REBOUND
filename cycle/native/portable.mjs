// Model-free adapter for the separately compiled 19-byte guard.
// The caller owns the original controller, its command history and the clock.
const reasons = ["wait", "unknown", "spent", "repeat", "cycle"];

export function createGuard(binary, mode = "either") {
    const selected = mode === "either" ? 1 : mode === "cycle" ? 2 : 0;
    if (!selected) throw new RangeError("Expected either or cycle");
    const module = binary instanceof WebAssembly.Module ? binary : new WebAssembly.Module(binary);
    if (WebAssembly.Module.imports(module).length) throw new TypeError("Expected a standalone guard");
    const api = new WebAssembly.Instance(module).exports;
    const base = api.__heap_base.value;
    const input = base + 32;
    const bytes = new Uint8Array(api.memory.buffer);
    const view = new DataView(bytes.buffer, input, 220);

    function reset() {
        api.rb_cycle_reset(base);
    }
    function snapshot() {
        return bytes.slice(base, base + 19);
    }
    function restore(data) {
        if (!(data instanceof Uint8Array) || data.byteLength !== 19) {
            throw new TypeError("Expected 19 snapshot bytes");
        }
        bytes.set(data, input);
        if (api.rb_cycle_restore(base, input) !== 0) throw new RangeError("Invalid snapshot");
    }
    function step(observation, proposal) {
        if (!Number.isInteger(proposal) || proposal < 0 || proposal > 3) {
            throw new RangeError("Expected N=0, S=1, W=2 or E=3");
        }
        if (observation instanceof Uint8Array && observation.length === 220) {
            bytes.set(observation, input);
        } else if (observation instanceof Float32Array && observation.length === 55) {
            for (let i = 0; i < 55; i++) view.setFloat32(4*i, observation[i], true);
        } else {
            throw new TypeError("Expected 55 float32 values or 220 little-endian bytes");
        }
        const code = api.rb_cycle_step(base, input, proposal, selected);
        if (code < 0) throw new RangeError("Invalid sensor observation");
        return { action: code & 3, reason: reasons[code >> 2], spent: bytes[base+9] === 1 };
    }
    reset();
    return Object.freeze({ step, reset, snapshot, restore });
}
