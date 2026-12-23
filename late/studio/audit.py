"""Check the distributable offline recording against sealed trajectories and results."""
import argparse
import gzip
import json
from struct import pack
from pathlib import Path

from bench.files import digest, read, save, sha
from bench.independent import NAMES, observe, physics, require
from src import guard as original
from cycle import guard as cycle_guard
from late import guard as search_guard
from late.common import REPORT, LOCKED, STUDY

NAMES_BY_PANEL={"confirm":"Confirmation","repeat":"Internal repeat"}


def payload(html):
    prefix=b'<script type="application/json" id="payload">'
    require(html.count(prefix)==1 and b'"runtime":{' not in html, "expected recorded lab only")
    raw=html.split(prefix)[1].split(b"</script>",1)[0]
    require(html.count(digest(raw).encode())==1,"payload identity")
    data=json.loads(raw)
    require(data["schema"]=="late-lab-1" and data["rule"]==read(REPORT/"development.json")["choice"] and len(data["results"])==len(LOCKED),"incomplete lab")
    ids={row["id"] for row in data["cases"]}
    require(len(ids)==len(data["cases"]) and data.get("start",data["cases"][0]["id"]) in ids,"case ID")
    return data


def verify_table(shown,score,post):
    require(shown["passed"]==score["passes"] and shown["required"]==score["required"]
            and shown["gates"]==score["gates"] and shown["ceiling"]==score["reach"]["structured"]["C"]
            and shown["timing"]==score["gates"]["timing"] and
            shown["best"]==post["counts"]["structured"]["CL"]["additional_over_prior"],"gate display")
    require(set(shown["results"])==set(score["regimes"])==set(shown["paired"]),"conditions")
    for regime,values in shown["results"].items():
        require(values=={k:v["counts"] for k,v in score["regimes"][regime].items()},"arm table")
        row=score["contrasts"][regime]["CL-CX"]
        early=score["reach"][regime]["C"]
        pair=shown["paired"][regime]
        require(all(row[k]==pair[k] for k in ("n","rescues","ties","losses","ci95_pp","delta_pp")),
                "paired results")
        control=score["contrasts"][regime]["CL-CF"]
        require(pair["fixed"]=={k:control[k] for k in ("n","rescues","ties","losses","ci95_pp","delta_pp")},
                "same-time fixed left comparison")
        require(pair["effects"]=={key:[score["contrasts"][regime][key][f]
                    for f in ("delta_pp","ci95_pp","sparse")] for key in
                    ("CL-CX","CL-CF","CL-C0","CL-M0","CL-ML","ML-MX","interaction")},"plot values")
        require(pair["late"]==early["late_first"]["n"] and
                pair["blocked"]==early["late_first"]["blocked_turns"] and
                pair["true_returns"]==early["breakdown"]["actual_return"]["n"] and
                pair["eligible"]==early["ceiling_wins"],"trigger counts")


def verify_decisions(tape, patches, arm):
    """Rebuild exact guard state from recorded proposals and independently regenerated sensor frames."""
    state = search_guard.EMPTY if arm[1] in ("F","L") else (
        cycle_guard.EMPTY if arm[1]=="X" else original.EMPTY)
    previous = -1
    for row,patch in zip(tape,patches,strict=True):
        obs = patch[:200]+pack("<4f",*(i==previous for i in range(4)))+patch[200:]
        issued,proposal,shadow = row[:3]
        if arm[1] in ("F","L"):
            out=search_guard.advance(state,obs,proposal,"full-return",arm[1]=="F")
        elif arm[1]=="X":
            out=cycle_guard.advance(state,obs,proposal)
        elif arm[1]=="0":
            out=original.Decision(original.EMPTY,proposal,"off")
        else:
            out=original.advance(state,obs,proposal,shadow,4,arm!="C1")
        require((issued,row[-2],row[-1])==(out.action,out.state.hex(),out.reason),"displayed guard history")
        previous,state = issued,out.state


def verify_case(example,group,item,branches):
    condition="structured" if example["regime"]=="transfer" else example["regime"]
    actual=item["results"][condition]
    require(example["group"]==item["id"]==group["id"] and
            group["transfer"]==(example["regime"]=="transfer"),"assignment")
    require(example["terrain"]==group["topology"] and example["seed"]==group["target"]
            and example["items"]==item["resources"] and example["start"]==item["start"] and
            example["walls"]==item["walls"] and example["packet"]==item["donor"]["packet"],"environment")
    sensor=observe(group,condition,item)
    _,bits,lost,_=sensor
    expected_noise=[sum(int(v)<<i for i,v in enumerate(row)) for row in (lost or [])]
    require(example["mask"]==sum(v<<i for i,v in enumerate(bits)) and
            example["door"]==(group["door"] if condition=="scene" else None) and
            example["erased"]==expected_noise, "sensor schedule")
    require(set(example["arms"])==set(actual)==set(STUDY["arms"]),"teaching arms")
    for name,arm in actual.items():
        shown=example["arms"][name]
        require(arm["trace"]==shown["trace"] and arm["pickups"]==shown["got"] and arm["hits"]==shown["hits"],
                "recorded outcome")
        tape=shown["tape"]
        patches=[]
        physics(sensor,item,arm,name,patches)
        verify_decisions(tape,patches,name)
        require("".join(NAMES[v[0]] for v in tape)==arm["path"] and sum(v[5] for v in tape)==arm["calls"]
                and sum(v[6] for v in tape)==arm["probes"],"command tape")
        changes=[t for t,v in enumerate(tape) if v[0]!=v[1]]
        require(changes==([arm["first"]] if arm["cost"] else []),"shown substitution")
        if changes:
            require(tape[changes[0]][-1]==arm["reason"],"trigger label")
        if name in ("CL","ML"):
            key=(example["group"],condition,name)
            require((name in example["options"])==(key in branches),"branch eligibility")
            if key in branches:
                row=branches[key]["paths"]
                options={d:dict(path=p["path"],win=p["win"],got=p["pickups"]) for d,p in row.items()}
                require(options==example["options"][name],"shown continuations")


def audit(file):
    browser=read(REPORT/"browser.json")
    data=payload(file.read_bytes())
    checks=sum(len(v["tape"]) for c in data["cases"] for v in c["arms"].values())
    require({x["live"] for x in browser["checks"]}=={True,False},"browser coverage")
    for run in browser["checks"]:
        require((run["live"] or run["sha256"]==sha(file)) and run["offline"] and not run["console_errors"]
                and run["cases"]==len(data["cases"]) and run["checks"]==checks and run["panels"]==2
                and run["conditions"]==len(data["results"][0]["results"]),"browser receipt")
    first=data["cases"][:8]
    require([row["group"] for row in first[:7]]==[2851,259,410,3931,43,543,558] and
            [row["panel"] for row in first]==["PARALLAX"]*5+["RC1 development","RC1 train","Development"],
            "historical scope")
    require(first[-1]["options"].get("CL"),"development example missing")
    out={}
    for name,shown in zip(LOCKED,data["results"],strict=True):
        title=NAMES_BY_PANEL[name]
        root=REPORT/"runs"/name
        index=read(root/"plan.json")
        stamp=sha(root/"seal.json")
        score=read(REPORT/(name+".json"))
        post=read(REPORT/(name+"-directions.json"))
        require(shown["name"]==title and score["seal"]==post["seal"]==stamp,"panel identity")
        verify_table(shown,score,post)
        require(shown["phase"]==read(REPORT/(name+"-mechanism.json"))["strata"]["C"],"phase display")
        directions=REPORT/(name+"-directions.jsonl.gz")
        require(sha(directions)==post["data"],"direction hash")
        with gzip.open(directions) as f:
            branches={(x["group"],x["condition"],x["arm"]):x for x in map(json.loads,f)}
        cases=[row for row in data["cases"] if row["panel"]==title]
        events=read(REPORT/(name+"-independent.json"))
        require(events["seal"]==stamp,"wrong event source")
        catalog={(v["group"],v["regime"],v["arm"]):v for v in events["events"] if v["reason"]=="late"}
        labels={(0,1):"Rescued route",(1,0):"Lost route",(1,1):"Both finish",(0,0):"Both time out"}
        require(len(catalog)==post["opportunities"]==len(branches),"different event population")
        for example in cases:
            require(set(example.get("turns",{}))==set(example["options"]),"missing event annotation")
            for role,turn in example.get("turns",{}).items():
                event=catalog.pop((example["group"],example["regime"],role))
                require(turn==dict(label=labels[event["old_won"],event["won"]],first=event["first"],
                                   blocked=event["new_blocked"],physical=event["window"]["same_cell"],
                                   prior_move=event["window"]["prior"]+1,fourth=event["window"]["fourth"],
                                   tried=event["window"]["tried"],fixed=event["fixed"],fixed_won=event["fixed_won"],
                                   prior=event["old_won"],won=event["won"],commands=event["window"]["proposal"],
                                   issued=event["issued"]),"incorrect annotation")
        require(not catalog,"incomplete event library")
        needed={x["group"] for x in cases}
        path=REPORT.parent/"configs"/(name+".jsonl.gz")
        require(sha(path)==index["split"],"assignment hash")
        with gzip.open(path) as f:
            groups={row["id"]:row for row in map(json.loads,f) if row["id"] in needed}
        for c in cases:
            i,j=divmod(c["group"],index["width"])
            marker=root/f"{i:05d}.ok"
            blob=root/f"{i:05d}.jsonl.gz"
            require(sha(marker)==read(root/"seal.json")["markers"][i] and
                    sha(blob)==read(marker)["sha256"],"shard hash")
            item=json.loads(gzip.decompress(blob.read_bytes()).splitlines()[j])
            verify_case(c,groups[c["group"]],item,branches)
        out[name]=dict(seal=stamp,cases=len(cases),arms=len(cases)*len(STUDY["arms"]),events=len(branches),
                       guard_checks=sum(len(a["tape"]) for c in cases for a in c["arms"].values()),
                       conditions=len(shown["results"]),gates=len(shown["gates"]))
    require(sum(x["cases"] for x in out.values())+8==len(data["cases"]),"extra case")
    return dict(html=sha(file),historical=7,development=1,decisions=checks,panels=out)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--file",type=Path,default=Path(__file__).with_name("index.html"))
    parser.add_argument("--out",type=Path)
    args=parser.parse_args()
    result=audit(args.file)
    if args.out:
        save(args.out,result)
    print(result)
