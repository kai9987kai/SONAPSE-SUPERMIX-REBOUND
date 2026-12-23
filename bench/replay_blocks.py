"""Resumable wrapper for the frozen complete replay, with unchanged comparisons."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from .files import ROOT, canonical, digest, read, save, sha, utc, on_power
from .replay import replay
from .shards import plan, records, LOCKED


def validate(args):
    file, key, cfg, bundle = args
    hashes = [digest(canonical(item)) for g,item in bundle]
    count = sum(len(arms) for g,item in bundle for arms in item["results"].values())
    expected = dict(key=key, rows=hashes, episodes=count)
    if file.exists():
        if read(file) != expected:
            raise ValueError("inconsistent replay checkpoint")
        return expected
    seen = [replay((cfg,g,item)) for g,item in bundle]
    if [h for h,n in seen]!=hashes or sum(n for h,n in seen)!=count:
        raise ValueError("replayed rows changed")
    save(file, expected)
    return expected


def tasks(folder, cfg, groups, cache):
    seal = sha(folder/"seal.json")
    index = 0
    chunk = []
    for pair in zip(groups,records(folder),strict=True):
        chunk.append(pair)
        if len(chunk)==cfg["width"] or pair[0]["id"]+1==len(groups):
            path = cache/folder.name/f"{index:05d}.json"
            key = digest(canonical([seal,cfg,index,sha(Path(__file__))]))
            yield path, key, cfg, chunk
            index += 1
            chunk = []


def check(folder, cache, workers):
    if not on_power():
        raise RuntimeError("AC required")
    cfg, groups = plan(folder.name)
    if cfg != read(folder/"plan.json"):
        raise ValueError("changed plan")
    results, episodes = [], 0
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i, part in enumerate(pool.map(validate,tasks(folder,cfg,groups,cache)),1):
            results.extend(part["rows"])
            episodes += part["episodes"]
            if i%20==0:
                print(i, "of", cfg["shards"], flush=True)
    if len(results)!=len(groups):
        raise ValueError("incomplete replay")
    return dict(panel=folder.name,seal=sha(folder/"seal.json"),groups=len(results),
                episodes=episodes,complete=True,rows_sha256=digest(canonical(results)),
                verified_at=utc(),runner="bench.replay_blocks")


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("name",choices=LOCKED)
    p.add_argument("--cache",type=Path,default=ROOT/".work/replay-blocks")
    p.add_argument("--workers",type=int,choices=range(1,5),default=2)
    p.add_argument("--out",type=Path)
    a = p.parse_args()
    data = check(ROOT/"reports/runs"/a.name,a.cache,a.workers)
    print(data)
    if a.out:
        save(a.out,data)
