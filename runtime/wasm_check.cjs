"use strict";
const fs = require('node:fs');
const assert = require('node:assert/strict');
const [binary, vectors] = process.argv.slice(2);
const mod = new WebAssembly.Module(fs.readFileSync(binary));
assert.deepEqual(WebAssembly.Module.imports(mod),[]);
const api = new WebAssembly.Instance(mod).exports;
const trials = fs.readFileSync(vectors);
assert.equal(trials.length % 245,0);
const base = Number(api.__heap_base.value);
api.memory.grow(1);
const bytes = new Uint8Array(api.memory.buffer);
for (let k=0; k<trials.length; k+=245){
    const x = trials.subarray(k,k+245);
    bytes.set(x,base+16);
    api.rb_reset_v1(base);
    assert.equal(api.rb_restore_v1(base,base+16),0);
    const got = api.rb_step_v1(base,base+26,...x.subarray(230,234));
    assert.equal(got, x[234]===255?-1:x[234]);
    assert.deepEqual(Buffer.from(bytes.slice(base,base+10)),x.subarray(235));
}
console.log(JSON.stringify({decisions:trials.length/245,imports:0,node:process.version,arch:process.arch}));
