"""Check sealed assignments against fresh Python deployments without replacing any rows."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from .files import ROOT, read, digest, canonical, save, on_power, sha, utc
from .shards import plan, records, evaluate


def replay(bundle):
    cfg,g,original = bundle
    if cfg["name"]!="smoke" and not on_power():
        raise RuntimeError("AC required for replay")
    new = evaluate(g,cfg)
    if canonical(new)!=canonical(original):
        raise ValueError(f"changed {cfg['name']} group {g['id']}")
    return digest(canonical(new)),sum(map(len,new["results"].values()))


def check(folder,all_rows,workers):
    cfg,groups = plan(folder.name)
    if cfg!=read(folder/"plan.json"):
        raise ValueError("changed protocol")
    examples = ((cfg,g,r) for g,r in zip(groups,records(folder),strict=True)
                if all_rows or g["id"]%cfg["width"]==0)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(replay,examples,chunksize=4))
    return dict(panel=folder.name,seal=sha(folder/"seal.json"),groups=len(results),
                episodes=sum(n for h,n in results),complete=all_rows,
                rows_sha256=digest(canonical([h for h,n in results])),verified_at=utc())


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    p.add_argument("--full",action="store_true")
    p.add_argument("--workers",type=int,choices=range(1,5),default=1)
    p.add_argument("--out",type=Path)
    a = p.parse_args()
    data = check(a.folder,a.full,a.workers)
    print(data)
    if a.out:
        save(a.out,data)
