"""Recheck sealed results from the offline kit, without editing the frozen scorer.

Parallel workers write the frozen independent block format. Returning only
a shard number avoids sending its locally constructed defaultdict over IPC.
The published serial collector reads every cache entry and scores as before.
"""
import argparse
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from itertools import batched
from pathlib import Path

from bench.files import ROOT, canonical, digest, on_power, save, sha
from bench.independent import packets, require
from . import independent
from .common import CACHE, LOCKED, REPORT, load


def prepare(job):
    _,_,key,path=job
    independent.block(job)
    require(path.is_file(),"missing block cache")
    return key[1]


def prefill(folder,workers,cache):
    cfg=independent.validate_plan(folder)
    panel=cfg["name"]
    groups=load(panel)
    signature=digest(canonical([sha(folder/"seal.json"),sha(Path(independent.__file__)),
                                sha(ROOT/"bench/independent.py"),cfg["split"]]))
    rows=zip(groups,packets(folder,cfg),strict=True)
    pending=deque()
    count=0
    def finish():
        nonlocal count
        require(pending.popleft().result()==count,"unordered batch")
        count+=1
        if count%32==0 or count==cfg["shards"]:
            print(panel,"physics",count,"of",cfg["shards"],flush=True)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i,batch in enumerate(batched(rows,cfg["width"])):
            if panel in LOCKED and not on_power():
                raise RuntimeError("connect mains power and resume")
            path=cache/signature/f"{i:05d}.json.gz"
            pending.append(pool.submit(prepare,(cfg,batch,[signature,i],path)))
            if len(pending)>=2*workers:
                finish()
        while pending:
            finish()
    require(count==cfg["shards"],"missing batch")


def compare(path,reference,data):
    save(path,data)
    require(sha(path)==sha(reference),"different bytes, inspect "+str(path))
    print(reference.name,sha(path),"matched",flush=True)


def check(panel,out,workers=1):
    require(panel in ("smoke",*LOCKED) and workers in range(1,5),"invalid request")
    if panel in LOCKED and not on_power():
        raise RuntimeError("use AC to recheck a full panel")
    require(not out.resolve().is_relative_to(REPORT.resolve()),"choose a separate verification folder")
    folder=REPORT/"runs"/panel
    cache=out/"physics"
    if workers>1:
        prefill(folder,workers,cache)
    sheet=independent.recount(folder,workers=1,cache=cache)
    name=f"{panel}-independent.json"
    compare(out/name,REPORT/name,sheet)
    if panel in LOCKED:
        from .score import score
        result=score(folder,sheet)
        compare(out/f"{panel}.json",REPORT/f"{panel}.json",result)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("panel",choices=["smoke",*LOCKED,"all"],nargs="?",default="smoke")
    parser.add_argument("--workers",type=int,choices=range(1,5),default=1)
    parser.add_argument("--out",type=Path,default=CACHE/"recheck")
    args=parser.parse_args()
    for name in (("smoke",*LOCKED) if args.panel=="all" else (args.panel,)):
        check(name,args.out,args.workers)
