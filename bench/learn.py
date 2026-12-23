"""Fit optional selectors on reachable TRAIN prefixes. No test file is read."""
from collections import defaultdict,Counter
from functools import lru_cache
from pathlib import Path
import argparse
import numpy as np
from .files import ROOT, read, save, sha, digest, canonical
from .shards import records
from .cohort import load
from .layout import restore
from .agent_run import run
from .development import CONTROLS, select
from parallax.worlds import Timeline

SEEDS = (41,67,103,137,211)


def dataset(name,h,folder):
    from src.optional.confidence import features
    if name not in ("train","development"):
        raise ValueError("development data only")
    gs = load(name)
    for item in records(folder/name):
        g = gs[item["id"]]
        for r,arms in item["results"].items():
            if r == "missing":
                continue
            options = [arms["C0"],arms[f"C1.{h}"],arms[f"C2.{h}"]]
            row = options[1]
            t = row["first"]
            d = item["donor"]
            x = None
            if t>=0:
                base = restore(g)
                actual,frames,_ = run(Timeline(g,r,base),d,"C1",h,trace=True)
                if actual!=row or len({o["path"][:t] for o in options}) != 1 or options[2]["first"]!=t:
                    raise ValueError("continuations do not share a prefix")
                f = frames[t]
                x = features(bytes.fromhex(f["obs"]),int.from_bytes(bytes.fromhex(d["packet"]),"little"),
                             t,f["proposal"],f["shadow"],f["active"],f["local"],f["donor"],
                             f["axes"],f["probe"])
            yield dict(id=g["id"],cluster=g["cluster"],regime=r,t=t,features=x,
                       wins=[a["win"] for a in options],paths=[a["trace"] for a in options])


def fit(samples,seed,shuffle=False):
    clusters = defaultdict(list)
    for i,s in enumerate(samples):
        clusters[s["cluster"]].append(i)
    keys = sorted(clusters)
    rng = np.random.default_rng(seed)
    rows = [i for c in rng.integers(len(keys),size=len(keys)) for i in clusters[keys[c]]]
    x = np.array([s["features"] for s in samples],np.float64)
    win = np.array([s["wins"] for s in samples],np.float64)
    y = win[:,1:]-win[:,0:1]
    if shuffle:
        rng.shuffle(y)
    a,b = x[rows],y[rows]
    coef = np.linalg.solve(a.T@a+2*np.eye(a.shape[1]),a.T@b)
    return np.clip(np.rint(coef.T*64),-127,127).astype(np.int8).tobytes()


@lru_cache
def locked_payload():
    return bytes.fromhex(read(ROOT/"configs/selector.json")["ensemble"])


def learned_factory(name,h):
    from src.optional.confidence import Selector
    return Selector(h,locked_payload())


def experiment(folder,out):
    from src.optional.confidence import choose, Selector, DIM
    h = select(folder/"development")["threshold"]
    train = [s for s in dataset("train",h,folder) if s["t"]>=0]
    validation = list(dataset("development",h,folder))
    fits = {str(seed):fit(train,seed) for seed in SEEDS}
    placebo = {str(seed):fit(train,seed,True) for seed in SEEDS}
    ensemble = b"".join(fits.values())
    control = b"".join(placebo.values())
    models = {**fits, **{"shuffle"+s:v for s,v in placebo.items()},
              "C3":ensemble,"shuffled":control,"zero":bytes(len(ensemble))}
    if len(ensemble)>512 or not train:
        raise RuntimeError("invalid fit")
    stats = defaultdict(lambda:defaultdict(Counter))
    examples = []
    for s in validation:
        x = s["features"]
        choices = dict(C0=0,C1=1,C2=2,agreement=1 if x and x[2] else 0,
                       trust=1 if x and (not x[1] or x[8] or x[9]) else 0)
        choices.update({name:choose(x,w) if x else 0 for name,w in models.items()})
        if x:
            examples.append({**s,"choices":choices})
        for method,k in choices.items():
            if not x:
                k = 0
            stats[method][s["regime"]].update(n=1,wins=s["wins"][k],fired=int(k>0),
                                              fallback=int(k==1),left=int(k==2))
    def delta(other,r):
        a = stats["C3"][r]
        return 100*(a["wins"]-stats[other][r]["wins"])/a["n"]
    checks = {m:delta(m,"structured")>=1 for m in ("C1","C2")}
    checks.update({m:delta(m,"structured")>0 for m in ("shuffled","agreement","trust")})
    checks.update({r:delta("C1",r)>=-1 for r in CONTROLS})
    # Replay the exported controller on every triggered development trajectory.
    gs = load("development")
    donors = {a["id"]:a["donor"] for a in records(folder/"development")}
    for s in examples:
        g = gs[s["id"]]
        actual = run(Timeline(g,s["regime"],restore(g)),donors[g["id"]],"C3",h,
                     factory=lambda name,h: Selector(h,ensemble))
        if actual["trace"]!=s["paths"][s["choices"]["C3"]]:
            raise ValueError("exported decisions differ")
    info = dict(seeds=SEEDS,threshold=h,eligible=all(checks.values()),checks=checks,dim=DIM,
                ensemble=ensemble.hex(),shuffled=control.hex(),bytes=len(ensemble),
                training_triggers=len(train),training_clusters=len({s["cluster"] for s in train}),
                validation_triggers=len(examples),validation=stats,train_seal=sha(folder/"train/seal.json"),
                validation_seal=sha(folder/"development/seal.json"))
    save(out/"selector.json",info)
    import gzip
    for name,rows in (("labels",train),("choices",examples)):
        save(out/(name+".jsonl.gz"),gzip.compress(b"".join(canonical(s)+b"\n" for s in rows),mtime=0))
    print("Triggers",len(train),len(examples),"payload",len(ensemble),"gates",checks)
    for m in stats:
        print(m,stats[m]["structured"]["wins"])


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--runs",type=Path,default=ROOT/"reports/runs")
    p.add_argument("--out",type=Path,default=ROOT/".work/selector")
    a = p.parse_args()
    experiment(a.runs,a.out)
