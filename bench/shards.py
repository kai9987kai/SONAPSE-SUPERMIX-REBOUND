"""Resumable bounded CPU runs. Output rows omit all timing and machine metadata."""
import argparse
import concurrent.futures
from contextlib import contextmanager
import gzip
import json
import os
from pathlib import Path
import shutil
import sys
import time

from .files import ROOT, canonical, digest, on_power, read, save, sha, system, utc
from .setup import check, REF

WIDTH = 32
OPEN = ("smoke","train","development")
LOCKED = ("confirm","repeat")
GRID = (2,3,4,6)
COMMON = ("M0","C0","C1","M1","C2")


def sources():
    paths = [ROOT/"requirements.txt",ROOT/"configs/design.json",ROOT/"DEVELOPMENT.md"]
    paths.extend(ROOT/p for p in ("bench/shards.py","bench/setup.py","bench/files.py",
                 "bench/agent_run.py","bench/layout.py","bench/cohort.py","bench/__init__.py"))
    paths.extend((ROOT/"src").glob("*.py"))
    return {f.relative_to(ROOT).as_posix(): sha(f) for f in sorted(paths)}


def plan(name, path=None):
    from .cohort import load
    import numpy
    if sys.version_info[:2] != (3,12) or numpy.__version__!="2.3.5":
        raise RuntimeError("use Python 3.12 + numpy 2.3.5")
    if os.environ.get("OPENBLAS_NUM_THREADS")!="1" or os.environ.get("OMP_NUM_THREADS")!="1":
        raise RuntimeError("set OPENBLAS_NUM_THREADS and OMP_NUM_THREADS to 1")
    upstream = check()
    groups = load(name)
    split = sha(ROOT/f"configs/{name}.jsonl.gz")
    n = len(groups)
    threshold = 3
    lock = None
    arms = list(COMMON)
    if name in ("development","train"):
        arms = ["M0","C0"] + [f"{m}.{h}" for h in GRID for m in COMMON[2:]]
    if name in LOCKED:
        from .freeze import verify
        cfg = verify()
        arms = cfg["arms"]
        threshold = cfg["threshold"]
        lock = sha(ROOT/"configs/freeze.json")
    config = dict(schema="rb-1", release=REF, imported=digest(canonical(upstream)),
                  name=name, split=split, groups=n, width=WIDTH, arms=arms, threshold=threshold,
                  shards=(n+WIDTH-1)//WIDTH, sources=sources(), lock=lock)
    if path is not None:
        save(path/"plan.json",config)
    return config,groups


def evaluate(g, config):
    from .agent_run import run
    from .layout import restore, regimes
    from parallax.runner import deploy
    from parallax.worlds import Timeline
    w = restore(g)
    donor = deploy(g)
    results = {}
    for r in regimes(g):
        tl = Timeline(g,r,w)
        arms = {}
        for label in config["arms"]:
            name,_,suffix = label.partition(".")
            h = int(suffix) if suffix else config["threshold"]
            if name=="C3":
                from .learn import learned_factory
                arms[label] = run(tl, donor, name, h, factory=learned_factory)
            else:
                arms[label] = run(tl, donor, name, h)
        for label,row in arms.items():
            if label.startswith("C1") and row["first"] != arms["C2"+label[2:]]["first"]:
                raise ValueError("timing drift")
            if label[1] != "0" and not row["cost"] and row["trace"] != arms[label[0]+"0"]["trace"]:
                raise ValueError("no-change drift")
        results[r] = arms
    return dict(id=g["id"], donor=donor, walls=["".join("#" if x else "." for x in line) for line in w.walls],
                start=w.start, resources=sorted(w.res0), results=results)


@contextmanager
def lease(path):
    """A local OS file lock is released on process death, even with a stale .lock file."""
    with path.open("a+b") as f:
        if os.name=="nt":
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl
            fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield


def validate(out,cfg,i):
    mark = out/f"{i:05}.ok"
    data = out/f"{i:05}.jsonl.gz"
    record = read(mark)
    lo = i*cfg["width"]
    hi = min(lo+cfg["width"],cfg["groups"])
    if (record["plan"]!=digest(canonical(cfg)) or record["index"]!=i
            or record["range"]!=[lo,hi] or record["sha256"]!=sha(data)):
        raise ValueError(f"corrupt shard {i}")
    lines = gzip.decompress(data.read_bytes()).splitlines()
    if [json.loads(x)["id"] for x in lines]!=list(range(lo,hi)):
        raise ValueError("invalid group order")
    return record


def worker(item):
    out,cfg,i,groups = item
    if (out/f"{i:05}.ok").exists():
        validate(out,cfg,i)
        return "verified"
    if not on_power() and cfg["name"]!="smoke":
        raise RuntimeError("AC disconnected, resume after reconnecting")
    if shutil.disk_usage(out).free < 400_000_000:
        raise OSError("400 MB disk reserve")
    with lease(out/f"{i:05}.lock"):
        if (out/f"{i:05}.ok").exists():
            validate(out,cfg,i)
            return "verified"
        if sources()!=cfg["sources"]:
            raise RuntimeError("implementation changed while running")
        start = time.perf_counter()
        rows = []
        for g in groups:
            try:
                rows.append(canonical(evaluate(g,cfg)))
            except Exception as exc:
                save(out/f"invalid-{i}-{g['id']}-{time.time_ns()}.json",
                     dict(group=g["id"], index=i, error=str(exc), utc=utc()))
                raise
        content = b"\n".join(rows)+b"\n"
        data = gzip.compress(content,compresslevel=5,mtime=0)
        file = save(out/f"{i:05}.jsonl.gz",data)
        save(out/f"{i:05}.ok",dict(plan=digest(canonical(cfg)),index=i,
             range=[groups[0]["id"],groups[-1]["id"]+1],sha256=sha(file),logical=digest(content),
             seconds=time.perf_counter()-start,system=system()))
        validate(out,cfg,i)
    return "completed"


def seal(out,cfg):
    if read(out/"plan.json")!=cfg:
        raise ValueError("wrong plan")
    if list(out.glob("invalid-*.json")):
        raise ValueError("invalid recorded, no result may be sealed")
    for suffix in (".ok",".jsonl.gz"):
        if {p.name for p in out.glob("*"+suffix)} != {f"{i:05}{suffix}" for i in range(cfg["shards"])}:
            raise ValueError("missing or extra shards")
    hashes = []
    for i in range(cfg["shards"]):
        validate(out,cfg,i)
        hashes.append(sha(out/f"{i:05}.ok"))
    save(out/"seal.json",dict(plan=sha(out/"plan.json"),markers=hashes))
    print("sealed",cfg["name"],len(hashes),sha(out/"seal.json"))


def records(out):
    seal_data = read(out/"seal.json")
    if sha(out/"plan.json") != seal_data["plan"]:
        raise ValueError("plan drift")
    cfg = read(out/"plan.json")
    if len(seal_data["markers"])!=cfg["shards"]:
        raise ValueError("missing shard")
    for i,h in enumerate(seal_data["markers"]):
        if sha(out/f"{i:05}.ok")!=h:
            raise ValueError("seal drift")
        validate(out,cfg,i)
        with gzip.open(out/f"{i:05}.jsonl.gz") as f:
            for line in f:
                yield json.loads(line)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("name",choices=OPEN+LOCKED)
    parser.add_argument("--root",type=Path,default=ROOT/".work/runs")
    parser.add_argument("--workers",type=int,choices=range(1,5),default=1)
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--full",action="store_true")
    scope.add_argument("--range",type=int,nargs=2,metavar=("START","STOP"))
    scope.add_argument("--seal",action="store_true")
    args = parser.parse_args()
    out = args.root/args.name
    cfg,gs = plan(args.name,out)
    if args.seal:
        return seal(out,cfg)
    begin,end = args.range or (0,cfg["shards"])
    if not 0<=begin<end<=cfg["shards"]:
        parser.error(f"range must be within 0..{cfg['shards']} exclusive")
    tasks = [(out,cfg,i,gs[i*WIDTH:(i+1)*WIDTH]) for i in range(begin,end)]
    print(utc(),args.name,begin,end, "workers",args.workers,flush=True)
    start = time.perf_counter()
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as pool:
        for k,status in enumerate(pool.map(worker,tasks),1):
            if k%8==0 or k==len(tasks):
                print(utc(),k,len(tasks),status,round(time.perf_counter()-start,2),flush=True)
    if args.full:
        seal(out,cfg)


if __name__=="__main__":
    main()
