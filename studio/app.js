
const $=id=>document.getElementById(id);
const DATA=JSON.parse($("data").textContent);
const names={C0:"Candidate",M0:"Mapper",C1:"REBOUND"};
const hints={C0:"Two neural memories",M0:"Local map only",C1:"Candidate + guard"};
const colors={C0:"var(--amber)",M0:"var(--blue)",C1:"var(--mint)"};
const dir=["North","South","West","East"],arrows=["↑","↓","←","→"];
const initial=()=>({h:DATA.threshold,open:[],shuffle:0});
let mode="recorded",c=DATA.cases[0],run,edits=initial(),move=1,timer=null;
let focus="C1",review=true,split=0,trigger=0;
const last=xs=>xs[xs.length-1];
const fAt=xs=>xs[Math.min(xs.length,move)-1];
const win=xs=>last(xs).got===5;
const pad=x=>String(x).padStart(2,"0");
const say=text=>{$("status").textContent=text};
function sprite(y,x,angle,ink,size=1){
    return `<g transform="translate(${20*x+10} ${20*y+10}) rotate(${angle}) scale(${size})">
    <circle r="9" fill="var(--bg)" stroke="${ink}" stroke-width="1.5"/>
    <path d="M0 -6 L5.6 5 L0 2.5 L-5.6 5 Z" fill="${ink}"/></g>`;
}
function crystal(y,x){
    return `<g transform="translate(${20*x+10} ${20*y+10})">
    <path d="M0 -7 L6 0 L0 7 L-6 0Z" fill="#ffd166" stroke="#271e13" stroke-width="1"/>
    <path d="M0 -6 L-4 0 L0 1Z" fill="#fff5ce"/></g>`;
}
function tiles(walls,n,layer,label){
    let parts=`<svg role="img" viewBox="0 0 ${n*20} ${n*20}" aria-label="${label}"><rect width="100%" height="100%" fill="var(--bg)"/>`;
    for(let y=0;y<n;y++) for(let x=0;x<n;x++){
        const v=walls[y][x],wall=v==="#",a=x*20+.65,b=y*20+.65;
        parts+=`<rect x="${a}" y="${b}" width="18.7" height="18.7" rx="2" fill="var(--${wall?'stone':'tile'})"/>`;
        if(wall) parts+=`<path d="M${a+2} ${b+1.3}h14.7" stroke="var(--lip)" stroke-width="1.4"/>`;
        if(v==="?")parts+=`<text x="${a+5}" y="${b+14}" fill="var(--amber)">?</text>`;
    }
    return parts+layer+"</svg>";
}
function patch(f,id){
    const wall=Array.from({length:5},(_,i)=>f.obs.slice(i*5,i*5+5).replaceAll("1","#"));
    let layer="";
    for(let i=0;i<25;i++)if(f.obs[25+i]==="1")layer+=crystal(Math.floor(i/5),i%5);
    layer+=sprite(2,2,[0,180,-90,90][f.a],colors[id],.92);
    return tiles(wall,5,layer,`${names[id]} raw sensor and issued command ${dir[f.a]}`);
}
function map(id,frames,f){
    if(!review)return patch(f,id);
    const walls=run.walls.map(s=>[...s]),t=Math.min(move,frames.length);
    if(c.door&&t>c.door[0])walls[c.door[1]][c.door[2]]=".";
    const path=[c.start,...frames.slice(0,t).map(x=>x.end)];
    const pts=path.map(([y,x])=>`${20*x+10},${20*y+10}`).join(" ");
    const ink=colors[id];
    let svg=`<polyline points="${pts}" stroke="${ink}" stroke-width="2.8" fill="none" opacity=".78" stroke-linejoin="round" stroke-linecap="round"/>`;
    svg+=`<circle cx="${20*c.start[1]+10}" cy="${20*c.start[0]+10}" r="3.2" stroke="${ink}" stroke-width="1.5" fill="var(--bg)"/>`;
    for(const p of run.items)if(!path.some(q=>equal(p,q)))svg+=crystal(...p);
    if(f.hit){
        const [y,x]=f.pos, [dy,dx]=moves[f.a];
        svg+=`<g transform="translate(${20*(x+dx)+10} ${20*(y+dy)+10})"><path d="M-4 -4L4 4M4 -4L-4 4" stroke="var(--pink)" stroke-width="3" stroke-linecap="round"/></g>`;
    }
    svg+=sprite(...f.end,[0,180,-90,90][f.a],ink);
    return tiles(walls,13,svg,`${names[id]} after move ${t}, row ${f.end[0]+1}, column ${f.end[1]+1}, ${f.got} crystals`);
}
function reset(){
    pause();
    run=mode==="recorded"?{walls:c.walls,items:c.items,agents:c.agents,stream:c.seed}:simulate(c,edits);
    const a=run.agents;
    split=a.C0.findIndex((f,t)=>arms.some(k=>a[k][t]&&a[k][t].a!==f.a))+1;
    trigger=a.C1.findIndex(f=>f.a!==f.b)+1;
    $("cases").value=c.id;
    $("lineage").textContent=`${c.tag==="Historical"?"Historical diagnostic":c.tag+" example"} · ${c.regime==="healthy"?"Healthy input":c.device+" replacement"} · ${c.topology}`;
    $("title").textContent=`#${c.group}  /  ${c.title}`;
    $("seed").textContent=`Seed ${c.seed}  ·  ${mode==="live"?"Local simulation":"Recorded replay"}`;
    $("rec").setAttribute("aria-pressed",mode==="recorded");
    $("live").setAttribute("aria-pressed",mode==="live");
    $("editbar").hidden=mode!=="live";
    $("threshold").value=edits.h;
    $("shuffle").disabled=edits.shuffle>=50;
    $("diverge").disabled=!split;
    $("diverge").textContent=split?"First split · "+pad(split):"No split";
    $("trigger").disabled=!trigger;
    $("trigger").textContent=trigger?"Guard turn · "+pad(trigger):"No guard turn";
    $("footer").textContent=(mode==="live"?"Core28 · local WASM · recorded donor":"Recorded traces · no policy running")+"  /  "+DATA.id.slice(0,10);
    $("cards").innerHTML=arms.map(id=>`<article class="panel card" style="--ink:${colors[id]}" data-arm="${id}">
      <div class="cardTitle"><h2><span class="tag">${id}</span>${names[id]}</h2><span class="score" id="score${id}"></span></div>
      <span class="sub">${hints[id]}</span><div class="map" id="map${id}"></div>
      <div class="cardBottom" id="bottom${id}"></div><div class="cost" id="cost${id}"></div></article>`).join("");
    const x=a.C1,b=a.C0;
    const change=trigger?`On move ${trigger}, the guard replaced ${dir[x[trigger-1].b].toLowerCase()} with ${dir[x[trigger-1].a].toLowerCase()}. `:"The guard never changed a command. ";
    const detail=!trigger?"Both candidate routes are identical.":
        win(b)&&!win(x)?"The original won. The intervention cost the mission.":
        win(b)?`The original already won. The turn ${x.length===b.length?"cost no extra moves":x.length>b.length?"cost "+(x.length-b.length)+" extra moves":"saved "+(b.length-x.length)+" moves"}.`:
        win(x)?`REBOUND collected all five on move ${x.length}. The original timed out with ${last(b).got}.`:
        `Both timed out. REBOUND collected ${last(x).got} and the original collected ${last(b).got}.`;
    $("sumLabel").textContent=mode==="live"?"Live result":"Recorded result";
    $("summary").textContent=change+detail;
    render(1);
}
function metric(label,val,mono=false){
    return `<div class="metric"><span>${label}</span><strong class="${mono?"mono":""}">${val}</strong></div>`;
}
function render(t){
    move=Math.max(1,Math.min(60,t));
    $("focus").value=focus;
    $("review").checked=review;
    $("reviewLabel").textContent=review?"Evaluator maps · hidden from controllers":"Sensor views · positions hidden";
    document.querySelector(".legend").hidden=!review;
    for(const id of arms){
        const frames=run.agents[id],f=fAt(frames),done=move>frames.length;
        $("map"+id).innerHTML=map(id,frames,f);
        $("map"+id).parentElement.classList.toggle("selected",id===focus);
        $("score"+id).innerHTML=`<b class="gem">◆</b> ${f.got}/5`;
        const label=done?"Finished":`<span class="arrow">${arrows[f.a]}</span> ${dir[f.a]}`;
        const verdict=win(frames)?"Won · "+frames.length:"Timeout · 60";
        $("bottom"+id).innerHTML=`<strong>${label}</strong><span class="result ${win(frames)?"":"miss"}">${verdict}</span>`;
        const text=review?(done?"Route ended":f.hit?"Blocked":"Moved"):"Command only";
        $("cost"+id).textContent=text+" · "+(60-Math.min(move,frames.length))+" moves left";
    }
    const seq=run.agents[focus],f=fAt(seq),idx=Math.min(move,seq.length);
    const prev=f.obs.slice(50,54).indexOf("1");
    $("sensor").innerHTML=patch(f,focus);
    $("previous").innerHTML=`<span>Previous command<b>${prev<0?"None":dir[prev]}</b></span>
     <span>Pickup observed<b>${f.obs[54]==="1"?"Yes":"No"}</b></span>`;
    $("caption").textContent=`Raw 5 × 5 view before move ${idx}. A command alone cannot confirm movement.`;
    const state=unhex(f.guard),armed=focus==="C1";
    const trust=focus==="M0"?"Local only":f.active?"In use":f.revoked?"Rejected":f.known?"Solved locally":"Absent";
    const pair=f.active?dir[f.l]+" / "+dir[f.d]:"Inactive";
    $("info").innerHTML=metric("Advice",focus==="M0"?"None":c.packet.match(/../g).join(" ").toUpperCase(),true)
        +metric("Trust",trust)+metric("Local / advised",pair)+metric("Proposed → sent",dir[f.b]+" → "+dir[f.a])
        +metric("Matching frames",armed?state[8]+" / "+edits.h:"Off")
        +metric("Interventions left",armed?1-state[9]:"Off")+metric("Guard memory",armed?"10 bytes":"0 bytes");
    let title="Guard off",explain=focus==="M0"?"The mapper follows its own sensor history.":"The original candidate follows its normal proposal.";
    if(armed){
        [title,explain]=({
            wait:["Watching the patch","The same walls, crystals, pickup and proposal must repeat for "+edits.h+" frames."],
            unknown:["Missing reading","The streak resets when a wall value is unknown."],
            mapper:["Guard intervened","A repeated view suggests a possible obstruction. The shadow mapper supplied one command."],
            left:["Guard intervened","The mapper proposed the same direction. A single left turn used the recovery allowance."],
            spent:["Allowance spent","One intervention already occurred. Normal proposals continue until the mission ends."]
        })[f.reason];
    }
    $("reason").innerHTML=`<b>${title}</b>${explain}`;
    $("now").textContent=pad(move);
    $("scrub").value=move;
    $("ticks").innerHTML=Array.from({length:60},(_,i)=>`<i class="${i<move?"past":""} ${i+1===trigger?"fire":""}"></i>`).join("");
    $("prev").disabled=move===1;$("next").disabled=move===60;
}
function pause(){
    clearInterval(timer);timer=null;
    $("play").textContent="▶ Play";$("play").setAttribute("aria-label","Play");
}
function play(){
    if(timer!==null){pause();return}
    if(move>=60)render(1);
    $("play").textContent="Ⅱ Pause";$("play").setAttribute("aria-label","Pause");
    timer=setInterval(()=>{render(move+1);if(move===60)pause()},650/Number($("speed").value));
}
function seek(t){pause();render(t)}
function loadCase(id){
    c=DATA.cases.find(o=>o.id===id);
    edits=initial();say("");reset();
}
function setMode(value){mode=value;edits=initial();say("");reset()}
function snapshot(){
    return {version:1,build:DATA.id,mode,id:c.id,move,review,focus,edits,stream:run.stream,
            speed:$("speed").value,contrast:document.body.classList.contains("hc"),
            frames:arms.map(k=>fAt(run.agents[k]))};
}
async function saveFile(){
    pause();
    const state=snapshot();
    const text=JSON.stringify({state,sha256:await checksum(JSON.stringify(state))});
    const a=document.createElement("a");
    a.href=URL.createObjectURL(new Blob([text],{type:"application/json"}));
    a.download="REBOUND-"+c.group+"-move-"+move+".json";a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),1000);
    say("Snapshot exported with a SHA-256 checksum.");
}
function verifyInput(s){
    const exact=(obj,keys)=>obj&&typeof obj==="object"&&!Array.isArray(obj)&&
        Object.keys(obj).sort().join(",")===keys;
    if(!exact(s,"build,contrast,edits,focus,frames,id,mode,move,review,speed,stream,version")||
       !exact(s.edits,"h,open,shuffle"))throw Error("Unknown configuration");
    const obj=DATA.cases.find(x=>x.id===s.id);
    if(!obj||s.build!==DATA.id||s.version!==1||!["live","recorded"].includes(s.mode)||
        (s.mode==="live"&&!engine)||![2,3,4,6].includes(s.edits.h)||
        !Number.isInteger(s.move)||s.move<1||s.move>60||!arms.includes(s.focus)||
        typeof s.review!=="boolean"||typeof s.contrast!=="boolean"||!["0.5","1","2","4"].includes(s.speed)||
        !Array.isArray(s.edits.open)||s.edits.open.length>121||
        !Number.isInteger(s.edits.shuffle)||s.edits.shuffle<0||s.edits.shuffle>50||
        (s.mode==="recorded"&&JSON.stringify(s.edits)!==JSON.stringify(initial())))throw Error("Unknown configuration");
    const seen=new Set();
    for(const p of s.edits.open){
        if(!Array.isArray(p)||p.length!==2||!p.every(n=>Number.isInteger(n)&&n>0&&n<12)||
            obj.walls[p[0]][p[1]]!=="#"||seen.has(p.join()))throw Error("Invalid opening");
        seen.add(p.join());
    }
    const recomputed=s.mode==="live"?simulate(obj,s.edits):{agents:obj.agents,stream:obj.seed};
    const frames=arms.map(k=>recomputed.agents[k][Math.min(recomputed.agents[k].length,s.move)-1]);
    if(recomputed.stream!==s.stream||JSON.stringify(frames)!==JSON.stringify(s.frames))throw Error("Snapshot mismatch");
    return obj;
}
async function openFile(file){
    pause();
    try{
        if(file.size>100000)throw Error("File too large");
        const {state,sha256}=JSON.parse(await file.text());
        if(await checksum(JSON.stringify(state))!==sha256)throw Error("Checksum mismatch");
        const obj=verifyInput(state);
        c=obj;mode=state.mode;edits=state.edits;focus=state.focus;review=state.review;
        $("speed").value=state.speed;setContrast(state.contrast);
        reset();render(state.move);say("Verified snapshot restored. Playback is paused.");
    }catch(err){say("Import rejected. "+err.message)}
    $("file").value="";
}
function setContrast(v){
    document.body.classList.toggle("hc",v);$("contrast").setAttribute("aria-pressed",v);
}
$("cases").onchange=e=>loadCase(e.target.value);
$("speed").onchange=()=>{if(timer!==null){pause();play()}};
$("scrub").oninput=e=>seek(+e.target.value);
$("restart").onclick=()=>seek(1);$("prev").onclick=()=>seek(move-1);$("next").onclick=()=>seek(move+1);
$("play").onclick=play;$("diverge").onclick=()=>seek(split);$("trigger").onclick=()=>seek(trigger);
$("focus").onchange=e=>{focus=e.target.value;render(move)};
$("review").onchange=e=>{review=e.target.checked;render(move)};
$("contrast").onclick=()=>setContrast(!document.body.classList.contains("hc"));
$("guide").onclick=()=>{pause();$("lesson").showModal()};
$("closeLesson").onclick=()=>$("lesson").close();
$("openLesson").onclick=()=>{mode="recorded";review=true;focus="C1";loadCase(DATA.cases[0].id);$("lesson").close()};
$("export").onclick=saveFile;$("import").onclick=()=>$("file").click();
$("file").onchange=e=>{if(e.target.files[0])openFile(e.target.files[0])};
$("rec").onclick=()=>setMode("recorded");$("live").onclick=()=>setMode("live");
$("threshold").onchange=e=>{edits.h=Number(e.target.value);reset()};
$("shuffle").onclick=()=>{edits.shuffle++;reset()};
$("undo").onclick=()=>{edits=initial();reset()};
$("cards").onclick=e=>{
    const card=e.target.closest(".card");if(!card)return;
    const map=e.target.closest(".map");
    if(mode==="live"&&review&&map){
        const b=map.getBoundingClientRect();
        const y=Math.floor((e.clientY-b.y)*13/b.height),x=Math.floor((e.clientX-b.x)*13/b.width);
        if(y>0&&y<12&&x>0&&x<12&&run.walls[y][x]==="#"){
            edits.open.push([y,x]);reset();say("Wall opened for all three controllers. Moves restart from the same origin.");return;
        }
    }
    focus=card.dataset.arm;render(move);
};
function showStudy(){
    const panel=DATA.study[$("panel").value],rows=panel.slices[$("regime").value];
    const labels={...names,M1:"Mapper + left turn",C2:"Candidate + left turn"};
    $("studyTitle").textContent=panel.passed+" of "+panel.total+" criteria passed";
    $("plot").innerHTML=rows.map(row=>{
        const pc=row.wins*100/row.n;
        const gate=row.ok===null?"":` · <em class="${row.ok?"pass":""}">Lower ${row.lower} pp · ${row.ok?"Pass":"Miss"}</em>`;
        const detail=row.arm==="C1"?row.fires+" interventions across this selection":
            `REBOUND ${row.pp} pp · ${row.gains} rescued / ${row.losses} lost`+gate;
        return `<div class="comparison"><h3><span>${row.arm} · ${labels[row.arm]}</span><span>${row.wins} / ${row.n} · ${pc.toFixed(2)}%</span></h3>
         <div class="bar"><i style="width:${pc}%;background:${colors[row.arm]||"var(--dim)"}"></i></div>
         <small>${detail}</small></div>`;
    }).join("");
}
$("results").onclick=()=>{pause();showStudy();$("study").showModal()};
$("panel").onchange=showStudy;$("regime").onchange=showStudy;
$("closeStudy").onclick=()=>$("study").close();
document.addEventListener("keydown",e=>{
    if($("lesson").open||$("study").open||$("audit").open||e.altKey||e.ctrlKey||e.metaKey||["SELECT","INPUT"].includes(e.target.tagName))return;
    if(e.code==="Space"&&e.target.tagName!=="BUTTON"){e.preventDefault();play()}
    else if(e.code==="ArrowRight"){e.preventDefault();seek(move+1)}
    else if(e.code==="ArrowLeft"){e.preventDefault();seek(move-1)}
    else if(e.code==="Home"){e.preventDefault();seek(1)}
});
async function init(){
    for(const o of DATA.cases)$("cases").add(new Option(o.tag+" #"+o.group+" · "+o.title,o.id));
    reset();
    const body={...DATA};delete body.id;delete body.runtime;
    if(await checksum(JSON.stringify(body))!==DATA.id)throw Error("Recording integrity failed");
    $("check").textContent="✓ Replay verified";
    $("results").hidden=!DATA.study;
    if(!DATA.runtime){$("live").hidden=true;return}
    engine=await startEngine(DATA.runtime);
    let verified=0;
    for(const o of DATA.cases)verified+=parity(o);
    $("check").textContent="✓ "+verified.toLocaleString("en-US")+" decisions matched";
    $("live").disabled=false;
}
init().catch(err=>{$("check").textContent="Check failed";say(err.message);console.error(err)});
