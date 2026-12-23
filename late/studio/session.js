"use strict";
function plot(contrasts){
    const descriptions={"CL-CX":"Adding late search","CL-CF":"Exit choice vs left","CL-C0":"Original candidate",
        "CL-M0":"Original mapper","CL-ML":"Same rule on mapper","ML-MX":"Mapper gain","interaction":"Difference in gains"};
    const extent=Math.max(.05,...Object.values(contrasts).flatMap(([x,ci])=>[x,...ci].map(Math.abs)))*1.1;
    const position=x=>50+50*x/extent;
    $("forest").innerHTML=Object.entries(contrasts).map(([k,[x,[l,h],sparse]])=>{
        const range=pp(l)+" to "+pp(h);
        return '<div class="effect"><span>'+descriptions[k]+' <small>'+k.replace("interaction","ΔΔ")+'</small></span>'+
            '<span class="axis" aria-hidden="true"><i style="left:'+position(l)+'%;width:'+(position(h)-position(l))+
            '%"></i><b style="left:'+position(x)+'%"></b></span><strong>'+pp(x)+(sparse?" *":"")+
            '</strong><span class="range">'+range+'</span></div>';
    }).join("");
    const sparse=Object.values(contrasts).some(r=>r[2]);
    $("caution").textContent=(sparse?"* Few independent devices changed outcome in at least one direction. A narrow interval can understate uncertainty. ":"")+
        "The formal decisions use adjusted lower bounds. See all statistical decisions below.";
}
function results(){
    if(!DATA.results.length)return;
    const panel=DATA.results[Number($("panel").value)],key=$("regime").value;
    const d=panel.results[key],cx=d.CL,o=d.CX;
    const plus=100*(cx.won-o.won)/cx.n;
    const change=cx.won-o.won;
    const lead=(change>0?"+":"")+fmt(change);
    const figure=(a,b)=>'<div class="figure"><b>'+a+'</b><small>'+b+'</small></div>';
    $("highlights").innerHTML=figure(lead+" / "+fmt(cx.n),"Net wins over the earlier rules")+
        figure(pp(plus),"Success rate difference · selected condition")+
        figure(panel.passed+" / "+panel.required,"Required checks passed · whole panel");
    const contrast=panel.paired[key];
    plot(contrast.effects);
    const cells=[
        ["Rescued",contrast.rescues,"gain"],["Wins lost",contrast.losses,"harm"],
        ["Same outcome",contrast.ties,"tie"]
    ];
    $("pairs").innerHTML='<div><b>Same missions · CL versus CX</b><span>95% paired interval &nbsp; '+
        contrast.ci95_pp.map(pp).join(" to ")+'</span></div>'+
        '<div class="paired-numbers">'+cells.map(([name,n,t])=>
            '<span class="'+t+'"><strong>'+fmt(n)+'</strong> '+name+'</span>').join("")+'</div>'+
        '<p>Late search changed '+fmt(contrast.late)+' of '+fmt(contrast.n)+' missions. The previous match was at the same location on '+
        fmt(contrast.true_returns)+'. The new exit was blocked on '+fmt(contrast.blocked)+'.</p>'+
        '<p>Against a left turn at that same opportunity, late search rescued '+fmt(contrast.fixed.rescues)+
        ' missions and lost '+fmt(contrast.fixed.losses)+' wins ('+pp(contrast.fixed.delta_pp)+').</p>';
    $("resultsTable").innerHTML='<table><thead><tr><th>Arm</th><th>Wins</th><th>Success</th><th>Paid turns</th><th>Wins lost vs own base</th><th>Mean moves</th></tr></thead><tbody>'+
        ["C0","C1","C2","CX","CF","CL","M0","M1","MX","MF","ML"].map(k=>{
            const x=d[k];
            return '<tr class="'+(k==="CL"?"emph":"")+'"><td>'+k+" · "+names[k]+'</td><td>'+fmt(x.won)+' / '+
                fmt(x.n)+'</td><td>'+(100*x.won/x.n).toFixed(2)+'%</td><td>'+fmt(x.fired)+'</td><td>'+
                fmt(x.lost_original)+'</td><td>'+(x.ticks/x.n).toFixed(1)+'</td></tr>';
        }).join("")+'</tbody></table>';
    const reach=panel.ceiling;
    $("detail").textContent="On this panel’s primary structured tasks, late search acted first in "+fmt(reach.late_first.n)+
        " missions. The earlier rules lost "+fmt(reach.ceiling_wins)+" of those. Even with hindsight, choosing among four directions or deferring to the old rule could add at most "+
        fmt(panel.best)+" wins. A one-point improvement needed "+fmt(reach.required_timing_wins)+
        " net wins. The adjusted lower bound was "+pp(panel.timing.lower)+". "+
        fmt(panel.phase.unreached?.possible_but_never_in_view||0)+" further timeouts had time to reach the last crystal at pickup four, but no later view of it and no guard turn.";
    $("gates").innerHTML='<table><thead><tr><th>Condition and contrast</th><th>Difference</th><th>Adjusted lower</th><th>Minimum</th><th>Lower must exceed</th><th>Decision</th></tr></thead><tbody>'+
        Object.values(panel.gates).map(row=>'<tr><td>'+labels[row.regime]+" · "+row.contrast+(row.required?"":" (explanatory)")+
        '</td><td>'+pp(row.delta)+'</td><td>'+pp(row.lower)+'</td><td>'+(row.min_point==null?"—":pp(row.min_point))+
        '</td><td>'+pp(row.margin)+'</td><td>'+(row.passed?"Pass":"Miss")+'</td></tr>').join("")+
        '</tbody></table><p>Interaction is the candidate’s timing effect minus the mapper’s. One-sided bounds share an error budget across 32 tests. Map families stay separate.</p>';
}
function snapshot(){
    return {version:1,study:DATA.id,id:c.id,focus:focus(),against:left(),move,usingLive,
        maps:$("maps").checked,speed:$("speed").value,edit,stream:world.stream,
        tapes:[left(),focus()].map(k=>world.frames[k].slice(0,move).map(f=>f.tape))};
}
async function saveView(){
    stop();
    const state=snapshot(),body=JSON.stringify(state);
    const file=new Blob([JSON.stringify({state,sha256:await sha(body)})],{type:"application/json"});
    const url=URL.createObjectURL(file);
    const el=document.createElement("a");el.href=url;el.download="late-search-"+c.group+"-"+move+".json";el.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
}
const keys=(obj,expected)=>obj&&typeof obj==="object"&&!Array.isArray(obj)&&
    Object.keys(obj).sort().join("|")===expected.split(" ").sort().join("|");
async function loadView(file){
    stop();
    demand(file.size<100000,"File exceeds snapshot limit");
    const payload=JSON.parse(await file.text());
    demand(keys(payload,"state sha256")&&payload.sha256===await sha(JSON.stringify(payload.state)),"Checksum mismatch");
    const s=payload.state;
    demand(keys(s,"version study id focus against move usingLive maps speed edit stream tapes")&&
       s.version===1&&s.study===DATA.id&&typeof s.usingLive==="boolean"&&typeof s.maps==="boolean","Invalid configuration");
    const task=DATA.cases.find(v=>v.id===s.id);
    demand(task&&["CL","ML"].includes(s.focus)&&[".5","1","2","4"].includes(s.speed),"Unknown case or playback setting");
    demand(comparisons(s.focus[0]).includes(s.against),"Unknown comparator");
    demand(!s.usingLive||!!engine,"Live receiver required");
    demand(keys(s.edit,"open shuffle")&&Array.isArray(s.edit.open)&&s.edit.open.length<=121&&
        Number.isInteger(s.edit.shuffle)&&s.edit.shuffle>=0&&s.edit.shuffle<=100,"Invalid edits");
    const seen=new Set();
    for(const p of s.edit.open){
        demand(Array.isArray(p)&&p.length===2&&p.every(n=>Number.isInteger(n)&&n>0&&n<12)&&
            task.walls[p[0]][p[1]]==="#"&&!seen.has(p.join()),"Invalid opening");
        seen.add(p.join());
    }
    const ids=[s.against,s.focus];
    const fresh=simulate(task,s.usingLive?engine:null,s.edit,ids);
    const upTo=Math.max(...ids.map(id=>fresh.frames[id].length));
    demand(Number.isInteger(s.move)&&s.move>0&&s.move<=upTo&&fresh.stream===s.stream,"Inconsistent checkpoint");
    const expected=ids.map(id=>fresh.frames[id].slice(0,s.move).map(f=>f.tape));
    demand(JSON.stringify(expected)===JSON.stringify(s.tapes),"Replay mismatch");
    c=task;usingLive=s.usingLive;move=s.move;edit=s.edit;
    setBase(s.focus[0],s.against);$("maps").checked=s.maps;$("speed").value=s.speed;
    update(false);alignResults();$("notice").textContent="Snapshot restored from recomputed commands.";
}
function error(err){$("notice").textContent=err.message;}
function catalogue(){
    const events=DATA.cases.flatMap((entry,index)=>Object.entries(entry.turns||{}).map(([arm,turn])=>
        ({entry,index,arm,turn})));
    if(!events.length)return;
    $("browse").hidden=$("catalogue").hidden=false;
    for(const panel of DATA.results)$("eventPanel").add(new Option(panel.name,panel.name));
    $("catalogueName").textContent="Browse all "+events.length+" late turns";
    $("browse").onclick=()=>{
        $("catalogue").open=true;
        $("catalogue").scrollIntoView({block:"start"});
        $("eventType").focus({preventScroll:true});
    };
    const test={
        rescued:t=>t.won>t.prior,lost:t=>t.won<t.prior,
        finish:t=>t.won&&t.prior,timeout:t=>!t.won&&!t.prior,
        forward:t=>!t.physical,blocked:t=>t.blocked
    };
    function render(){
        const set=$("eventPanel").value,id=$("eventArm").value,kind=$("eventType").value;
        const group=$("eventGroup").value.trim().replace(/^#/,"");
        const selected=events.filter(({entry,arm,turn})=>
            (!group||String(entry.group)===group)&&
            (!set||entry.panel===set)&&(!id||arm===id)&&(!kind||test[kind](turn)));
        $("eventCount").textContent=selected.length+" / "+events.length+" turns";
        $("eventRows").innerHTML=selected.length?
            '<table><thead><tr><th>Case</th><th>Panel</th><th>Condition</th><th>Arm</th><th>Move</th><th>Proposal</th><th>Turn</th><th>Location</th><th>Outcome</th></tr></thead><tbody>'+
            selected.map(({index,entry,arm,turn:t})=>'<tr><td><button data-case="'+index+'" data-arm="'+arm+
                '" aria-label="Open '+entry.panel+' '+entry.group+' '+arm+'">#'+entry.group+'</button></td><td>'+entry.panel+
                '</td><td>'+labels[entry.regime]+'</td><td>'+arm+'</td><td>'+(t.first+1)+'</td><td>'+t.commands+
                '</td><td>'+t.issued+(t.blocked?' · blocked':'')+'</td><td>'+(t.physical?"Same cell":"Different cell")+
                '</td><td>'+t.label+'</td></tr>').join("")+'</tbody></table>':'<p>No turns match these filters.</p>';
        $("eventRows").scrollTop=0;
    }
    for(const id of ["eventPanel","eventArm","eventType"])$(id).onchange=render;
    $("eventGroup").oninput=render;
    function openTurn(entry,arm){
        c=entry;
        setBase(arm[0]);
        edit=clean();update();alignResults();
        window.scrollTo(0,0);
        $("turn").focus({preventScroll:true});
    }
    $("eventRows").onclick=e=>{
        const selected=e.target.closest("button[data-case]");
        if(selected)openTurn(DATA.cases[Number(selected.dataset.case)],selected.dataset.arm);
    };
    // A link can select a recorded decision only. Edits and controller state are never read from it.
    function linkedTurn(){
        const key=location.hash.slice(1);
        const found=events.find(({entry,arm})=>key===[entry.panel==="Confirmation"?"confirm":"repeat",
            entry.group,entry.regime,arm].join("-"));
        if(found)openTurn(found.entry,found.arm);
    }
    window.addEventListener("hashchange",linkedTurn);
    render();
    linkedTurn();
}
function bind(){
    $("case").onchange=()=>{
        c=DATA.cases.find(v=>v.id===$("case").value);setBase(c.focus[0]);edit=clean();update();
        alignResults();
    };
    $("base").onchange=()=>{setBase($("base").value);update();};
    $("against").onchange=()=>update(false);
    $("time").oninput=e=>jumpTo(+e.target.value);
    $("play").onclick=play;
    $("prev").onclick=()=>jumpTo(move-1);
    $("next").onclick=()=>jumpTo(move+1);
    $("home").onclick=()=>jumpTo(1);
    $("end").onclick=()=>jumpTo(max);
    $("turn").onclick=()=>jumpTo(trigger);
    $("observations").onclick=e=>{
        const tile=e.target.closest("button[data-at]");
        if(tile)jumpTo(Number(tile.dataset.at));
    };
    $("split").onclick=()=>jumpTo(divergence);
    $("maps").onchange=draw;
    $("speed").onchange=()=>{if(timer){stop();play();}};
    $("record").onclick=()=>{usingLive=false;edit=clean();update(false);};
    $("live").onclick=()=>{usingLive=true;update(false);};
    $("guide").onclick=()=>{$("lesson").hidden=!$("lesson").hidden;$("guide").setAttribute("aria-expanded",!$("lesson").hidden);};
    $("contrast").onclick=()=>{
        $("contrast").setAttribute("aria-pressed",document.body.classList.toggle("strong"));draw();
    };
    $("save").onclick=()=>saveView().catch(error);
    $("load").onclick=()=>$("file").click();
    $("file").onchange=async()=>{
        const file=$("file").files[0];$("file").value="";
        if(file)try{await loadView(file);}catch(err){error(err);}
    };
    $("shuffle").onclick=()=>{if(usingLive&&edit.shuffle<100){edit.shuffle++;update();}};
    $("undo").onclick=()=>{edit=clean();update();};
    for(const boardId of ["before","after"])$(boardId).onclick=e=>{
        const target=e.target.closest("svg");
        if(!target||!usingLive||!$("maps").checked)return;
        const point=new DOMPoint(e.clientX,e.clientY).matrixTransform(target.getScreenCTM().inverse());
        const x=Math.floor(point.x/24),y=Math.floor(point.y/24);
        if(x>0&&x<12&&y>0&&y<12&&world.walls[y][x]==="#"){
            edit.open.push([y,x]);update();
        }else $("notice").textContent="Choose an interior wall to open it for both runs.";
    };
    document.addEventListener("keydown",e=>{
        if(!ready||e.altKey||e.ctrlKey||e.metaKey||e.target.matches("select,input,textarea"))return;
        if(e.code==="Space"&&e.target.matches("button,summary,a"))return;
        const actions={ArrowLeft:()=>jumpTo(move-1),ArrowRight:()=>jumpTo(move+1),Home:()=>jumpTo(1),End:()=>jumpTo(max),Space:play};
        if(actions[e.code]) {e.preventDefault();actions[e.code]();}
    });
    $("panel").onchange=results;
    $("regime").onchange=results;
}
function alignResults(){
    const i=DATA.results.findIndex(row=>row.name===c.panel);
    if(i<0)return;
    $("panel").value=String(i);
    $("regime").value=c.regime;
    results();
}
async function boot(){
    demand(await sha(RAW)===DATA.id,"Recorded data checksum failed");
    const records=await verifyCases(null);
    if(DATA.runtime){
        engine=await receiver(DATA.runtime);
        demand(await verifyCases(engine)===records,"Incomplete live replay");
        usingLive=true;
        $("live").disabled=false;
    }
    for(const task of DATA.cases){
        const group=task.panel.replace("Internal repeat","Repeat").replace("Development","Dev");
        const suffix=task.turns?" · "+labels[task.regime]+" "+task.focus:"";
        $("case").add(new Option(group+" #"+task.group+" · "+task.title+suffix,task.id));
    }
    $("check").textContent="✓ "+fmt(records)+(engine?" live decisions matched":" commands verified");
    $("jump").hidden=$("results").hidden=!DATA.results.length;
    DATA.results.forEach((v,i)=>$("panel").add(new Option(v.name,String(i))));
    for(const key of Object.keys(labels))$("regime").add(new Option(labels[key],key));
    c=DATA.cases.find(entry=>entry.id===DATA.start)||DATA.cases[0];
    setBase(c.focus[0]);bind();update();results();alignResults();catalogue();
    ready=true;
}
boot().catch(err=>{
    $("check").textContent="Verification failed";$("check").style.color="#ffb895";
    $("notice").textContent=err.message;console.error(err);
});
