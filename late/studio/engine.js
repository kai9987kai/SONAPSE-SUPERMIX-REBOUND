"use strict";
const directions = [[-1,0],[1,0],[0,-1],[0,1]];
const compass = ["North","South","West","East"];
const arrows = ["↑","↓","←","→"];
const ab = ["wait","unknown","spent","repeat","cycle","late"];
const flat = ["wait","unknown","spent","left","mapper"];
const hex = a => Array.from(a,b=>b.toString(16).padStart(2,"0")).join("");
const unhex = s => Uint8Array.from(s.match(/../g),x=>parseInt(x,16));
const decode = s => Uint8Array.from(atob(s),v=>v.charCodeAt(0));
const sha = async b => hex(new Uint8Array(await crypto.subtle.digest("SHA-256",
    typeof b==="string"?new TextEncoder().encode(b):b)));
function demand(ok,reason) { if(!ok) throw Error(reason); }
const equal = (a,b)=>a[0]===b[0]&&a[1]===b[1];

async function receiver(runtime) {
    const code=decode(runtime.binary), packed=decode(runtime.pico);
    demand((await sha(code))===runtime.wasm && (await sha(packed))===runtime.weights,"Live file hash mismatch");
    let mem;
    const {instance}=await WebAssembly.instantiate(code,{env:{
        expf:Math.exp, tanhf:Math.tanh,
        memmove:(d,s,n)=>{mem.copyWithin(d,s,s+n);return d;},
        memcpy:(d,s,n)=>{mem.copyWithin(d,s,s+n);return d;},
        memset:(a,b,n)=>{mem.fill(b,a,a+n);return a;}
    }});
    const api=instance.exports;
    api.memory.grow(1);
    mem=new Uint8Array(api.memory.buffer);
    const dv=new DataView(mem.buffer);
    let cursor=Number(api.__heap_base.value);
    const allocate=n=>{const start=cursor;cursor+=(n+15)&~15;return start;};
    const io=allocate(packed.length),model=allocate(api.px_size(3)),input=allocate(220);
    const work=allocate(api.px_size(1)),result=allocate(api.px_size(2)),p=allocate(api.px_size(0));
    const guard=allocate(32);
    mem.set(packed,io);
    demand(api.px_unpack(model,io,packed.length)===0,"Model load failed");
    const rule=1+["full-return","core-return","full-any","core-any"].indexOf(DATA.rule);
    demand(rule>0,"Unknown frozen rule");
    let id,alt,late,revoked=false;
    return {
        reset(arm,advice) {
            id=arm;
            alt=arm[1]==="X";
            late=arm[1]==="L"||arm[1]==="F";
            revoked=false;
            api.px_init(p,arm[0]==="M"?1:2);
            mem.set(arm[0]==="C"?unhex(advice):new Uint8Array(4),io);
            demand(api.px_reset(p,io,4)>=0,"Invalid packet");
            mem.fill(0,guard,guard+32);
        },
        step(obs) {
            for(let i=0;i<55;i++)dv.setFloat32(input+4*i,obs[i],true);
            const code=late?api.rb_px_late(p,model,input,work,result,guard,rule+(id[1]==="F"?4:0)):
                alt?api.rb_px_cycle(p,model,input,work,result,guard,1):
                api.rb_px_step_v1(p,model,input,work,result,id[1]==="0"?0:guard,4,Number(id!=="C1"));
            demand(code>=0,"Unexpected observation or command prefix");
            const active=mem[result+44];
            revoked=revoked||!!mem[result+45];
            return [code&3,mem[result+40],mem[result+43],active?mem[result+41]:null,active?mem[result+42]:null,
                mem[result+48],mem[result+46],Number(dv.getUint32(result+32,true)===33554431),Number(revoked),
                hex(mem.slice(guard,guard+(late?32:alt?19:10))),id[1]==="0"?"off":((alt||late)?ab:flat)[code>>2]];
        }
    };
}

function createBoard(c,edits) {
    const rows=c.walls.map(row=>[...row]);
    for(const [y,x] of edits.open) rows[y][x]=".";
    let items=c.items.map(v=>v.slice()),s=(c.seed>>>0)||1;
    const random=n=>{s^=s<<13;s^=s>>>17;s^=s<<5;return (s>>>0)%n;};
    if(edits.shuffle) {
        const cells=[c.start],seen=new Set([c.start.join()]);
        for(const [y,x] of cells)for(const [dy,dx] of directions) {
            const q=[y+dy,x+dx],key=q.join();
            if(!seen.has(key)&&rows[q[0]][q[1]]==="."){seen.add(key);cells.push(q);}
        }
        for(let i=0;i<edits.shuffle;i++){
            const available=cells.slice(1);
            items=Array.from({length:5},()=>available.splice(random(available.length),1)[0]);
        }
    }
    return {walls:rows.map(v=>v.join("")),items,stream:s>>>0};
}

function simulate(c,live,edits,subset=Object.keys(c.arms)) {
    const board=createBoard(c,edits),frames={};
    demand(live||(!edits.open.length&&!edits.shuffle),"Edits require the live receiver");
    for(const arm of subset) {
        if(live) live.reset(arm,c.packet);
        let items=board.items.slice(),pos=c.start,last=-1,got=0;
        const walls=board.walls.map(r=>[...r]);
        const run=[];
        for(let t=0;t<60&&items.length;t++) {
            if(c.door&&t===c.door[0])walls[c.door[1]][c.door[2]]=".";
            const obs=Array(55).fill(0);
            for(let i=0;i<25;i++) {
                const y=pos[0]+Math.floor(i/5)-2, x=pos[1]+i%5-2;
                obs[i]=((c.erased[t]||0)>>i)&1?-1:(Number(walls[y]?.[x]!==".")^((c.mask>>i)&1));
                obs[25+i]=Number(items.some(p=>equal(p,[y,x])));
            }
            if(last>=0)obs[50+last]=1;
            obs[54]=got;
            // The live controller gets just the current observation. Replay reads the recorded tape.
            const tape=live?live.step(obs):c.arms[arm].tape[t];
            const [a,b,shadow,l,d,calls,probe,known,revoked,state,reason]=tape;
            const destination=[pos[0]+directions[a][0],pos[1]+directions[a][1]];
            const hit=walls[destination[0]][destination[1]]!=="." ;
            const end=hit?pos:destination;
            got=Number(items.some(p=>equal(p,end)));
            items=items.filter(p=>!equal(p,end));
            run.push({tape,obs,a,b,shadow,l,d,calls,probe,known,revoked,state,reason,pos,end,
                      hit,got:5-items.length,items,spent:parseInt(state.slice(18,20),16),last});
            pos=end;
            last=a;
        }
        frames[arm]=run;
    }
    return {...board,frames};
}

async function verifyCases(live){
    let count=0;
    let verified=0;
    for(const c of DATA.cases){
        if(++verified%12===0 && typeof document!=="undefined"){
            $("check").textContent=(live?"Checking live":"Checking recordings")+" · "+verified+" / "+DATA.cases.length;
            await new Promise(resolve=>setTimeout(resolve,0));
        }
        const {frames}=simulate(c,live,{shuffle:0,open:[]});
        for(const [id,run] of Object.entries(frames)){
            const target=c.arms[id];
            demand(target.tape.length===run.length&&target.got===run.at(-1).got&&
                   target.hits===run.filter(x=>x.hit).length,"Outcome mismatch "+c.id+" / "+id);
            const bytes=new Uint8Array(221*run.length),dv=new DataView(bytes.buffer);
            for(let i=0;i<run.length;i++){
                const f=run[i];
                demand(JSON.stringify(f.tape)===JSON.stringify(target.tape[i]),"Tape mismatch "+c.id+" / "+id+" / "+i);
                f.obs.forEach((v,j)=>dv.setFloat32(221*i+4*j,v,true));
                bytes[221*i+220]=f.a;
            }
            demand(await sha(bytes)===target.trace,"Sensor trace mismatch "+c.id+" / "+id);
            count+=run.length;
        }
    }
    return count;
}
