"use strict";
const $=id=>document.getElementById(id);
const clean=()=>({shuffle:0,open:[]});
const names={C0:"Original candidate",C1:"REBOUND v1",C2:"Identical only",CX:"Either pattern",CY:"Cycle only",
    M0:"Original mapper",M1:"Identical only",MX:"Either pattern",MY:"Cycle only"};
const labels={structured:"Structured",transfer:"Transfer",healthy:"Healthy",random:"Random",persistent:"Retained",
    scene:"Wall opening",missing:"Missing data",structured_row:"Structured · rows",structured_column:"Structured · columns",
    transfer_row:"Transfer · rows",transfer_column:"Transfer · columns"};
let engine=null,ready=false,usingLive=false,edit=clean(),c,world,move=1,trigger=0,divergence=0,max=60,timer=0;
const focus=()=>$("base").value+"X";
const left=()=>$("against").value;
const edited=()=>!!edit.shuffle||!!edit.open.length;
const arrow=i=>arrows[i]+" "+compass[i];
const fmt=n=>n.toLocaleString("en-US");
const pp=v=>(v>0?"+":"")+v.toFixed(3)+" pp";
const svg=(type,body,text,open=false)=>'<svg aria-label="'+text+'" role="img" viewBox="0 0 '+type+' '+type+
    '" data-edit="'+open+'" xmlns="http://www.w3.org/2000/svg">'+body+'</svg>';
function diamond(x,y,size,fill){
    return '<path fill="'+fill+'" d="M'+x+' '+(y-size)+'l'+size+' '+size+' -'+size+' '+size+' -'+size+' -'+size+'Z"/>';
}
function sensor(f,small=true){
    let s="";
    for(let i=0;i<25;i++){
        const x=i%5*20+1, y=Math.floor(i/5)*20+1;
        const fill=f.obs[i]===1?"#b8d1de":f.obs[i]===-1?"#985521":"#0b2332";
        s+='<rect x="'+x+'" y="'+y+'" width="18" height="18" rx="3" fill="'+fill+'"/>';
        if(f.obs[25+i])s+=diamond(x+9,y+9,7,"#55ead2");
        if(f.obs[i]===-1)s+='<text x="'+(x+9)+'" y="'+(y+13)+'" font-size="12" text-anchor="middle" fill="white">?</text>';
        if(i===12)s+='<circle cx="'+(x+9)+'" cy="'+(y+9)+'" r="4" fill="#f6a854" stroke="#102f41" stroke-width="1.7"/>';
    }
    return svg(100,s,small?"Observed patch":"Receiver’s five by five sensor");
}
function map(id,index){
    const frames=world.frames[id],f=frames[index];
    if(!$("maps").checked)return sensor(f,false);
    const color=id===focus()?"#00766e":"#c25a1e";
    const strong=document.body.classList.contains("strong");
    const wall=strong?"#102731":"#365364";
    let s='<rect width="312" height="312" rx="8" fill="'+(strong?"#fff":"#eef3f4")+'"/>';
    world.walls.forEach((row,y)=>[...row].forEach((v,x)=>{
        const open=c.door&&index>=c.door[0]&&c.door[1]===y&&c.door[2]===x;
        if(v==="#"&&!open){
            s+='<rect x="'+(x*24+1)+'" y="'+(y*24+1)+'" width="22" height="22" rx="3" fill="'+wall+'"/>';
        }else s+='<circle cx="'+(x*24+12)+'" cy="'+(y*24+12)+'" r="1.2" fill="#b4c7cf"/>';
    }));
    const xy=p=>[p[1]*24+12,p[0]*24+12];
    const [sx,sy]=xy(c.start);
    const line=[c.start,...frames.slice(0,index+1).map(z=>z.end)].map(p=>xy(p).join(",")).join(" ");
    s+='<polyline points="'+line+'" fill="none" stroke="'+color+'" opacity=".62" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>';
    s+='<circle cx="'+sx+'" cy="'+sy+'" r="4" fill="white" stroke="'+color+'" stroke-width="2"/>';
    for(const point of f.items){
        const [x,y]=xy(point);
        s+=diamond(x,y,9,"#1558a2")+diamond(x,y-1,6,"#55b5fa")+diamond(x-1,y-3,2.7,"white");
    }
    const [x,y]=xy(f.end);
    s+='<circle cx="'+x+'" cy="'+y+'" r="10.5" fill="white" stroke="'+color+'" stroke-width="2.5"/>';
    s+='<path transform="translate('+x+' '+y+') rotate('+[0,180,-90,90][f.a]+')" fill="'+color+'" d="M0 -8L7 6 0 3 -7 6Z"/>';
    if(f.hit){
        const d=directions[f.a],cx=x+d[1]*21,cy=y+d[0]*21;
        s+='<path stroke="#ffb08c" stroke-width="3.8" stroke-linecap="round" d="M'+(cx-5)+' '+(cy-5)+'l10 10m0 -10l-10 10"/>';
    }
    return svg(312,s,names[id]+", command "+(index+1)+", "+f.got+" crystals",usingLive);
}
function board(slot,id){
    const frames=world.frames[id],i=Math.min(frames.length,move)-1,f=frames[i];
    const end=i===frames.length-1;
    let info=end?(f.got===5?"Finished in "+(i+1):"Timed out"):f.a!==f.b?"Guard turn":f.probe?"Probe":"Command "+(i+1);
    if($("maps").checked&&f.hit&&!end)info+=" · blocked";
    if(!$("maps").checked&&!end)info="Sensor before move "+(i+1);
    $(slot).innerHTML='<div class="boardhead"><h3><small>'+id+' · '+(id[0]==="M"?"MAPPER":"CANDIDATE")+'</small>'+names[id]+
        '</h3><div class="score"><span class="gem">◆</span>'+f.got+'/5</div></div>'+map(id,i)+
        '<div class="boardfoot"><span class="command">'+arrow(f.a)+'</span><span class="result">'+info+'</span></div>';
}
function showEvidence(){
    const id=focus(),frames=world.frames[id],i=Math.min(move,frames.length)-1;
    const f=frames[i],fired=f.a!==f.b,history=frames.slice(Math.max(i-3,0),i+1);
    const found=f.reason==="cycle",old=f.reason==="repeat",missing=f.reason==="unknown";
    const streak=parseInt(f.state.slice(36,38),16),same=parseInt(f.state.slice(16,18),16);
    $("reason").textContent=found?"A–B–A–B detected":old?"Four matching frames":f.spent?"Recovery spent":
        missing?"Incomplete view":f.obs[54]?"Pickup breaks the cycle":"Watching for a loop";
    const letters=new Map();
    const cards=history.map((z,k)=>{
        const patch=z.obs.slice(0,50).join(",")+":"+z.obs[54];
        if(!letters.has(patch))letters.set(patch,"ABCD"[letters.size]);
        return '<div class="tile '+(z===f?"current":"")+'"><small>'+String(i+2-history.length+k).padStart(2,"0")+
            '</small>'+sensor(z)+'<strong>'+letters.get(patch)+" "+arrows[z.b]+'</strong></div>';
    });
    $("observations").innerHTML='<div class="tile" aria-hidden="true">·</div>'.repeat(4-cards.length)+cards.join("");
    $("decision").innerHTML='<div><small>Proposed</small><strong>'+arrow(f.b)+'</strong></div><b>'+(fired?"→":"=")+
        '</b><div><small>Issued</small><strong class="'+(fired?"cyan":"")+'">'+arrow(f.a)+'</strong></div>';
    $("explanation").textContent=found?"Two different views and proposals repeated without a pickup. The guard spent its only turn on a left exit.":
        old?"The view and proposal matched four times. That uses the same single turn as the cycle rule.":
        f.spent?"The one allowed change has been used. The original controller chooses all remaining commands.":
        missing?"A missing wall reading clears both histories. No change is allowed on this frame.":
        "Letters mark equal sensor views. Arrows are proposals. A repeated view alone cannot prove that the agent is stuck.";
    const advice=id[0]==="M"?"No advice":c.packet==="00000000"?"Absent":f.revoked?"Revoked":f.l!==null?"In use":"Inactive";
    const fields=[["Turn budget",f.spent?"Spent":"1 remaining"],["Alternating frames",streak+" / 4"],
      ["Last command",f.last<0?"None":arrow(f.last)],["Pickup observed",f.obs[54]?"Yes":"No"],
      ["Packet · "+advice,id[0]==="M"?"00000000":c.packet],["Identical frames",same+" in a row"]];
    $("readout").innerHTML=fields.map(([k,v],j)=>'<div><dt>'+k+'</dt><dd class="'+(j===4?"mono":"")+'">'+v+'</dd></div>').join("");
}
function showOptions(){
    const options=c.options[focus()];
    $("fork").hidden=!options||edited()||!$("maps").checked;
    if($("fork").hidden)return;
    const frame=world.frames[focus()][trigger-1];
    $("forktitle").textContent="Other exits on move "+trigger;
    const row=c.turns?.[focus()];
    const observation=!row?"Same history, then one ordinary command.":row.physical?
        "The original route shuttled between two cells.":"These views repeated on different cells as the original route advanced.";
    $("forknote").textContent=observation+" Only the evaluator knows how each exit ends.";
    $("alternatives").innerHTML=[..."NSWE"].map((d,i)=>{
        const o=options[d],status=i===frame.a?"Guard turn":i===frame.b?"Proposal":"Alternative";
        return '<div class="option '+(o.win?"won":"")+'"><small>'+status+'</small><b>'+arrow(i)+
            '</b><span>'+o.got+'/5 · '+o.path.length+' moves</span></div>';
    }).join("");
}
function draw(){
    move=Math.max(1,Math.min(max,move));
    $("counter").textContent="Move "+String(move).padStart(2,"0");
    $("time").value=move;
    board("before",left());
    board("after",focus());
    showEvidence();
    showOptions();
    $("split").disabled=!divergence;
    $("split").textContent=divergence?"First split · "+divergence:"Same path";
    const own=focus()[0]+"0",original=world.frames[own],tested=world.frames[focus()];
    const current=Math.min(move,tested.length);
    const remaining=60-current;
    $("step").textContent=focus()+" / "+String(current).padStart(2,"0")+" · "+
        (tested.length===current?"end":remaining+" left");
    $("impact").hidden=move!==max||!$("maps").checked;
    if(!$("impact").hidden){
        const baseline=original.at(-1).got===5,win=tested.at(-1).got===5;
        const difference=tested.length-original.length;
        const note=!trigger?"No substitution.":baseline?
            (win?"The original also finished.":"A win was lost."):(win?"The turn rescued this route.":"Both timed out.");
        $("impact").textContent="Evaluator · "+focus()+" versus its own unguarded "+own+". "+
            note+" "+original.length+" → "+tested.length+" moves ("+(difference>0?"+":"")+difference+"). "+
            (trigger?"One recovery used.":"Recovery unused.");
    }
    $("prev").disabled=move<=1;
    $("next").disabled=move>=max;
    $("pin").hidden=!trigger;
    if(trigger)$("pin").style.left=(100*(trigger-1)/(max-1))+"%";
    $("turn").disabled=!trigger;
    $("turn").title=trigger?"Jump to move "+trigger:"No turn occurred";
    $("identity").textContent="Case "+c.group+" · "+c.terrain.replaceAll("_"," ")+" · seed "+c.seed;
}
function stop(){clearInterval(timer);timer=0;$("play").textContent="▶ Play";}
function play(){
    if(timer){stop();return;}
    if(move===max)move=1;
    draw();
    $("play").textContent="Ⅱ Pause";
    timer=setInterval(()=>{move++;draw();if(move===max)stop();},700/Number($("speed").value));
}
function jumpTo(n){stop();move=n;draw();}
function setBase(b,comparison=null){
    $("base").value=b;
    const values=b==="C"?["C2","C0","C1","CY","M0"]:["M1","M0","MY","C0"];
    $("against").replaceChildren(...values.map(k=>new Option(names[k]+" · "+k,k)));
    if(comparison&&values.includes(comparison))$("against").value=comparison;
}
function update(jump=true){
    stop();
    world=simulate(c,usingLive?engine:null,edit,new Set([left(),focus(),focus()[0]+"0"]));
    max=Math.max(world.frames[left()].length,world.frames[focus()].length);
    trigger=world.frames[focus()].findIndex(f=>f.a!==f.b)+1;
    divergence=world.frames[focus()].findIndex((f,i)=>f.a!==world.frames[left()][i]?.a)+1;
    if(jump)move=trigger||1;
    $("time").max=max;
    $("max").textContent=max;
    $("case").value=c.id;
    $("origin").textContent=(DATA.results.some(r=>r.name===c.panel)?c.panel:"Historical · "+c.panel)+
        "   /   "+labels[c.regime]+"   /   #"+c.group;
    const event=c.turns?.[focus()];
    const old=focus()==="CX"?"C2":"M1";
    $("title").textContent=edited()?"Edited map":
        c.turns?(event&&left()===old?event.label:"Route comparison"):c.title;
    $("edit").hidden=!usingLive;
    $("record").setAttribute("aria-pressed",!usingLive);
    $("live").setAttribute("aria-pressed",usingLive);
    $("undo").disabled=!edited();
    $("shuffle").disabled=edit.shuffle>=100;
    $("notice").textContent=edited()?"Edited demonstration. Both agents started again with the same map and advice.":
        (usingLive?"Live WebAssembly receiver. The sender packet is recorded.":"Recorded replay. Map transitions are reconstructed locally.")+
        (trigger?" The triangle marks the paid turn.":" No guard turn on this route.");
    draw();
}
