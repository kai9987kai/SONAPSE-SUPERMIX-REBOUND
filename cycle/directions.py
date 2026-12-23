"""Post-score comparison of four commands at the first new opportunity.

This evaluator knows completed outcomes. It cannot choose an action at runtime.
"""
import argparse
from collections import Counter
import gzip
from pathlib import Path
from bench.files import canonical,digest,read,sha,save,on_power
from bench.agent_run import run, NAMES
from bench.independent import observe, physics
from bench.shards import records
from src.guard import Decision
from .boards import restore
from .common import LOCKED, REPORT, CACHE
from .policy import CycleNavigator
from .runner import plan
from parallax.worlds import Timeline


class Branch(CycleNavigator):
    def __init__(self,arm,direction):
        super().__init__(arm)
        self.direction=direction

    def reset(self,packet):
        super().reset(packet)
        self.taken=-1

    def step(self,obs):
        last,n=self.base.last,self.base.repeats
        result=super().step(obs)
        if result.reason=="repeat":
            raise ValueError("old trigger should not precede ABAB in this diagnostic")
        if result.reason!="cycle":
            return result
        if self.taken>=0:
            raise ValueError("second changed command")
        self.taken=self.base.t-1
        self.base.last=self.direction
        self.base.repeats=n+1 if self.direction==last else 1
        return Decision(result.state,self.direction,"forced")


def branch(g,item,r,arm,world=None):
    rows=item["results"][r]
    revised=rows[arm]
    original=rows[arm[0]+"0"]
    prior=rows["C2" if arm[0]=="C" else "M1"]
    t=revised["first"]
    if revised["reason"]!="cycle" or t<3 or (0<=prior["first"]<=t):
        raise ValueError("not a cycle-first opportunity")
    tl=Timeline(g,r,restore(g) if world is None else world)
    views=observe(g,r,item)
    prefix=set()
    paths={}
    for ix,letter in enumerate(NAMES):
        p=Branch(arm,ix)
        row,steps,_=run(tl,item["donor"],arm,4,trace=True,factory=lambda *_:p)
        if (p.taken!=t or row["path"][t]!=letter or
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
    if paths[base]["trace"]!=original["trace"] or paths[chosen]["trace"]!=revised["trace"]:
        raise ValueError("factual continuation drift")
    return dict(group=g["id"],arm=arm,first=t,family=g["family"],condition=r,
                regime="transfer" if g["transfer"] else r,prior_won=prior["win"],
                repeat_at=prior["first"],prefix=prefix.pop(),proposed=base,chosen=chosen,paths=paths)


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


def analyze(name,root,out):
    if not on_power():
        raise RuntimeError("connect mains power")
    cfg,groups=plan(name)
    folder=root/"runs"/name
    report=read(root/(name+".json"))
    if report["seal"]!=sha(folder/"seal.json") or read(folder/"plan.json")!=cfg:
        raise ValueError("changed comparison")
    rows=[]
    for g,item in zip(groups,records(folder),strict=True):
        for condition,arms in item["results"].items():
            for arm in ("CX","MX"):
                if arms[arm]["reason"]=="cycle":
                    if not on_power():
                        raise RuntimeError("AC disconnected")
                    rows.append(branch(g,item,condition,arm))
    totals={}
    for key in ("structured","transfer","healthy","persistent","random","scene","missing"):
        totals[key]={}
        for arm in ("CX","MX"):
            events=[v for v in rows if v["arm"]==arm and v["regime"]==key]
            eligible=report["reach"][key][arm[0]]
            calc=stats(events,eligible["n"])
            if (calc["first"]!=eligible["cycle_first"]["n"] or
                    calc["net_fixed"]!=eligible["cycle_first"]["rescues"]-eligible["cycle_first"]["losses"] or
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
    a=p.parse_args()
    analyze(a.panel,a.root,a.out)
