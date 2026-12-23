// Post-study inspection. This module only reads recorded evaluator trajectories.
(()=>{
    const letters="NSWE";
    const panel=()=>DATA.study[$("auditPanel").value].hindsight;
    const choice=()=>panel().cases[Number($("branch").value)];
    const names={C0:"Original",C1:"REBOUND",C2:"Left turn"};
    function label(item){
        const b=item.options[item.chosen.C0], g=item.options[item.chosen.C1];
        if(b.win&&!g.win)return "Lost win";
        if(!b.win&&g.win)return "Rescue";
        if(b.win)return "Both won";
        return Object.values(item.options).some(x=>x.win)?"Another turn wins":"All four fail";
    }
    function draw(item,letter,t){
        const branch=item.options[letter];
        const n=Math.min(t,branch.path.length);
        const path=[item.start];
        let items=item.items.slice(),hit=false,attempt;
        for(let i=0;i<n;i++){
            const [y,x]=last(path),[dy,dx]=moves[letters.indexOf(branch.path[i])];
            attempt=[y+dy,x+dx];
            hit=item.walls[y+dy][x+dx]==="#";
            path.push(hit?[y,x]:attempt);
            items=items.filter(p=>!equal(p,last(path)));
        }
        if(n===branch.path.length&&(5-items.length!==branch.got||Number(!items.length)!==branch.win))
            throw Error("Recorded direction outcome mismatch");
        const k=letters.indexOf(letter),win=!!branch.win,ink=win?"var(--mint)":"var(--amber)";
        const who=Object.keys(item.chosen).filter(id=>item.chosen[id]===letter).map(id=>names[id]).join(" · ");
        const [sy,sx]=path[item.tick-1];
        const pts=path.slice(item.tick-1).map(([y,x])=>(20*x+10)+","+(20*y+10)).join(" ");
        let drawing='<polyline points="'+pts+'" stroke="'+ink+'" stroke-width="3.4" fill="none" stroke-linejoin="round"/>';
        for(const point of items)drawing+=crystal(...point);
        drawing+='<circle cx="'+(20*sx+10)+'" cy="'+(20*sy+10)+'" r="7" fill="none" stroke="white" stroke-width="2"/>';
        if(hit&&t===n)drawing+='<path d="M-5 -5L5 5M5 -5L-5 5" transform="translate('+
            (20*attempt[1]+10)+' '+(20*attempt[0]+10)+')" stroke="var(--pink)" stroke-width="3"/>';
        drawing+=sprite(...last(path),[0,180,-90,90][letters.indexOf(branch.path[n-1])],ink);
        const outcome=win?"Win · "+branch.path.length:"Timeout · 60";
        const at=5-items.length+" / 5";
        return '<article style="--ink:'+ink+'"><h3>'+arrows[k]+' '+dir[k]+'</h3><div class="owner">'+
                (who||"Alternative")+'</div>'+tiles(item.walls,13,drawing,dir[k]+', move '+n+', '+at+' crystals, '+outcome)+
                '<div class="branchResult"><strong>'+outcome+'</strong><span>'+at+'</span></div></article>';
    }
    function show(t){
        const x=choice();
        $("branchTime").value=t;
        $("branchMove").textContent=pad(t);
        $("branches").innerHTML=Array.from(letters,l=>draw(x,l,t)).join("");
    }
    function load(){
        const x=choice(),n=Number($("branch").value);
        $("branchIntro").textContent="On move "+x.tick+", the original chose "+dir[letters.indexOf(x.chosen.C0)].toLowerCase()+
            ". REBOUND chose "+dir[letters.indexOf(x.chosen.C1)].toLowerCase()+". Each move still costs one turn.";
        $("branchPrev").disabled=n===0;
        $("branchNext").disabled=n===panel().cases.length-1;
        $("branchTime").min=x.tick;
        show(x.tick);
    }
    function populate(){
        const p=panel();
        $("bound").textContent="A perfect choice at every trigger could add at most "+p.gain+
            " wins (+"+p.pp+" percentage points) over the original. The target required "+p.target+
            ". All four directions failed in "+p.unreachable+" of "+p.cases.length+" interventions.";
        $("branch").replaceChildren(...p.cases.map((item,i)=>
            new Option("#"+item.id+" · "+item.family+" · "+label(item),i)));
        // Open a loss if one exists. Otherwise show the first rescue.
        let first=p.cases.findIndex(x=>label(x)==="Lost win");
        if(first<0)first=p.cases.findIndex(x=>label(x)==="Rescue");
        $("branch").value=Math.max(first,0);
        load();
    }
    $("turns").onclick=()=>{
        $("auditPanel").value=$("panel").value;
        populate();
        $("audit").showModal();
    };
    $("auditPanel").onchange=populate;
    $("branch").onchange=load;
    $("branchPrev").onclick=()=>{$("branch").selectedIndex--;load()};
    $("branchNext").onclick=()=>{$("branch").selectedIndex++;load()};
    $("branchStart").onclick=()=>show(choice().tick);
    $("branchEnd").onclick=()=>show(60);
    $("branchTime").oninput=e=>show(+e.target.value);
    $("closeAudit").onclick=()=>$("audit").close();
})();
