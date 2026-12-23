"""Two versions of the fourth-pickup comparison. Only the local live file embeds the model."""
import argparse
from functools import partial
import base64
from pathlib import Path
from bench.files import read, sha, digest, canonical, save, on_power
from bench.agent_run import run
from bench.history import fixtures
from bench.layout import restore as historical_board
from bench.cohort import load as original
from bench.shards import records
from bench.setup import check
from late.trial import compare
from late.policy import factory as make
from late.basis import choice
from late.boards import restore
from late.directions import branch
from late.common import REPORT, CACHE, STUDY, LOCKED, load
from src.vendor import PILOT
from parallax.runner import deploy
from parallax.worlds import Timeline, fault

RULE=choice()
factory=partial(make,rule=RULE)
HERE=Path(__file__).resolve().parent
TITLES={"confirm":"Confirmation","repeat":"Internal repeat"}


def capture(g,donor,r,w,panel,title,focus="CL",expected=None):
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
    compare(arms,RULE)
    origin=dict(id=g["id"],donor=donor,start=source.start,resources=sorted(source.res0),
                walls=["".join("#" if x else "." for x in line) for line in source.walls],results={r:arms})
    choices={}
    for arm in ("CL","ML"):
        if arms[arm]["reason"]=="late":
            # Published fixtures predate the additional transfer split.
            res=branch(dict(g,transfer=g.get("transfer",False)),origin,r,arm,source)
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
    names={2851:"North into stone",259:"Original rescue",410:"Late correction",
           3931:"Healthy finish",43:"Mapper timeout"}
    for g,d,r in fixtures():
        tasks.append(capture(g,d,r,None,"PARALLAX",names[g["id"]]))
    for i,r,title,panel in [(543,"healthy","A loop breaks","development"),
                             (558,"persistent","A blocked exit","train")]:
        g=original(panel)[i]
        tasks.append(capture(g,deploy(g),r,historical_board(g),"RC1 "+panel,title))
    # Provide a reproducible worked example even when rebuilding without test outcomes.
    groups=load("development")
    for item in records(REPORT/"runs/development"):
        g=groups[item["id"]]
        if g["transfer"]:
            continue
        rows=item["results"].get("structured",{})
        keep={k.partition(".")[0]:v for k,v in rows.items() if "." not in k or k.endswith("."+RULE)}
        if keep and keep["CL"]["reason"]=="late":
            tasks.append(capture(g,item["donor"],"structured",restore(g),"Development",
                         "The fourth pickup","CL",keep))
            break
    return tasks


def fresh(name):
    source=read(REPORT/f"{name}-independent.json")
    score=read(REPORT/f"{name}.json")
    mechanism=read(REPORT/f"{name}-mechanism.json")
    if mechanism["seal"]!=score["seal"]:
        raise ValueError("inconsistent phase analysis")
    folder=REPORT/"runs"/name
    if source["seal"]!=score["seal"] or source["seal"]!=sha(folder/"seal.json"):
        raise ValueError("unsealed cases")
    groups=load(name)
    # Keep every search turn, regardless of outcome or comparator.
    # Also show early rescues and near-complete timeouts in roster order.
    rank=["structured","healthy","transfer","random","persistent","scene","missing"]
    selected={}
    for v in sorted(source["events"],key=lambda e:(rank.index(e["regime"]),e["group"])):
        if v["reason"]!="late":
            continue
        label={(0,1):"Rescued route",(1,0):"Lost route",(1,1):"Both finish",(0,0):"Both time out"}[
            v["old_won"],v["won"]]
        condition="structured" if v["regime"]=="transfer" else v["regime"]
        selected.setdefault((v["group"],condition),{})[v["arm"]]=dict(
            label=label,first=v["first"],blocked=v["new_blocked"],physical=v["window"]["same_cell"],
            prior_move=v["window"]["prior"]+1,fourth=v["window"]["fourth"],tried=v["window"]["tried"],
            fixed=v["fixed"],fixed_won=v["fixed_won"],
            won=v["won"],prior=v["old_won"],commands=v["window"]["proposal"],issued=v["issued"])
    samples=[]
    seen=set()
    for item in records(folder):
        g=groups[item["id"]]
        rows=item["results"].get("structured")
        if rows and not g["transfer"] and (item["id"],"structured") not in selected:
            x=rows["CL"]
            label=None
            if not x["cost"] and x["pickups"]==4:
                label="One crystal left"
            elif x["reason"]=="repeat" and x["win"] and not rows["C0"]["win"]:
                label="Identical views"
            elif x["reason"]=="cycle" and x["win"] and not rows["C0"]["win"]:
                label="Alternating views"
            if label and label not in seen:
                seen.add(label)
                samples.append(capture(g,item["donor"],"structured",restore(g),TITLES[name],label,"CL",rows))
        for r,results in item["results"].items():
            events=selected.pop((item["id"],r),{})
            if events:
                arm="CL" if "CL" in events else "ML"
                case=capture(g,item["donor"],r,restore(g),TITLES[name],events[arm]["label"],arm,results)
                if set(case["options"])!=set(events):
                    raise ValueError("event roles differ from the sealed tape")
                case["turns"]=events
                samples.append(case)
    if selected:
        raise ValueError("missing late examples")
    samples.sort(key=lambda c:(rank.index(c["regime"]),c["group"]))
    diagnostic=read(REPORT/f"{name}-directions.json")
    if diagnostic["seal"]!=score["seal"]:
        raise ValueError("direction report refers to a different experiment")
    paired={}
    for k,contrasts in score["contrasts"].items():
        values=contrasts["CL-CX"]
        row=score["reach"][k]["C"]
        fields=("n","rescues","losses","ties","ci95_pp","delta_pp")
        paired[k]={field:values[field] for field in fields}
        paired[k].update(late=row["late_first"]["n"],true_returns=row["breakdown"]["actual_return"]["n"],
                         blocked=row["late_first"]["blocked_turns"],eligible=row["ceiling_wins"],
                         fixed={field:contrasts["CL-CF"][field] for field in fields})
        paired[k]["effects"]={key:[contrasts[key][f] for f in ("delta_pp","ci95_pp","sparse")]
                               for key in ("CL-CX","CL-CF","CL-C0","CL-M0","CL-ML","ML-MX","interaction")}
    summary=dict(name=TITLES[name],phase=mechanism["strata"]["C"],passed=score["passes"],required=score["required"],paired=paired,
                 best=diagnostic["counts"]["structured"]["CL"]["additional_over_prior"],
                 timing=score["gates"]["timing"],interaction=score["gates"]["interaction"],
                 ceiling=score["reach"]["structured"]["C"],gates=score["gates"],
                 results={k:{a:r["counts"] for a,r in values.items()} for k,values in score["regimes"].items()})
    return samples,summary


def build(dest,live=False,examples=False,also_live=None):
    check()
    content=dict(schema="late-lab-1",rule=RULE,cases=history(),results=[])
    content["start"]=content["cases"][-1]["id"]
    if not examples:
        if not on_power():
            raise RuntimeError("use mains for full rebuild")
        for name in LOCKED:
            cases,panel=fresh(name)
            content["cases"].extend(cases)
            content["results"].append(panel)
        # Prefer a fresh search example. The sort uses no win or loss label.
        opportunities=[c for c in content["cases"] if c["panel"] in TITLES.values()
                       and c["focus"] in c["options"]]
        if opportunities:
            content["start"]=min(opportunities,key=lambda c:(
                c["focus"]!="CL",c["regime"]!="structured",c["panel"],c["group"]))["id"]
    render(dest,content,live)
    if also_live:
        render(also_live,content,True)


def render(dest,content,live):
    payload=canonical(content).decode("ascii").replace("<","\\u003c")
    meta=dict(id=digest(payload.encode("ascii")))
    if live:
        wasm=CACHE/"native/late-private.wasm"
        pico=PILOT/"ascent/core28_v1.pico"
        report=read(REPORT/"conformance-smoke.json")
        if sha(wasm)!=report["engines"]["wasm"]["sha256"] or sha(pico)!=report["checkpoint"]:
            raise ValueError("incorrect live module")
        meta["runtime"]=dict(binary=base64.b64encode(wasm.read_bytes()).decode(),
                    pico=base64.b64encode(pico.read_bytes()).decode(),wasm=sha(wasm),weights=sha(pico))
    text=(HERE/"template.html").read_text("utf8")
    for part,file in (("CSS","lab.css"),("ENGINE","engine.js"),("PLAYER","player.js"),("SESSION","session.js")):
        part_text=(HERE/file).read_text("utf8")
        if part=="CSS":
            part_text=(HERE.parents[1]/"cycle/studio/lab.css").read_text("utf8")+"\n"+part_text
        text=text.replace("<!--"+part+"-->",part_text)
    text=text.replace("<!--DATA-->",payload).replace("<!--META-->",canonical(meta).decode("ascii"))
    save(dest,text.encode("utf8"))
    print(dest,len(content["cases"]),"cases",sha(dest))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--also-live",type=Path,help="also emit the private model-backed lab")
    parser.add_argument("--live",action="store_true")
    parser.add_argument("--examples",action="store_true",help="historical examples only")
    args=parser.parse_args()
    build(args.out,args.live,args.examples,args.also_live)
