// No upstream model or additional JavaScript packages required.
import { strict as assert } from "node:assert";
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { resolve } from "node:path";
import { createHash } from "node:crypto";
import { createGuard, rules } from "./portable.mjs";

const args = process.argv.slice(2);
const binary = readFileSync(args[0] ?? new URL("guard.wasm",import.meta.url));
const module = new WebAssembly.Module(binary);
const hash = value => createHash("sha256").update(value).digest("hex");
assert.deepEqual(WebAssembly.Module.imports(module), []);
assert.deepEqual(WebAssembly.Module.exports(module).map(x=>x.name).sort(),
    ["__heap_base","memory","rb_late_reset","rb_late_restore","rb_late_step"]);
const memory = new WebAssembly.Instance(module).exports.memory;
assert.equal(memory.buffer.byteLength,65536);
assert.throws(()=>memory.grow(1),RangeError);
assert.throws(()=>createGuard(binary,"different"),RangeError);
const modes=[null,...[false,true].flatMap(fixed=>rules.map(rule=>createGuard(module,rule,fixed)))];
const guard=modes[1];
const reasons=["wait","unknown","spent","repeat","cycle","late"];

function example() {
    const A = new Float32Array(55), B = new Float32Array(55);
    B[1]=1;
    const run = (a,p) => guard.step(a,p);
    assert.equal(run(A,0).reason,"wait");
    B[50]=1;
    run(B,1);
    A[51]=1;
    run(A,0);
    const before=guard.snapshot();
    assert.deepEqual(run(B,1),{action:3,reason:"cycle",spent:true});
    const after=guard.snapshot();
    guard.reset();
    guard.restore(before);
    before.fill(255);
    assert.deepEqual(run(new Uint8Array(B.buffer),1),{action:3,reason:"cycle",spent:true});
    assert.deepEqual(guard.snapshot(),after);
    for (const faulty of [new Float32Array(54), new Uint8Array(221), "bad", null]) {
        assert.throws(()=>run(faulty,0),TypeError);
    }
    for (const proposal of [4,-1,1.5,NaN,"2",4294967296]) assert.throws(()=>run(A,proposal),RangeError);
    for (const v of [NaN,Infinity,-Infinity,0.5]) {
        const x=A.slice();
        x[3]=v;
        assert.throws(()=>run(x,0),RangeError);
    }
    assert.throws(()=>guard.restore(before),RangeError);
    assert.throws(()=>guard.restore(new Uint8Array(18)),TypeError);
    assert.deepEqual(guard.snapshot(),after);
    A[51]=0;
    A[53]=1;
    A[0]=-1;
    assert.deepEqual(run(A,1),{action:1,reason:"unknown",spent:true});
    A[0]=0;
    A[53]=0;
    A[51]=1;
    for (let t=0;t<4;t++) assert.deepEqual(run(A,1),{action:1,reason:"spent",spent:true});
    guard.reset();
    assert.deepEqual(guard.snapshot(),new Uint8Array(32));
    // The fourth observed pickup opens the first return window at A.
    const open=new Float32Array(55),side=new Float32Array(55);
    open[54]=side[54]=1;
    side[6]=1;
    for (const [i,instance] of modes.entries()) {
        if(!instance) continue;
        instance.reset();
        instance.step(side,1);
        instance.step(open,0);
        side[50]=1;
        instance.step(side,3);
        const prior=instance.snapshot();
        open[53]=1;
        const turn=instance.step(open,0);
        assert.deepEqual(turn,{action:i>4?2:3,reason:"late",spent:true});
        instance.restore(prior);
        assert.deepEqual(instance.step(open,0),turn);
        assert.throws(()=>modes[i%8+1].restore(prior),RangeError);
        open[53]=side[50]=0;
    }
}

function vectors() {
    const data=gunzipSync(readFileSync(new URL("guard-vectors.gz",import.meta.url)));
    const expected=JSON.parse(readFileSync(new URL("../reports/conformance-smoke.json",import.meta.url)));
    assert.equal(hash(data),expected.vector_sha256);
    assert.equal(data.toString("ascii",0,4),"AG32");
    const n=data.readUInt32LE(4);
    assert.equal(n,expected.vectors.records);
    assert.equal(data.length,12+n*287);
    const api=new WebAssembly.Instance(module).exports;
    const state=Number(api.__heap_base.value), input=state+32;
    const mem=new Uint8Array(api.memory.buffer);
    for (let i=12;i<data.length;i+=287) {
        mem.set(data.subarray(i,i+32),state);
        mem.set(data.subarray(i+32,i+252),input);
        const code=api.rb_late_step(state,input,data[i+252],data[i+253]);
        assert.equal(code<0?255:code,data[i+254]);
        for(let k=0;k<32;k++) assert.equal(mem[state+k],data[i+255+k]);
    }
    return {vectors:n,vector_sha256:hash(data)};
}

function batch(folder,first,until) {
    const observation=new Uint8Array(220);
    const streams=[];
    let episodes=0,ticks=0,turns=0;
    for(let k=first;k<until;k++) {
        const file=resolve(folder,String(k).padStart(5,"0")+".gz");
        const data=gunzipSync(readFileSync(file));
        streams.push(hash(data));
        let i=0;
        while(i<data.length) {
            const current=modes[data[i+6]+4*(data[i+5]-1)], steps=data[i+7];
            assert.ok(current && steps>0 && steps<=60 && data[i+6]>=1 && data[i+6]<=4);
            current.reset();
            episodes++;
            i+=8;
            let used=0;
            for(let t=0;t<steps;t++,i+=97) {
                for (let j=0;j<55;j++) {
                    const tag=data[i+j];
                    if(tag!==0 && tag!==63 && !(j<25 && tag===191)) throw Error("noncanonical value");
                    observation[j*4+2]=tag===0?0:128;
                    observation[j*4+3]=tag;
                }
                const decision=current.step(observation,data[i+56]);
                if (decision.action!==data[i+56]) used++;
                const code=decision.action+4*reasons.indexOf(decision.reason);
                if(code!==data[i+55]||used>1||decision.spent!==!!used) throw Error("decision mismatch");
                const saved=current.snapshot();
                for(let j=0;j<32;j++) if (saved[j]!==data[i+65+j]) throw Error("state mismatch");
                ticks++;
            }
            turns+=used;
        }
        assert.equal(i,data.length);
    }
    return {episodes,ticks,turns,streams};
}

example();
const output = args.length===4 ? batch(args[1],Number(args[2]),Number(args[3])) :
    {sha256:hash(binary),size:binary.length,imports:0,memory:memory.buffer.byteLength,...vectors()};
console.log(JSON.stringify(output));
