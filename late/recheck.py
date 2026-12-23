"""Recompute the locked physical evidence and analysis without upstream models.

The independent checker rebuilds walls, observed patches, positions and every
paired outcome. This wrapper requires exact bytes for the delivered reports.
"""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
from bench.files import save, sha, on_power, read, ROOT
from bench.independent import packets, require
from .common import REPORT, CACHE, LOCKED
from .independent import recount, validate_plan, GRID
from .score import score
from .diagnostic import analyze


def selection():
    """Re-rank development results with an implementation independent of selection.py."""
    folder=REPORT/"runs/development"
    cfg=validate_plan(folder)
    expected=read(REPORT/"development.json")
    require(sha(folder/"seal.json")==expected["seal"],"development seal")
    winners=defaultdict(Counter)
    rankings={key:Counter() for key in GRID}
    totals=Counter()
    import gzip
    import json
    with gzip.open(REPORT.parent/"configs/development.jsonl.gz") as f:
        for row,item in zip(map(json.loads,f),packets(folder,cfg),strict=True):
            require(row["id"]==item["id"],"misaligned development labels")
            for r,arms in item["results"].items():
                k="transfer" if row["transfer"] else r
                totals[k]+=1
                for name,entry in arms.items():
                    winners[k][name]+=entry["win"]
                    if not name.startswith("CL."):
                        continue
                    rule=name.split(".")[1]
                    if k=="structured":
                        rankings[rule]["losses"]+=entry["win"]<arms["CX"]["win"]
                    if entry["reason"]=="late":
                        rankings[rule][k]+=1
    require(winners==expected["wins"] and sum(totals.values())==expected["tasks"] and
            expected["episodes"]==expected["tasks"]*len(cfg["arms"]),"development counts")
    keys={}
    for rule in GRID:
        def net(k):
            return winners[k]["CL."+rule]-winners[k]["CX"]
        late=rankings[rule]
        ok=(late["structured"]>0 and net("healthy")*200>=-totals["healthy"] and
            all(50*net(k)>=-totals[k] for k in ("persistent","random","scene")))
        rank=[net("structured"),winners["structured"]["CL."+rule]-winners["structured"]["CF."+rule],
              -late["losses"],-late["healthy"]]
        given=expected["candidates"][rule]
        require((ok,rank)==(given["eligible"],given["rank"]),"ranking evidence")
        keys[rule]=(ok,rank)
    best=max(keys,key=keys.get)
    require(best==expected["choice"]==read(REPORT.parent/"configs/freeze.json")["choice"] and
            keys[best][0]==expected["screen_passed"],"changed selection")
    print("Reconstructed development choice",best,flush=True)
    return best


def check(panel,out,workers):
    require(on_power(),"use mains power")
    require(not any(out.resolve().is_relative_to(p.resolve()) for p in
                    (REPORT,ROOT/"cycle/reports",ROOT/"reports")),"separate verification path required")
    folder=REPORT/"runs"/panel
    def compare(name,data):
        path=save(out/name,data)
        require(sha(path)==sha(REPORT/name),"different bytes "+str(path))
        print(name,sha(path),"matched",flush=True)
    sheet=recount(folder,workers,out/"physics")
    compare(f"{panel}-independent.json",sheet)
    if panel=="development":
        selection()
    if panel in LOCKED:
        compare(f"{panel}.json",score(folder,sheet))
        compare(f"{panel}-mechanism.json",analyze(panel))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("panel",choices=("smoke","development",*LOCKED))
    p.add_argument("--workers",type=int,default=1,choices=range(1,5))
    p.add_argument("--out",type=Path,default=CACHE/"rechecked")
    args=p.parse_args()
    check(args.panel,args.out,args.workers)
