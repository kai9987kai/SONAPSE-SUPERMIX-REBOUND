"use strict";
const moves = [[-1,0],[1,0],[0,-1],[0,1]];
const arms = ['C0','M0','C1'];
const equal = (a,b) => a[0]===b[0] && a[1]===b[1];
const hex = arr => Array.from(arr,n=>n.toString(16).padStart(2,"0")).join("");
const unhex = s => Uint8Array.from(s.match(/../g), a=>parseInt(a,16));
const decode = s => Uint8Array.from(atob(s),x=>x.charCodeAt(0));
const checksum = async data=>hex(new Uint8Array(await crypto.subtle.digest("SHA-256",
    typeof data==="string"?new TextEncoder().encode(data):data)));
let engine;
async function startEngine(runtime){
    const code=decode(runtime.binary),pico=decode(runtime.pico);
    if (await checksum(code)!==runtime.wasm || await checksum(pico)!==runtime.weights)
        throw Error("Local engine checksum failed");
    let mem;
    const {instance}=await WebAssembly.instantiate(code,{env:{
        expf:Math.exp,tanhf:Math.tanh,
        memset:(a,c,n)=>{mem.fill(c,a,a+n); return a},
        memcpy:(a,b,n)=>{mem.copyWithin(a,b,b+n);return a}
    }});
    const api=instance.exports;
    api.memory.grow(1);
    mem=new Uint8Array(api.memory.buffer);
    let ptr=Number(api.__heap_base.value);
    const alloc=n=>{let p=ptr; ptr+=(n+15)&~15;return p};
    const buffer=alloc(pico.length),model=alloc(api.px_size(3)),x=alloc(220),work=alloc(api.px_size(1));
    const output=alloc(api.px_size(2)),agent=alloc(api.px_size(0)),guard=alloc(10);
    mem.set(pico,buffer);
    if (api.px_unpack(model,buffer,pico.length)) throw Error("Model load failed");
    const dv=new DataView(mem.buffer);
    return {
        reset(arm,packet){
            api.px_init(agent,arm==="M0"?1:2);
            mem.set(arm==="M0"?new Uint8Array(4):unhex(packet),buffer);
            if(api.px_reset(agent,buffer,4)<0)throw Error("Invalid advice");
            mem.fill(0,guard,guard+10);
        },
        // This call has no map, future path, position, fault label or execution flag.
        step(obs,armed,h){
            for(let i=0;i<55;i++)dv.setFloat32(x+4*i,obs[i],true);
            const code=api.rb_px_step_v1(agent,model,x,work,output,armed?guard:0,h,0);
            if(code<0)throw Error("Invalid observation or history");
            const active=!!mem[output+44];
            return {a:code&3,b:mem[output+40],s:mem[output+43],
                l:active?mem[output+41]:null,d:active?mem[output+42]:null,
                active,reject:!!mem[output+45],known:dv.getUint32(output+32,true)===33554431,
                probe:!!mem[output+46],calls:mem[output+48],guard:hex(mem.slice(guard,guard+10)),
                reason:armed?["wait","unknown","spent","left","mapper"][code>>2]:"off",
                snapshot:hex(mem.slice(agent,agent+api.px_size(0)))};
        }
    };
}
function setupBoard(c,edits){
    const walls=c.walls.map(s=>[...s]);
    for(const [y,x] of edits.open)walls[y][x]='.';
    let items=c.items.map(p=>[...p]);
    let rng=c.seed>>>0 || 1;
    function next(n){
        rng^=rng<<13;rng^=rng>>>17;rng^=rng<<5;
        return (rng>>>0)%n;
    }
    if(edits.shuffle){
        const cells=[c.start],seen=new Set([c.start.join()]);
        for(const [y,x] of cells)for(const [a,b] of moves){
            const p=[y+a,x+b];
            if(walls[p[0]][p[1]]==="."&&!seen.has(p.join())){cells.push(p);seen.add(p.join())}
        }
        for(let i=0;i<edits.shuffle;i++){
            const bag=cells.slice(1);
            items=Array.from({length:5},()=>bag.splice(next(bag.length),1)[0]);
        }
    }
    return {walls:walls.map(a=>a.join("")),items,stream:rng>>>0};
}
function simulate(c,edits){
    // Rebuild from starting conditions only. Imported traces never enter this function.
    const board=setupBoard(c,edits),agents={};
    for(const arm of arms){
        engine.reset(arm,c.packet);
        const frames=[],walls=board.walls.map(s=>[...s]);
        let pos=c.start.slice(),items=board.items.slice(),picked=0,last=-1,revoked=false;
        for(let t=0;t<60&&items.length;t++){
            if(c.door&&t===c.door[0])walls[c.door[1]][c.door[2]]='.';
            const obs=new Array(55).fill(0);
            for(let i=0;i<25;i++){
                const y=pos[0]+Math.floor(i/5)-2,x=pos[1]+i%5-2;
                obs[i]=Number(walls[y]?.[x]!==".")^((c.mask>>i)&1);
                obs[25+i]=Number(items.some(p=>equal(p,[y,x])));
            }
            if(last>=0)obs[50+last]=1;
            obs[54]=picked;
            const f=engine.step(obs,arm==="C1",edits.h);
            revoked=revoked||f.reject;
            last=f.a;
            const end=[pos[0]+moves[last][0],pos[1]+moves[last][1]];
            const hit=walls[end[0]][end[1]]!=="." ;
            const next=hit?pos:end;
            picked=Number(items.some(p=>equal(p,next)));
            items=items.filter(p=>!equal(p,next));
            frames.push({...f,obs:obs.join(""),revoked,pos,end:next,hit,got:5-items.length});
            pos=next;
        }
        agents[arm]=frames;
    }
    return {...board,agents};
}
function parity(c){
    const live=simulate(c,{open:[],shuffle:0,h:DATA.threshold});
    let count=0;
    for(const id of arms){
        const a=live.agents[id],b=c.agents[id];
        if(a.length!==b.length)throw Error(c.id+" "+id+" duration");
        a.forEach((f,i)=>{
            for(const key of Object.keys(b[i]))if(JSON.stringify(f[key])!==JSON.stringify(b[i][key]))
                throw Error(c.id+" "+id+" "+i+" "+key+" "+f[key]+" vs "+b[i][key]);
            count++;
        });
    }
    return count;
}
