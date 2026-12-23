"use strict";
const $=id=>document.getElementById(id);
const clean=()=>({shuffle:0,open:[]});
const names={C0:"Original candidate",C1:"Mapper fallback",C2:"Identical only",CX:"Earlier rules",CF:"Fixed left",CL:"Late search",
    M0:"Original mapper",M1:"Identical only",MX:"Earlier rules",MF:"Fixed left",ML:"Late search"};
const comparisons=b=>b==="C"?["CX","CF","C0","C1","C2","M0","ML","MX","MF","M1"]:["MX","MF","M0","M1","C0","CL","CX","CF","C1","C2"];
const labels={structured:"Structured",transfer:"Transfer",healthy:"Healthy",random:"Random",persistent:"Retained",
    scene:"Wall opening",missing:"Missing data",structured_row:"Structured · rows",structured_column:"Structured · columns",
    transfer_row:"Transfer · rows",transfer_column:"Transfer · columns"};
let engine=null,ready=false,usingLive=false,edit=clean(),c,world,move=1,trigger=0,divergence=0,max=60,timer=0;
const focus=()=>$("base").value+"L";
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
// Inspect the bank as it was before the current command. A visit number is
// recovered from the displayed prefix for navigation, never fed to the guard.
const wallKey=obs=>obs.slice(0,25).reduce((n,v,j)=>n+(v===1?2**j:0),0);
const permutations=[0,0,1,2,3,4,8,12,1,9,13,2,6,14,3,7,11,36,52,24,56,28,44,33,49,9,57,13,45,18,50,6,54,14,30,19,35,7,39,11,27,228,180,216,120,156,108,225,177,201,57,141,45,210,114,198,54,78,30,147,99,135,39,75,27];
function memory(frames,i){
    demand(DATA.rule==="full-return","This viewer requires the frozen full-return settings");
    const before=i?unhex(frames[i-1].state):new Uint8Array(32);
    const view=new DataView(before.buffer,before.byteOffset,32);
    const records=[];
    for(let j=0;j<3;j++){
        const word=view.getUint32(20+j*4,true);
        if(!word)break;
        const key=word&33554431,rank=word>>>25;
        const length=rank<=4?1:rank<=16?2:rank<=40?3:4;
        const attempts=Array.from({length},(_,h)=>(permutations[rank]>>2*h)&3);
        const at=frames.slice(0,i).findLastIndex(f=>!f.obs.includes(-1)&&wallKey(f.obs)===key);
        demand(at>=0&&frames[at].a===attempts.at(-1),"Exit order disagrees with recorded commands");
        const obs=Array.from({length:55},(_,k)=>k<25?(key>>>k)&1:0);
        records.push({key,attempts,at,obs});
    }
    return records;
}
function showEvidence(){
    const id=focus(),frames=world.frames[id],i=Math.min(move,frames.length)-1;
    const f=frames[i],fired=f.a!==f.b,early=f.reason==="cycle",old=f.reason==="repeat",late=f.reason==="late";
    const missing=f.obs.includes(-1),count=parseInt(f.state.slice(38,40),16)&7;
    const seen=f.obs.slice(25,50).some(v=>v===1),bank=memory(frames,i);
    const match=missing?null:bank.find(b=>b.key===wallKey(f.obs));
    const prior=match&&i&&wallKey(frames[i-1].obs)!==match.key;
    const attempts=match?.attempts.map(x=>arrows[x]).join(" ");
    $("reason").textContent=late?"A different exit":early?"Two-step loop":old?"Four identical views":
        f.spent?"Recovery spent":missing?"Incomplete view":count<4?"Collecting crystals":
        seen?"Final crystal in view":prior?"Junction recognised":"Searching for the fifth";
    $("items").innerHTML=Array.from({length:5},(_,n)=>'<i class="'+(n<count?"collected":"")+'"></i>').join("");
    $("phase").textContent=count+" / 5 pickups observed";
    const cards=bank.map(z=>'<button class="tile '+(z===match?"match":"")+'" data-at="'+(z.at+1)+
        '" title="Revisit move '+(z.at+1)+' · exit attempts, oldest first" aria-label="Jump to move '+(z.at+1)+
        ', tried '+z.attempts.map(a=>compass[a]).join(", ")+'"><small>'+String(z.at+1).padStart(2,"0")+
        '</small>'+sensor(z)+'<strong>'+z.attempts.map(a=>arrows[a]).join("")+'</strong></button>');
    const now='<div class="tile current"><small>'+String(i+1).padStart(2,"0")+'</small>'+sensor(f)+
        '<strong>'+arrows[f.b]+'</strong></div>';
    $("observations").innerHTML=cards.join("")+'<div class="tile empty" aria-hidden="true">·</div>'.repeat(3-cards.length)+now;
    $("decision").innerHTML='<div><small>Proposed</small><strong>'+arrow(f.b)+'</strong></div><b>'+(fired?"→":"=")+
        '</b><div><small>Issued</small><strong class="'+(fired?"cyan":"")+'">'+arrow(f.a)+'</strong></div>';
    const tried=match?.attempts.includes(f.b);
    $("explanation").textContent=late?"The walls match move "+(match.at+1)+". The proposed exit was tried before. With no crystal visible, the guard spends its one turn on "+compass[f.a].toLowerCase()+".":
        old?"The same view and proposal repeated four times. The guard spends its shared move on a left turn.":
        early?"Two views and two proposals alternated twice without a pickup. The early rule takes priority.":
        missing?"An unknown wall clears the junction history. The pickup count and any spent turn are retained.":
        f.spent?"The original controller chooses the remaining commands. Even a blocked attempt spends the recovery.":
        count<4?"The guard remembers up to three junctions. Select a tile to revisit the last attempt. Arrows show tried exits, oldest first.":
        seen?"A crystal is visible, so the search rule waits. The previous command alone cannot tell the guard whether it moved.":
        !match?"The current walls must match a remembered junction with at least three apparent exits.":
        !prior?"The same wall pattern appeared one move ago. The search rule waits for a return from a different view.":
        !tried?"The proposal is new here. A late turn requires an exit already attempted at this wall pattern.":
        "The guard uses only wall patterns, resources, the previous command and pickup signals.";
    const advice=id[0]==="M"?"No advice":c.packet==="00000000"?"Absent":f.revoked?"Revoked":f.l!==null?"In use":"Inactive";
    const fields=[["Turn budget",f.spent?"Spent":"1 remaining"],["Previous attempts",attempts||"None here"],
        ["Last command",f.last<0?"None":arrow(f.last)],["Pickup bit",f.obs[54]?"Yes":"No"],
        ["Packet · "+advice,id[0]==="M"?"00000000":c.packet],["Identical / alternating",
            parseInt(f.state.slice(16,18),16)+" / "+parseInt(f.state.slice(36,38),16)]];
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
        "The matching patch came from the same cell.":"The matching patch came from a different cell.";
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
    const own=left(),original=world.frames[own],tested=world.frames[focus()];
    const current=Math.min(move,tested.length);
    const remaining=60-current;
    $("step").textContent=focus()+" / "+String(current).padStart(2,"0")+" · "+
        (tested.length===current?"end":remaining+" left");
    $("impact").hidden=move!==max||!$("maps").checked;
    if(!$("impact").hidden){
        const baseline=original.at(-1).got===5,win=tested.at(-1).got===5;
        const difference=tested.length-original.length;
        const note=baseline?(win?"Both finished.":"The comparison finished, late search timed out."):(win?"Only late search finished.":"Both timed out.");
        $("impact").textContent="Evaluator · "+focus()+" versus "+own+". "+
            note+" "+original.length+" → "+tested.length+" moves ("+(difference>0?"+":"")+difference+"). "+
            (trigger?"One recovery used.":"Recovery unused.");
    }
    $("prev").disabled=move<=1;
    $("next").disabled=move>=max;
    $("pin").hidden=!trigger;
    if(trigger)$("pin").style.left=(100*(trigger-1)/(max-1))+"%";
    const fourth=tested.findIndex(z=>(parseInt(z.state.slice(38,40),16)&7)===4)+1;
    $("fourth").disabled=!fourth;
    $("fourth").title=fourth?"First decision after crystal four, move "+fourth:"No fourth pickup signal";
    $("fourth").onclick=()=>jumpTo(fourth);
    $("pickupPins").innerHTML=tested.filter(z=>z.obs[54]).map(z=>{
        const j=tested.indexOf(z);
        return '<i class="'+(j+1===fourth?"fourth":"")+'" style="left:'+100*j/(max-1)+'%"></i>';
    }).join("");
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
    const values=comparisons(b);
    $("against").replaceChildren(...values.map(k=>new Option(names[k]+" · "+k,k)));
    if(comparison&&values.includes(comparison))$("against").value=comparison;
}
function update(jump=true){
    stop();
    world=simulate(c,usingLive?engine:null,edit,new Set([left(),focus()]));
    max=Math.max(world.frames[left()].length,world.frames[focus()].length);
    trigger=world.frames[focus()].findIndex(f=>f.a!==f.b)+1;
    divergence=world.frames[focus()].findIndex((f,i)=>f.a!==world.frames[left()][i]?.a)+1;
    if(jump)move=trigger||1;
    $("time").max=max;
    $("max").textContent=max;
    $("case").value=c.id;
    $("origin").textContent=(DATA.results.some(r=>r.name===c.panel)||c.panel==="Development"?c.panel:"Historical · "+c.panel)+
        "   /   "+labels[c.regime]+"   /   #"+c.group;
    const event=c.turns?.[focus()];
    const old=focus()[0]+"X";
    $("title").textContent=edited()?"Edited map":
        c.turns?(event&&left()===old?event.label:"Route comparison"):c.title;
    $("edit").hidden=!usingLive;
    $("record").setAttribute("aria-pressed",!usingLive);
    $("live").setAttribute("aria-pressed",usingLive);
    $("undo").disabled=!edited();
    $("shuffle").disabled=edit.shuffle>=100;
    $("notice").textContent=edited()?"Edited demonstration. Both agents started again with the same map and advice.":
        (usingLive?"Live WebAssembly receiver. The sender packet is recorded.":"Recorded replay. Map transitions are reconstructed locally.")+
        (trigger?" Dots mark pickup signals. The triangle marks the paid turn.":" Dots mark pickup signals. No guard turn on this route.");
    draw();
}
