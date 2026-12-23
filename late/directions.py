"""Post-score comparison of four commands at the first new opportunity.

This evaluator knows completed outcomes. It cannot choose an action at runtime.
"""
import argparse
from collections import Counter
import gzip
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from bench.files import canonical,digest,read,sha,save,on_power
from bench.agent_run import run, NAMES
from bench.independent import observe, physics
from bench.shards import lease, seal
from src.guard import Decision
from .boards import restore
from .common import LOCKED, REPORT, CACHE
from src.controller import Navigator
from .runner import plan
from parallax.worlds import Timeline


class Forced(Navigator):
    """Reviewer-only branch. The test index is never available to a policy."""
    def __init__(self,arm,index,action):
        super().__init__(arm[0]+"0",4)
        self.at=index
        self.forced=action

    def reset(self,packet):
        super().reset(packet)
        self.index=-1

    def step(self,obs):
        self.index+=1
        previous,count=self.base.last,self.base.repeats
        proposed=super().step(obs)
        if self.index!=self.at or proposed.action==self.forced:
            return proposed
        self.base.last=self.forced
        self.base.repeats=count+1 if self.forced==previous else 1
        self.state=bytes(9)+bytes([1])
        return Decision(self.state,self.forced,"forced")


def branch(g,item,r,arm,world=None):
    rows=item["results"][r]
    revised=rows[arm]
    original=rows[arm[0]+"0"]
    prior=rows[arm[0]+"X"]
    fixed=rows[arm[0]+"F"]
    t=revised["first"]
    if revised["reason"]!="late" or t<4 or (0<=prior["first"]<=t):
        raise ValueError("not a late-first opportunity")
    tl=Timeline(g,r,restore(g) if world is None else world)
    views=observe(g,r,item)
    prefix=set()
    paths={}
    for ix,letter in enumerate(NAMES):
        p=Forced(arm,t,ix)
        row,steps,_=run(tl,item["donor"],arm,4,trace=True,factory=lambda *_:p)
        if (p.index<t or row["path"][t]!=letter or
            row["path"][:t]!=original["path"][:t] or row["cost"]>1):
            raise ValueError("different intervention")
        history=bytes.fromhex(row["packet"])+b"".join(bytes.fromhex(s["obs"]) for s in steps[:t+1])
        history+=row["path"][:t].encode()
        prefix.add(digest(history))
        physics(views,item,row,arm)
        paths[letter]=row
    if len(prefix)!=1:
        raise ValueError("decision histories differ")
    base=original["path"][t]
    chosen=revised["path"][t]
    for row in (original,revised,fixed):
        observed=paths[row["path"][t]]
        if any(observed[k]!=row[k] for k in ("trace","win","path","pickups","packet","calls","probes","status","hits")):
            raise ValueError("different factual continuation")
    if any(x["cost"]!=int(a!=base) for a,x in paths.items()):
        raise ValueError("wrong forced budget")
    return dict(group=g["id"],arm=arm,first=t,family=g["family"],condition=r,
                regime="transfer" if g["transfer"] else r,prior_won=prior["win"],
                prior_at=prior["first"],fixed=fixed["path"][t],prefix=prefix.pop(),proposed=base,chosen=chosen,paths=paths)


def stats(rows,n):
    totals=Counter({k:0 for k in ("first","actual","prior","best","all_fail","additional_over_prior")})
    for x in rows:
        best=max(p["win"] for p in x["paths"].values())
        prior=x["prior_won"]
        totals.update(first=1,actual=x["paths"][x["chosen"]]["win"],prior=prior,
                      best=best,all_fail=1-best,additional_over_prior=max(best-prior,0))
    return dict(**totals,n=n,net_fixed=totals["actual"]-totals["prior"],
                best_forced_net=totals["best"]-totals["prior"],
                max_gain_with_deferral_pp=100*totals["additional_over_prior"]/n)


def batch(job):
    folder,groups,i,signature,cache=job
    if not on_power():
        raise RuntimeError("AC required for branch audit")
    target=cache/f"{i:05d}.json.gz"
    with lease(cache/f"{i:05d}.lock"):
        if target.exists():
            record=json.loads(gzip.decompress(target.read_bytes()))
            if record["key"]!=[signature,i] or record["hash"]!=digest(canonical(record["rows"])):
                raise ValueError("changed audit cache")
            return record["rows"]
        rows=[]
        with gzip.open(folder/f"{i:05d}.jsonl.gz") as f:
            for g,line in zip(groups,f,strict=True):
                item=json.loads(line)
                if g["id"]!=item["id"]:
                    raise ValueError("branch tape order")
                w=None
                for condition,arms in item["results"].items():
                    for arm in ("CL","ML"):
                        if arms[arm]["reason"]=="late":
                            w=w or restore(g)
                            rows.append(branch(g,item,condition,arm,w))
        record=dict(key=[signature,i],hash=digest(canonical(rows)),rows=rows)
        save(target,gzip.compress(canonical(record),compresslevel=2,mtime=0))
        return rows


def analyze(name,root,out,workers=1):
    if not on_power():
        raise RuntimeError("connect mains power")
    cfg,groups=plan(name)
    folder=root/"runs"/name
    report=read(root/(name+".json"))
    if report["seal"]!=sha(folder/"seal.json") or read(folder/"plan.json")!=cfg:
        raise ValueError("changed comparison")
    seal(folder,cfg)
    signature=digest(canonical([sha(Path(__file__)),report["seal"],sha(root/(name+".json"))]))
    cache=CACHE/"directions"/name/signature
    cache.mkdir(exist_ok=True,parents=True)
    width=cfg["width"]
    tasks=[(folder,groups[i*width:(i+1)*width],i,signature,cache) for i in range(cfg["shards"])]
    rows=[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for n,part in enumerate(pool.map(batch,tasks),1):
            rows.extend(part)
            if n%32==0 or n==len(tasks):
                print(name,n,len(tasks),len(rows),"branch points",flush=True)
    if report["seal"]!=sha(folder/"seal.json"):
        raise ValueError("changed parent seal")
    seal(folder,cfg)
    totals={}
    for key in ("structured","transfer","healthy","persistent","random","scene","missing"):
        totals[key]={}
        for arm in ("CL","ML"):
            events=[v for v in rows if v["arm"]==arm and v["regime"]==key]
            eligible=report["reach"][key][arm[0]]
            calc=stats(events,eligible["n"])
            if (calc["first"]!=eligible["late_first"]["n"] or
                    calc["net_fixed"]!=eligible["late_first"]["rescues"]-eligible["late_first"]["losses"] or
                    calc["additional_over_prior"]>eligible["ceiling_wins"]):
                raise ValueError("mismatched opportunity count")
            totals[key][arm]=calc
    path=save(out/f"{name}-directions.jsonl.gz",
              gzip.compress(b"".join(canonical(x)+b"\n" for x in rows),mtime=0))
    proof=dict(data=sha(path),seal=report["seal"],post_score=True,deployable=False,
               counts=totals,opportunities=len(rows),continuations=4*len(rows))
    save(out/f"{name}-directions.json",proof)
    print(name,len(rows),"triggers",4*len(rows),"directions",totals["structured"])


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("panel",choices=LOCKED)
    p.add_argument("--root",type=Path,default=REPORT)
    p.add_argument("--out",type=Path,default=CACHE/"diagnostic")
    p.add_argument("--workers",type=int,choices=range(1,5),default=1)
    a=p.parse_args()
    analyze(a.panel,a.root,a.out,a.workers)
