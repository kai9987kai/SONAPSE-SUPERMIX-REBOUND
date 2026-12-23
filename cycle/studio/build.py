"""Two versions of the cycle comparison. Only the local live file embeds the model."""
import argparse
import base64
from pathlib import Path
from bench.files import read, sha, digest, canonical, save, on_power
from bench.agent_run import run
from bench.history import fixtures
from bench.layout import restore as historical_board
from bench.cohort import load as original
from bench.shards import records
from bench.setup import check
from cycle.trial import compare
from cycle.policy import factory
from cycle.boards import restore
from cycle.directions import branch
from cycle.common import REPORT, CACHE, STUDY, LOCKED, load
from src.vendor import PILOT
from parallax.runner import deploy
from parallax.worlds import Timeline, fault

HERE=Path(__file__).resolve().parent
TITLES={"confirm":"Confirmation","repeat":"Internal repeat"}


def capture(g,donor,r,w,panel,title,focus="CX",expected=None):
    tl=Timeline(g,r,w)
    source=tl.base
    meta={}
    arms={}
    for arm in STUDY["arms"]:
        row,steps,_=run(tl,donor,arm,4,trace=True,factory=factory)
        if expected and row!=expected[arm]:
            raise ValueError(("viewer differs from recorded trajectory",g["id"],r,arm))
        arms[arm]=row
        frames=[[f["action"],f["proposal"],f["shadow"],f["local"] if f["active"] else None,
                 f["donor"] if f["active"] else None,f["calls"],int(f["probe"]),int(f["mask"] is not None),
                 int(f["revoked"]),f["state"],f["reason"]] for f in steps]
        meta[arm]=dict(tape=frames,trace=row["trace"],got=row["pickups"],hits=row["hits"])
    compare(arms)
    origin=dict(id=g["id"],donor=donor,start=source.start,resources=sorted(source.res0),
                walls=["".join("#" if x else "." for x in line) for line in source.walls],results={r:arms})
    choices={}
    for arm in ("CX","MX"):
        if arms[arm]["reason"]=="cycle":
            res=branch(g,origin,r,arm,source)
            choices[arm]={letter:dict(path=v["path"],win=v["win"],got=v["pickups"])
                          for letter,v in res["paths"].items()}
    erased=[] if tl.noise is None else [sum(int(v)<<i for i,v in enumerate(row)) for row in tl.noise]
    return dict(id=f"{panel}-{g['id']}-{r}-{focus}",panel=panel,title=title,group=g["id"],focus=focus,
                regime="transfer" if g.get("transfer") and r=="structured" else r,
                terrain=g["topology"],seed=g["target"],start=source.start,
                items=origin["resources"],walls=origin["walls"],door=tl.door,erased=erased,
                mask=fault(g,r),packet=donor["packet"],arms=meta,options=choices)


def history():
    tasks=[]
    for panel,i,r,title in (("development",543,"healthy","The loop breaks"),
                            ("train",558,"persistent","A blocked exit")):
        g=original(panel)[i]
        tasks.append(capture(g,deploy(g),r,historical_board(g),"RC1 "+panel,title))
    g,d,r=next(case for case in fixtures() if case[0]["id"]==2851)
    tasks.append(capture(g,d,r,None,"PARALLAX","North into stone"))
    return tasks


def fresh(name):
    source=read(REPORT/f"{name}-independent.json")
    score=read(REPORT/f"{name}.json")
    folder=REPORT/"runs"/name
    if source["seal"]!=score["seal"] or source["seal"]!=sha(folder/"seal.json"):
        raise ValueError("unsealed cases")
    groups=load(name)
    # Include every alternating-first event. The two controllers can share a task.
    # Add the first primary timeout without a turn and the first old-rule rescue.
    rank=["structured","healthy","transfer","random","persistent","scene","missing"]
    selected={}
    for v in sorted(source["events"],key=lambda e:(rank.index(e["regime"]),e["group"])):
        if v["reason"]!="cycle":
            continue
        label={(0,1):"Rescued route",(1,0):"Lost route",(1,1):"Both finish",(0,0):"Both time out"}[
            v["old_won"],v["won"]]
        condition="structured" if v["regime"]=="transfer" else v["regime"]
        selected.setdefault((v["group"],condition),{})[v["arm"]]=dict(
            label=label,first=v["first"],blocked=v["new_blocked"],physical=v["actual_two_positions"],
            won=v["won"],prior=v["old_won"],commands=v["commands"],issued=v["issued"])
    samples=[]
    seen=set()
    for item in records(folder):
        g=groups[item["id"]]
        rows=item["results"].get("structured")
        if rows and not g["transfer"] and (item["id"],"structured") not in selected:
            x=rows["CX"]
            label=None
            if not x["cost"] and not x["win"]:
                label="Missed by both rules"
            elif x["reason"]=="repeat" and x["win"] and not rows["C0"]["win"]:
                label="Identical views"
            if label and label not in seen:
                seen.add(label)
                samples.append(capture(g,item["donor"],"structured",restore(g),TITLES[name],label,"CX",rows))
        for r,results in item["results"].items():
            events=selected.pop((item["id"],r),{})
            if events:
                arm="CX" if "CX" in events else "MX"
                case=capture(g,item["donor"],r,restore(g),TITLES[name],events[arm]["label"],arm,results)
                if set(case["options"])!=set(events):
                    raise ValueError("event roles differ from the sealed tape")
                case["turns"]=events
                samples.append(case)
    if selected:
        raise ValueError("missing alternating examples")
    samples.sort(key=lambda c:(rank.index(c["regime"]),c["group"]))
    diagnostic=read(REPORT/f"{name}-directions.json")
    if diagnostic["seal"]!=score["seal"]:
        raise ValueError("direction report refers to a different experiment")
    paired={}
    for k,contrasts in score["contrasts"].items():
        values=contrasts["CX-C2"]
        row=score["reach"][k]["C"]
        paired[k]={key:values[key] for key in ("n","rescues","losses","ties","ci95_pp","delta_pp")}
        paired[k].update(early=row["cycle_first"]["n"],true_returns=row["cycle_first"]["real_returns"],
                         blocked=row["cycle_first"]["blocked_turns"],eligible=row["ceiling_wins"])
    summary=dict(name=TITLES[name],passed=score["passes"],required=score["required"],paired=paired,
                 best=diagnostic["counts"]["structured"]["CX"]["additional_over_prior"],
                 timing=score["gates"]["timing"],interaction=score["gates"]["interaction"],
                 ceiling=score["reach"]["structured"]["C"],gates=score["gates"],
                 results={k:{a:r["counts"] for a,r in values.items()} for k,values in score["regimes"].items()})
    return samples,summary


def build(dest,live=False,examples=False):
    check()
    content=dict(schema="cycle-lab-1",cases=history(),results=[])
    if not examples:
        if not on_power():
            raise RuntimeError("use mains for full rebuild")
        for name in LOCKED:
            cases,panel=fresh(name)
            content["cases"].extend(cases)
            content["results"].append(panel)
        # Prefer a fresh two-state example. The sort uses no win or loss label.
        opportunities=[c for c in content["cases"] if c["panel"] in TITLES.values()
                       and c["focus"] in c["options"]]
        if opportunities:
            content["start"]=min(opportunities,key=lambda c:(
                c["focus"]!="CX",c["regime"]!="structured",c["panel"],c["group"]))["id"]
    payload=canonical(content).decode("ascii").replace("<","\\u003c")
    meta=dict(id=digest(payload.encode("ascii")))
    if live:
        wasm=CACHE/"native/cycle-private.wasm"
        pico=PILOT/"ascent/core28_v1.pico"
        report=read(REPORT/"conformance-smoke.json")
        if sha(wasm)!=report["engines"]["wasm"]["sha256"] or sha(pico)!=report["checkpoint"]:
            raise ValueError("incorrect live module")
        meta["runtime"]=dict(binary=base64.b64encode(wasm.read_bytes()).decode(),
                    pico=base64.b64encode(pico.read_bytes()).decode(),wasm=sha(wasm),weights=sha(pico))
    text=(HERE/"template.html").read_text("utf8")
    for part,file in (("CSS","lab.css"),("ENGINE","engine.js"),("PLAYER","player.js"),("SESSION","session.js")):
        text=text.replace("<!--"+part+"-->",(HERE/file).read_text("utf8"))
    text=text.replace("<!--DATA-->",payload).replace("<!--META-->",canonical(meta).decode("ascii"))
    save(dest,text.encode("utf8"))
    print(dest,len(content["cases"]),"cases",sha(dest))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--live",action="store_true")
    parser.add_argument("--examples",action="store_true",help="historical examples only")
    args=parser.parse_args()
    build(args.out,args.live,args.examples)
