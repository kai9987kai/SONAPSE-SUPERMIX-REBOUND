// Node checks the actual integrated Wasm lab build against the same input stream.
"use strict";
const fs=require("node:fs");
function check(value,why) {
    if(!value) throw Error(why);
}
async function run(){
    const blob=fs.readFileSync(process.argv[2]), file=fs.readFileSync(process.argv[3]);
    let bytes;
    const {instance}=await WebAssembly.instantiate(blob,{env:{
        expf:Math.exp,tanhf:Math.tanh,
        memmove:(d,s,n)=>{bytes.copyWithin(d,s,s+n);return d;},
        memcpy:(d,s,n)=>{bytes.copyWithin(d,s,s+n);return d;},
        memset:(a,c,n)=>{bytes.fill(c,a,a+n);return a;}
    }});
    const api=instance.exports;
    api.memory.grow(1);
    bytes=new Uint8Array(api.memory.buffer);
    let cursor=Number(api.__heap_base.value);
    const alloc=n=>{const addr=cursor;cursor+=(n+15)&~15;return addr;};
    const obs=alloc(220),state=alloc(32),count=file.readUInt32LE(4);
    const tag=file.toString("ascii",0,4);
    if(tag==="AG32"){
        check(file.length===12+287*count,"vector length");
        for(let i=12;i<file.length;i+=287){
            bytes.set(file.subarray(i,i+32),state);
            bytes.set(file.subarray(i+32,i+252),obs);
            const code=api.rb_late_step(state,obs,file[i+252],file[i+253]);
            check((code<0?255:code)===file[i+254],"guard decision "+i);
            for(let j=0;j<32;j++)check(bytes[state+j]===file[i+255+j],"guard state");
        }
        console.log(JSON.stringify({vectors:count}));
        return;
    }
    check(tag==="RBL1","header");
    const packed=alloc(4888),model=alloc(api.px_size(3)),work=alloc(api.px_size(1));
    const out=alloc(api.px_size(2)),agent=alloc(api.px_size(0)),dv=new DataView(bytes.buffer);
    bytes.set(file.subarray(12,4900),packed);
    check(!api.px_unpack(model,packed,4888),"unpack");
    let i=4900,ticks=0;
    for(let k=0;k<count;k++){
        const base=file[i+4],mode=file[i+6]+4*(file[i+5]-1),steps=file[i+7];
        check(steps>=1&&steps<=60&&file[i+6]>=1&&file[i+6]<=4&&[1,2].includes(file[i+5]),"episode");
        bytes.set(file.subarray(i,i+4),packed);
        api.px_init(agent,base);
        check(api.px_reset(agent,packed,4)>=0,"packet");
        api.rb_late_reset(state);
        let revoked=false;
        i+=8;
        for(let t=0;t<steps;t++,ticks++,i+=97){
            for(let j=0;j<55;j++){
                const b=file[i+j];
                if(b!==0&&b!==63&&!(j<25&&b===191))throw Error("unknown tag");
                dv.setFloat32(obs+4*j,b===0?0:b===63?1:-1,true);
            }
            const code=api.rb_px_late(agent,model,obs,work,out,state,mode);
            revoked=revoked||!!bytes[out+45];
            const active=bytes[out+44];
            if(code!==file[i+55]||bytes[out+40]!==file[i+56]||bytes[out+43]!==file[i+57]||
                bytes[out+48]!==file[i+58]||bytes[out+46]!==file[i+59]||active!==file[i+60]||
                (active&&(bytes[out+41]!==file[i+61]||bytes[out+42]!==file[i+62]))||
                +revoked!==file[i+63]||+(dv.getUint32(out+32,true)===33554431)!==file[i+64]){
                throw Error("decision mismatch episode "+k+" step "+t+" code "+code+" expected "+file[i+55]);
            }
            for(let j=0;j<32;j++)if(bytes[state+j]!==file[i+65+j])throw Error("state mismatch "+k+" / "+t);
        }
    }
    check(i===file.length&&ticks===file.readUInt32LE(8),"coverage");
    console.log(JSON.stringify({episodes:count,ticks}));
}
run().catch(err=>{console.error(err);process.exitCode=1;});
