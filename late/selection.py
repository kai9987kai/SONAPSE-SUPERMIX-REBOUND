"""Mechanical development-only choice. No sealed-panel outcomes are inputs."""
from collections import Counter, defaultdict
from pathlib import Path
import argparse
from bench.files import sha, read, save
from bench.shards import records
from bench.layout import regimes, stratum
from .common import REPORT, CONFIG, load
from .basis import GRID, labels, implementations


def classify(tables):
    def net(table):
        return table["rescues"]-table["losses"]
    def ok(subset,margin):
        t=tables[subset]["CL-CX"]
        return 100*net(t)>=margin*t["n"]
    primary=tables["structured"]
    eligible=(primary["CL-CX"]["late"]>0 and ok("healthy",-.5) and
              all(ok(k,-2) for k in ("persistent","random","scene")))
    rank=[net(primary["CL-CX"]),net(primary["CL-CF"]),-primary["CL-CX"]["losses"],
          -tables["healthy"]["CL-CX"]["late"]]
    return dict(eligible=eligible,rank=rank,cases=tables)


def select(path):
    cfg=read(path/"plan.json")
    if (cfg["name"]!="development" or cfg["choice"] is not None or cfg["lock"] is not None or
            cfg["split"]!=sha(CONFIG/"development.jsonl.gz") or cfg["arms"]!=labels("development")
            or cfg["sources"]!=implementations()):
        raise ValueError("expected the complete registered development grid")
    totals={k:defaultdict(lambda:defaultdict(Counter)) for k in GRID}
    outcomes=defaultdict(Counter)
    episodes=tasks=0
    for g,row in zip(load("development"),records(path),strict=True):
        if g["id"]!=row["id"] or set(row["results"])!=set(regimes(g)):
            raise ValueError("task membership")
        for regime,arms in row["results"].items():
            if set(arms)!=set(cfg["arms"]):
                raise ValueError("incomplete grid")
            subset=stratum(g,regime)
            outcomes[subset].update({arm:out["win"] for arm,out in arms.items()})
            episodes+=len(arms)
            tasks+=1
            for rule in GRID:
                for prefix in "CM":
                    chosen=arms[prefix+"L."+rule]
                    for compare in ("X","F","0"):
                        other=arms[prefix+compare+("."+rule if compare=="F" else "")]
                        delta=chosen["win"]-other["win"]
                        totals[rule][subset][prefix+"L-"+prefix+compare].update(
                            n=1,left=chosen["win"],right=other["win"],rescues=int(delta>0),
                            losses=int(delta<0),ties=int(delta==0),late=int(chosen["reason"]=="late"))
    options={k:classify(totals[k]) for k in GRID}
    chosen=max(GRID,key=lambda k:(options[k]["eligible"],options[k]["rank"]))
    return dict(choice=chosen,screen_passed=options[chosen]["eligible"],seal=sha(path/"seal.json"),
                candidates=options,wins=outcomes,tasks=tasks,episodes=episodes)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    p.add_argument("--out",type=Path,default=REPORT/"development.json")
    args=p.parse_args()
    result=select(args.folder)
    save(args.out,result)
    print(result["choice"],result["screen_passed"])
    for rule,s in result["candidates"].items():
        print(rule,s["eligible"],s["rank"],dict(s["cases"]["structured"]["CL-CX"]))
