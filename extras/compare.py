"""Report an exploratory train/development-only ablation after the lock."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import gzip
import json
import numpy as np

from bench.files import ROOT, save, sha, canonical, digest, on_power
from bench.shards import records
from bench.agent_run import run
from bench.cohort import load
from bench.layout import restore
from bench.learn import SEEDS
from .counters import controls, symbol, accumulator, value, CounterNavigator, SIZE
from parallax.worlds import Timeline


def data(split):
    if split not in ("train","development"):
        raise ValueError("secondary analysis is restricted to development data")
    truth = "labels" if split=="train" else "choices"
    with gzip.open(ROOT/f"configs/{truth}.jsonl.gz") as stream:
        expected = {(a["id"],a["regime"]):a for a in map(json.loads,stream)}
    folder = ROOT/"reports/runs"/split
    groups = load(split)
    for item in records(folder):
        g = groups[item["id"]]
        for r,arms in item["results"].items():
            if r=="missing":
                continue
            original, fixed = arms["C0"], arms["C1.4"]
            index = fixed["first"]
            seq = []
            if index>=0:
                evidence = expected.pop((g["id"],r))
                d = item["donor"]
                tl = Timeline(g,r,restore(g))
                replay, frames, _ = run(tl,d,"C1",4,trace=True)
                if replay!=fixed or evidence["paths"][:2]!=[original["trace"],fixed["trace"]]:
                    raise ValueError("development source mismatch")
                packet = int.from_bytes(bytes.fromhex(d["packet"]),"little")
                for f in frames[index-3:index+1]:
                    seq.append(symbol(bytes.fromhex(f["state"])[8],f["active"],f["local"],f["donor"],
                                      f["proposal"],f["shadow"],packet))
                if [x>>3 for x in seq]!=[0,1,1,1]:
                    raise ValueError("not the first opportunity")
            elif original["trace"]!=fixed["trace"]:
                raise ValueError("nontrigger drift")
            yield g, r, item["donor"], seq, (original,fixed)
    if expected:
        raise ValueError("missing prefixes")


def fit(train,seed,shuffled):
    clusters = defaultdict(list)
    for i, (cluster,seq,label) in enumerate(train):
        clusters[cluster].append(i)
    keys = sorted(clusters)
    rng = np.random.default_rng(seed)
    ids = [i for k in rng.integers(len(keys),size=len(keys)) for i in clusters[keys[k]]]
    labels = [label for cluster,seq,label in train]
    if shuffled:
        rng.shuffle(labels)
    n,gain = [0]*16,[0]*16
    for i in ids:
        for x in train[i][1]:
            n[x] += 1
            gain[x] += labels[i]
    step = [max(-3,min(3,round(4*s/(v+2)))) for s,v in zip(gain,n)]
    return accumulator(step)


def evaluate(out, *, prefixes_only=False):
    """The small mode evaluates tables on 133 prefixes against sealed continuations."""
    if not prefixes_only and not on_power():
        raise RuntimeError("AC required")
    train = [(g["cluster"], seq, b["win"]-a["win"]) for g,r,d,seq,(a,b) in data("train") if seq]
    tables = controls()
    for seed in SEEDS:
        tables["fit"+str(seed)] = fit(train,seed,False)
        tables["shuffle"+str(seed)] = fit(train,seed,True)
    stats = defaultdict(lambda:defaultdict(Counter))
    tests, rows = 0, []
    for g,r,d,seq,opts in data("development"):
        if seq and not prefixes_only:
            if not on_power():
                raise RuntimeError("AC required")
            tl = Timeline(g,r,restore(g))
        decisions = {}
        for name,table in tables.items():
            k = value(table,seq) if seq else 0
            selected = opts[k]
            if seq and not prefixes_only:
                result = run(tl,d,"C1",4,factory=lambda *_:CounterNavigator(table))
                if result["trace"]!=selected["trace"] or result["cost"]!=k:
                    raise ValueError((name,g["id"],r,"selector mismatch"))
                tests += 1
            if seq:
                decisions[name] = k
            delta = selected["win"]-opts[0]["win"]
            stats[name][r].update(n=1,won=selected["win"],fired=k,
                                  rescued=int(delta>0),lost=int(delta<0))
        if seq:
            rows.append(dict(group=g["id"],regime=r,prefix=seq,decisions=decisions))
    if (len(train),len(rows),tests)!=(62,71,0 if prefixes_only else 71*len(tables)):
        raise ValueError("incomplete evaluation")
    payload = save(out/"confidence-choices.jsonl.gz",gzip.compress(
        b"".join(canonical(x)+b"\n" for x in rows),mtime=0))
    code = {k:sha(ROOT/"extras"/k) for k in ("counters.py","compare.py","DESIGN.md")}
    report = dict(training=len(train),training_clusters=len({s[0] for s in train}),seeds=list(SEEDS),
                  scope="prefixes" if prefixes_only else "closed_loop",
                  development=len(rows),replayed=tests,post_lock=True,eligible=False,
                  splits=["train","development"],extra_state=1,payload_per_rule=SIZE,
                  source=code,choices=sha(payload),training_sha256=digest(canonical(train)),
                  tables={k:v.hex() for k,v in tables.items()},results=stats)
    save(out/("confidence-prefixes.json" if prefixes_only else "confidence.json"),report)
    print("Checked",tests,"triggered trajectories")
    for name,regimes in stats.items():
        print(name,regimes["structured"]["won"],regimes["structured"]["fired"])


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out",type=Path,default=ROOT/".work/extras")
    p.add_argument("--prefixes-only",action="store_true",help="skip controller replays for individual tables")
    args = p.parse_args()
    evaluate(args.out,prefixes_only=args.prefixes_only)
