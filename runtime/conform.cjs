// Test the very same integrated module and imports used by the offline lab.
"use strict";
const fs = require("node:fs");
function requireMatch(ok, reason) {
    if (!ok) throw new Error(reason);
}
async function main() {
    const blob=fs.readFileSync(process.argv[2]);
    const file=fs.readFileSync(process.argv[3]);
    let mem;
    const {instance}=await WebAssembly.instantiate(blob,{env:{
        expf:Math.exp, tanhf:Math.tanh,
        memset:(a,c,n)=>{mem.fill(c,a,a+n);return a},
        memcpy:(a,b,n)=>{mem.copyWithin(a,b,b+n);return a}
    }});
    const api=instance.exports;
    api.memory.grow(1);
    mem=new Uint8Array(api.memory.buffer);
    let next=Number(api.__heap_base.value);
    const alloc=n=>{const addr=next;next+=(n+15)&~15;return addr};
    const input=alloc(4888),model=alloc(api.px_size(3)),obs=alloc(220),work=alloc(api.px_size(1));
    const output=alloc(api.px_size(2)),agent=alloc(api.px_size(0)),guard=alloc(10);
    const dv=new DataView(mem.buffer);
    requireMatch(file.toString("ascii",0,4)==="RBC1","header");
    const episodes=file.readUInt32LE(4),total=file.readUInt32LE(8);
    mem.set(file.subarray(12,4900),input);
    requireMatch(!api.px_unpack(model,input,4888),"checkpoint");
    let i=4900,ticks=0;
    for (let ep=0;ep<episodes;ep++) {
        const mode=file[i+4],armed=file[i+5],h=file[i+6],length=file[i+7];
        mem.set(file.subarray(i,i+4),input);
        api.px_init(agent,mode);
        requireMatch(api.px_reset(agent,input,4)>=0,"advice");
        mem.fill(0,guard,guard+10);
        let revoked=false;
        i+=8;
        for(let t=0;t<length;t++,i+=75) {
            for(let j=0;j<55;j++){
                const tag=file[i+j];
                if(tag!==0&&tag!==63&&!(j<25&&tag===191))throw Error("invalid observation");
                dv.setFloat32(obs+4*j,tag===0?0:tag===63?1:-1,true);
            }
            const code=api.rb_px_step_v1(agent,model,obs,work,output,armed?guard:0,h,Number(armed===2));
            revoked=revoked||!!mem[output+45];
            const active=mem[output+44];
            if(code!==file[i+55] || mem[output+40]!==file[i+56] || mem[output+43]!==file[i+57] ||
               mem[output+48]!==file[i+58] || mem[output+46]!==file[i+59] || active!==file[i+60] ||
               (active && (mem[output+41]!==file[i+61] || mem[output+42]!==file[i+62])) ||
               +revoked!==file[i+63] || +(dv.getUint32(output+32,true)===33554431)!==file[i+64]){
                throw Error("decision mismatch episode "+ep+" frame "+t+" code "+code+" wanted "+file[i+55]);
            }
            for(let j=0;j<10;j++)if(mem[guard+j]!==file[i+65+j])throw Error("state mismatch");
            ticks++;
        }
    }
    requireMatch(i===file.length&&ticks===total,"denominator");
    console.log(JSON.stringify({arch:process.arch,node:process.version,episodes,ticks}));
}
main().catch(e=>{console.error(e);process.exitCode=1});
