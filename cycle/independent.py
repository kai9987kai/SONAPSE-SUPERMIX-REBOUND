"""Policy-free audit of sealed ABAB outcomes.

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
import struct
from bench.files import ROOT, read, sha, save, canonical, digest, on_power
from bench.independent import packets, check_board, observe, physics, require, DELTAS, NAMES
from .common import CONFIG, STUDY, LOCKED, load

NEGATIVE=struct.pack("<f",-1.)
ZERO=bytes(4)
ARMS=("M0","C0","C1","M1","C2","MX","CX","MY","CY")
TURN=dict(zip("NSWE","WESN"))
PAIR_KEYS=tuple((x,y) for x in ARMS for y in ARMS if x!=y)


def windows(path,patches):
    """First flat and alternating opportunities, evaluated on the original route."""
    require(len(path)==len(patches),"unaligned decision tape")
    same=cycle=-1
    valid=[NEGATIVE not in x[:100] for x in patches]
    for i in range(3,len(path)):
        if not all(valid[i-3:i+1]):
            continue
        a,b,c,d=patches[i-3:i+1]
        p,q,r,s=path[i-3:i+1]
        if same<0 and a==b==c==d and p==q==r==s:
            same=i
        if (cycle<0 and a==c and b==d and a!=b and p==r and q==s and p!=q
                and a[-4:]==b[-4:]==ZERO):
            cycle=i
    return same,cycle


def route(start,path,blocked):
    y,x=start
    locations=[(y,x)]
    for a,hit in zip(path,blocked,strict=True):
        if not hit:
            dy,dx=DELTAS[NAMES.index(a)]
            y,x=y+dy,x+dx
        locations.append((y,x))
    return locations


def verify_arm(arm,row,base,flat,cycle):
    i=next((k for k,(a,b) in enumerate(zip(row["path"],base["path"])) if a!=b),-1)
    if arm[1]=="0":
        expected=-1
    elif arm[1] in ("1","2"):
        expected=flat
    elif arm[1]=="Y":
        expected=cycle
    else:
        expected=min((t for t in (flat,cycle) if t>=0),default=-1)
    require(i==row["first"]==expected and row["cost"]==int(i>=0),"wrong trigger or charge")
    if i<0:
        require(row["reason"]=="none" and row["trace"]==base["trace"],"no-change drift")
    elif arm=="C1":
        require(row["reason"] in ("mapper","left"),"wrong prior fallback")
        if row["reason"]=="left":
            require(row["path"][i]==TURN[base["path"][i]],"wrong prior left turn")
    else:
        require(row["path"][i]==TURN[base["path"][i]],"turn direction")
        cause=("left" if arm[1] in ("1","2") else ("cycle" if i==cycle else "repeat"))
        require(row["reason"]==cause,"wrong reason")


def examine(g,r,group,arms):
    require(set(arms)==set(ARMS),"arm coverage")
    sensor=observe(g,r,group)
    patches={}
    blocked={}
    for arm,row in arms.items():
        patches[arm]=[]
        blocked[arm]=physics(sensor,group,row,arm,patches[arm])
    key="transfer" if g["transfer"] else r
    details=[]
    for prefix,old in (("C","C2"),("M","M1")):
        original=prefix+"0"
        expanded=prefix+"X"
        base=arms[original]
        revised=arms[expanded]
        flat,cycle=windows(base["path"],patches[original])
        for arm,row in arms.items():
            if arm[0]==prefix:
                verify_arm(arm,row,base,flat,cycle)
        t=revised["first"]
        if t<0:
            continue
        is_cycle=t==cycle
        chosen=prefix+"Y" if is_cycle else old
        require(revised["trace"]==arms[chosen]["trace"],"different single-detector continuation")
        require(patches[expanded][:t+1]==patches[original][:t+1],"different history before trigger")
        pos=route(group["start"],base["path"],blocked[original])
        a,b,c,d,e=pos[t-3:t+2]
        retrace=(a==c==e and b==d and a!=b)
        xs=patches[expanded]
        details.append(dict(panel=g["split"],group=g["id"],cluster=g["cluster"],arm=expanded,
            regime=key,family=g["family"],reason=revised["reason"],first=t,repeat_at=flat,cycle_at=cycle,
            prior_fired=flat>=0,base_won=base["win"],old_won=arms[old]["win"],won=revised["win"],
            cycle_only_won=arms[prefix+"Y"]["win"],won_against_mapper=revised["win"]-arms["M0"]["win"],
            base_blocked=blocked[original][t],new_blocked=blocked[expanded][t],
            actual_two_positions=retrace,commands=base["path"][t-3:t+1],issued=revised["path"][t],
            new_patch=xs[t+1] not in xs[:t+1] if t+1<len(xs) else None,
            consensus=revised["consensus"],extra_ticks=revised["steps"]-arms[old]["steps"],
            pickup_delta=revised["pickups"]-arms[old]["pickups"]))
    return details


def block(job):
    cfg,rows,key,destination=job
    if cfg["name"] in LOCKED and not on_power():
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
            changes.extend(examine(g,r,item,arms))
            counts["tasks"]+=1
            counts["episodes"]+=len(arms)
            counts["ticks"]+=sum(x["steps"] for x in arms.values())
            for arm,x in arms.items():
                if arm[1] in ("X","Y"):
                    counts["new_episodes"]+=1
                    counts["new_ticks"]+=x["steps"]
                    counts["new_turns"]+=x["cost"]
            for a,b in PAIR_KEYS:
                left,right=arms[a]["win"],arms[b]["win"]
                totals[subset][a+"-"+b].update(n=1,left=left,right=right,rescues=int(left>right),
                                              ties=int(left==right),losses=int(left<right))
    data=dict(totals=totals,counts=counts,events=changes)
    if destination:
        save(destination,gzip.compress(canonical(dict(key=key,data=data,checksum=digest(canonical(data)))),mtime=0))
    return data


def validate_plan(folder):
    cfg=read(folder/"plan.json")
    name=cfg["name"]
    require(name in STUDY["panels"] and cfg["arms"]==list(ARMS)==STUDY["arms"] and
            cfg["threshold"]==4 and cfg["design"]==sha(CONFIG.parent/"design.json") and
            cfg["split"]==sha(CONFIG/f"{name}.jsonl.gz") and cfg["schema"]==STUDY["schema"],
            "unregistered configuration")
    if name in LOCKED:
        lock=read(CONFIG/"freeze.json")
        require(sha(CONFIG/"freeze.json")==cfg["lock"] and lock["design"]==STUDY and
                lock["commitment"]==digest(canonical({k:v for k,v in lock.items() if k!="commitment"})) and
                lock["files"][f"cycle/configs/{name}.jsonl.gz"]==cfg["split"],"unfrozen run")
        parent=read(ROOT/"configs/freeze.json")
        require(parent["commitment"]==cfg["original"]==STUDY["parent_lock"]
                and digest(canonical(lock["upstream"]))==cfg["imported"] and
                sha(ROOT/"configs/freeze.json")==lock["files"]["configs/freeze.json"],"parent identity")
        require(all((lock["files"].get(k)==h or parent["files"].get(k)==h) and sha(ROOT/k)==h
                    for k,h in cfg["sources"].items()),"unregistered runner")
        require(all(sha(ROOT/k)==h for k,h in lock["files"].items()),"changed study input")
    return cfg


def recount(folder,workers=1,cache=None):
    cfg=validate_plan(folder)
    panel=cfg["name"]
    groups=load(panel)
    stamp=sha(folder/"seal.json")
    require(len(groups)==cfg["groups"],"roster length")
    signature=digest(canonical([stamp,sha(Path(__file__)),sha(ROOT/"bench/independent.py"),cfg["split"]]))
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
    require(totals["groups"]==len(groups) and totals["episodes"]==totals["tasks"]*len(ARMS),"denominators")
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
