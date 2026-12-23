"""Policy-free audit of sealed late-search outcomes.

Uses the RC1 independent physics implementation and a direct sliding-window
predicate over each original command tape. Never imports the new controller,
detector, upstream simulator or the study scorer. Works from the release alone.
"""
import argparse
from collections import Counter, defaultdict, deque
from concurrent.futures import ProcessPoolExecutor
import gzip
import json
from pathlib import Path
from bench.files import ROOT, read, sha, save, canonical, digest, on_power
from bench.independent import packets, check_board, observe, physics, require
from cycle.independent import verify_arm, windows, route
from .common import CONFIG, STUDY, LOCKED, load
from .window import opportunity, verify_late

GRID=("full-return","core-return","full-any","core-any")
ARMS=("M0","C0","C1","M1","C2","MX","CX","MF","CF","ML","CL")
PAIR_KEYS=tuple((x,y) for x in ARMS for y in ARMS if x!=y)
DEVELOPMENT=list(ARMS[:7])+[k+"."+rule for rule in GRID for k in ARMS[7:]]


def examine(g,r,group,arms,cfg):
    require(set(arms)==set(cfg["arms"]),"arm coverage")
    sensor=observe(g,r,group)
    patches={}
    blocked={}
    for arm,row in arms.items():
        patches[arm]=[]
        blocked[arm]=physics(sensor,group,row,arm,patches[arm])
    key="transfer" if g["transfer"] else r
    details=[]
    for prefix in "CM":
        original=prefix+"0"
        old=prefix+"X"
        base=arms[original]
        parent=arms[old]
        flat,cycle=windows(base["path"],patches[original])
        for arm,row in arms.items():
            if arm[0]==prefix and arm[1] not in ("L","F"):
                verify_arm(arm,row,base,flat,cycle)
        pos=route(group["start"],base["path"],blocked[original])
        for rule in ([cfg["choice"]] if cfg["choice"] else GRID):
            suffix="" if cfg["choice"] else "."+rule
            same_time=prefix+"F"+suffix
            expanded=prefix+"L"+suffix
            left,revised=arms[same_time],arms[expanded]
            window=opportunity(base["path"],patches[original],rule)
            new=verify_late(expanded,revised,base,parent,window)
            require(verify_late(same_time,left,base,parent,window)==new,"unmatched control")
            t=revised["first"]
            if t<0:
                continue
            xs=patches[expanded]
            require(xs[:t+1]==patches[original][:t+1]==patches[same_time][:t+1],"prefix drift")
            if left["path"][t]==revised["path"][t]:
                require(left["trace"]==revised["trace"],"action-matched continuation drift")
            if window:
                window["same_cell"]=pos[window["t"]]==pos[window["prior"]]
            details.append(dict(panel=g["split"],group=g["id"],cluster=g["cluster"],arm=expanded,
                regime=key,family=g["family"],reason=revised["reason"],first=t,repeat_at=flat,
                cycle_at=cycle,window=window,prior_fired=bool(parent["cost"]),
                base_won=base["win"],old_won=parent["win"],won=revised["win"],fixed_won=left["win"],
                base_blocked=blocked[original][t],new_blocked=blocked[expanded][t],
                fixed_blocked=blocked[same_time][t],issued=revised["path"][t],fixed=left["path"][t],
                new_patch=xs[t+1] not in xs[:t+1] if t+1<len(xs) else None,
                consensus=revised["consensus"],extra_ticks=revised["steps"]-parent["steps"],
                pickup_delta=revised["pickups"]-parent["pickups"]))
    return details


def block(job):
    cfg,rows,key,destination=job
    if not on_power():
        raise RuntimeError("AC required for long recount")
    if destination and destination.exists():
        obj=json.loads(gzip.decompress(destination.read_bytes()))
        require(obj["key"]==key and obj["checksum"]==digest(canonical(obj["data"])),"recount cache")
        return obj["data"]
    totals=defaultdict(lambda:defaultdict(Counter))
    counts=Counter()
    changes=[]
    for g,item in rows:
        require(g["id"]==item["id"] and g["split"]==cfg["name"],"group order")
        check_board(g,item)
        counts["groups"]+=1
        if g["family"]=="ordinary":
            expected={"persistent","random","scene"}|({"missing"} if g["stress"] else set())
        else:
            expected={"healthy" if g["family"]=="healthy" else "structured"}
        require(set(item["results"])==expected,"conditions")
        for r,arms in item["results"].items():
            subset="transfer" if g["transfer"] else r
            changes.extend(examine(g,r,item,arms,cfg))
            counts["tasks"]+=1
            counts["episodes"]+=len(arms)
            counts["ticks"]+=sum(x["steps"] for x in arms.values())
            for arm,x in arms.items():
                if arm[1] in ("F","L"):
                    counts["new_episodes"]+=1
                    counts["new_ticks"]+=x["steps"]
                    counts["new_turns"]+=x["cost"]
            if cfg["name"] not in LOCKED:
                continue
            for a,b in PAIR_KEYS:
                left,right=arms[a]["win"],arms[b]["win"]
                totals[subset][a+"-"+b].update(n=1,left=left,right=right,rescues=int(left>right),
                                              ties=int(left==right),losses=int(left<right))
    data=dict(totals=totals,counts=counts,events=changes)
    if destination:
        save(destination,gzip.compress(canonical(dict(key=key,data=data,checksum=digest(canonical(data)))),mtime=0))
    # Eliminate local default factories before crossing a process boundary.
    return json.loads(canonical(data))


def validate_plan(folder):
    cfg=read(folder/"plan.json")
    name=cfg["name"]
    expected=list(ARMS) if name in LOCKED else DEVELOPMENT
    require(name in STUDY["panels"] and cfg["arms"]==expected and STUDY["arms"]==list(ARMS) and
            cfg["width"]==STUDY["width"] and cfg["original"]==STUDY["parent_lock"] and
            cfg["threshold"]==4 and cfg["design"]==sha(CONFIG.parent/"design.json") and
            cfg["split"]==sha(CONFIG/f"{name}.jsonl.gz") and cfg["schema"]==STUDY["schema"],
            "unregistered configuration")
    if name in LOCKED:
        lock=read(CONFIG/"freeze.json")
        require(sha(CONFIG/"freeze.json")==cfg["lock"] and lock["design"]==STUDY and
                lock["commitment"]==digest(canonical({k:v for k,v in lock.items() if k!="commitment"})) and
                cfg["choice"] in GRID and cfg["choice"]==lock["choice"] and
                lock["files"][f"late/configs/{name}.jsonl.gz"]==cfg["split"],"unfrozen run")
        parent=read(ROOT/"cycle/configs/freeze.json")
        require(parent["commitment"]==cfg["original"]==STUDY["parent_lock"]
                and digest(canonical(lock["upstream"]))==cfg["imported"] and
                sha(ROOT/"cycle/configs/freeze.json")==lock["files"]["cycle/configs/freeze.json"],"parent identity")
        require(all((lock["files"].get(k)==h or parent["files"].get(k)==h) and sha(ROOT/k)==h
                    for k,h in cfg["sources"].items()),"unregistered runner")
        require(all(sha(ROOT/k)==h for k,h in lock["files"].items()),"changed study input")
    else:
        require(cfg["choice"] is None and cfg["lock"] is None,"unexpected grid choice")
    return cfg


def recount(folder,workers=1,cache=None):
    cfg=validate_plan(folder)
    panel=cfg["name"]
    groups=load(panel)
    stamp=sha(folder/"seal.json")
    require(len(groups)==cfg["groups"],"roster length")
    signature=digest(canonical([stamp,sha(Path(__file__)),sha(ROOT/"bench/independent.py"),
                   sha(ROOT/"cycle/independent.py"),sha(ROOT/"late/window.py"),cfg["split"]]))
    pairs=defaultdict(lambda:defaultdict(Counter))
    totals=Counter()
    events=[]
    def merge(data):
        totals.update(data["counts"])
        for group,rows in data["totals"].items():
            for name,row in rows.items():
                pairs[group][name].update(row)
        events.extend(data["events"])
    def jobs():
        batch=[]
        for g,item in zip(groups,packets(folder,cfg),strict=True):
            batch.append((g,item))
            if len(batch)==cfg["width"] or g["id"]+1==len(groups):
                k=g["id"]//cfg["width"]
                yield cfg,batch,[signature,k],cache/signature/f"{k:05d}.json.gz" if cache else None
                batch=[]
    if workers==1:
        for entry in jobs():
            merge(block(entry))
    else:
        queue=deque()
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for i,entry in enumerate(jobs()):
                queue.append(pool.submit(block,entry))
                if len(queue)>=workers*2:
                    merge(queue.popleft().result())
                if i%64==63:
                    print(panel,"physics",i+1,cfg["shards"],flush=True)
            for task in queue:
                merge(task.result())
    require(totals["groups"]==len(groups) and totals["episodes"]==totals["tasks"]*len(cfg["arms"]),"denominators")
    for k in ("episodes","ticks","new_episodes","new_ticks","new_turns"):
        actual=sum(read(folder/f"{i:05d}.ok")[k] for i in range(cfg["shards"]))
        require(actual==totals[k],"count mismatch "+k)
    return dict(panel=panel,seal=stamp,**totals,paired=pairs,events=events)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    p.add_argument("--out",type=Path)
    p.add_argument("--workers",type=int,default=1,choices=range(1,5))
    p.add_argument("--cache",type=Path,help="optional local checksums for resumable physics blocks")
    a=p.parse_args()
    result=recount(a.folder,a.workers,a.cache)
    if a.out:
        save(a.out,result)
    print({k:v for k,v in result.items() if k not in ("paired","events")})
