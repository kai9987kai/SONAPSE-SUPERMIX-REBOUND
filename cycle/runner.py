"""Write-once assignment shards for nine arms and a separate full deployment replay."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import gzip
import os
from pathlib import Path
import shutil
import sys
import time
from bench.files import read, save, sha, canonical, digest, on_power, system, utc
from bench.shards import validate, seal, lease
from .common import STUDY, SPECS, CONFIG, LOCKED, CACHE, load
from .lock import verify, dependencies, implementations, LOCK


def plan(name):
    import numpy
    if sys.version_info[:2]!=(3,12) or numpy.__version__!="2.3.5":
        raise RuntimeError("use Python 3.12 + NumPy 2.3.5")
    if any(os.getenv(k)!="1" for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS")):
        raise RuntimeError("set BLAS and OMP to one thread")
    base=verify() if name in LOCKED else dependencies()
    groups=load(name)
    width=STUDY["width"]
    n=len(groups)
    cfg=dict(schema=STUDY["schema"],name=name,threshold=4,arms=STUDY["arms"],width=width,
             groups=n,shards=(n+width-1)//width,design=sha(CONFIG.parent/"design.json"),
             split=sha(CONFIG/f"{name}.jsonl.gz"),lock=sha(LOCK) if name in LOCKED else None,
             original=STUDY["parent_lock"],imported=digest(canonical(base["upstream"])),
             sources=implementations())
    return cfg,groups


def check_power(name,dest):
    if name in LOCKED and not on_power():
        raise RuntimeError("AC disconnected, resume with the same command")
    if shutil.disk_usage(dest).free<600_000_000:
        raise OSError("allow 600 MB disk reserve")


def replay_item(path,cfg,i,cache,seal_hash):
    expected=validate(path,cfg,i)
    marker=cache/f"{i:05d}.json"
    if not marker.exists():
        return None
    m=read(marker)
    if (m["seal"]!=seal_hash or m["index"]!=i or m["logical"]!=expected["logical"] or
            m["packed"]!=sha(cache/f"{i:05d}.gz")):
        raise ValueError("replay checkpoint does not match")
    return m


def worker(task):
    folder,cfg,i,groups,replay,seal_hash=task
    from .trial import evaluate, NEW
    out=folder if replay is None else replay
    with lease(out/f"{i:05d}.lock"):
        if replay is None and (folder/f"{i:05d}.ok").exists():
            validate(folder,cfg,i)
            return "verified"
        if replay is not None and replay_item(folder,cfg,i,out,seal_hash):
            return "rechecked"
        check_power(cfg["name"],out)
        if implementations()!=cfg["sources"]:
            raise ValueError("worker sources changed")
        start=time.perf_counter()
        capture=None if replay is None else bytearray()
        rows=[]
        episodes=ticks=armed=decisions=turns=0
        for g in groups:
            try:
                result=evaluate(g,cfg,capture)
                for arms in result["results"].values():
                    episodes+=len(arms)
                    ticks+=sum(v["steps"] for v in arms.values())
                    armed+=len(NEW)
                    decisions+=sum(arms[k]["steps"] for k in NEW)
                    turns+=sum(arms[k]["cost"] for k in NEW)
                rows.append(canonical(result))
            except Exception as e:
                save(out/f"invalid-{i}-{g['id']}-{time.time_ns()}.json",
                     dict(id=g["id"],index=i,utc=utc(),error=str(e)))
                raise
        raw=b"\n".join(rows)+b"\n"
        stats=dict(index=i,logical=digest(raw),episodes=episodes,ticks=ticks,
                   new_episodes=armed,new_ticks=decisions,new_turns=turns)
        if replay is None:
            data=save(folder/f"{i:05d}.jsonl.gz",gzip.compress(raw,compresslevel=5,mtime=0))
            save(folder/f"{i:05d}.ok",dict(**stats,plan=digest(canonical(cfg)),sha256=sha(data),
                 range=[groups[0]["id"],groups[-1]["id"]+1],seconds=time.perf_counter()-start,system=system()))
            validate(folder,cfg,i)
        else:
            reference=validate(folder,cfg,i)
            if (any(reference[k]!=v for k,v in stats.items()) or
                 raw!=gzip.decompress((folder/f"{i:05d}.jsonl.gz").read_bytes()) or
                 len(capture)!=8*armed+84*decisions):
                raise ValueError("changed deployment or event encoding")
            data=save(out/f"{i:05d}.gz",gzip.compress(bytes(capture),compresslevel=1,mtime=0))
            save(out/f"{i:05d}.json",dict(**stats,seal=seal_hash,stream=digest(capture),packed=sha(data),
                                      seconds=time.perf_counter()-start,system=system()))
        return "replayed" if replay is not None else "completed"


def finish_replay(path,cfg,cache,seal_hash,report):
    if sha(path/"seal.json")!=seal_hash or list(cache.glob("invalid-*.json")):
        raise ValueError("invalid replay or different seal")
    marks=[replay_item(path,cfg,i,cache,seal_hash) for i in range(cfg["shards"])]
    if not all(marks):
        raise ValueError("incomplete replay")
    sums={k:sum(m[k] for m in marks) for k in ("episodes","ticks","new_episodes","new_ticks","new_turns")}
    save(report,dict(**sums,seal=seal_hash,blocks=len(marks),groups=cfg["groups"],
         rows=digest(canonical([m["logical"] for m in marks])),
         stream=digest(canonical([m["stream"] for m in marks])),
         max_worker_bytes=max(m["system"]["peak_bytes"] for m in marks),
         summed_shard_seconds=sum(m["seconds"] for m in marks),complete=True))
    print("Exact replay",cfg["name"],sums,flush=True)


def run(args):
    cfg,groups=plan(args.panel)
    folder=args.root/args.panel
    cache=seal_hash=None
    if args.replay:
        if read(folder/"plan.json")!=cfg:
            raise ValueError("different frozen plan")
        seal(folder,cfg)
        seal_hash=sha(folder/"seal.json")
        cache=args.cache/args.panel/seal_hash
        cache.mkdir(parents=True,exist_ok=True)
    else:
        save(folder/"plan.json",cfg)
    if args.seal:
        return seal(folder,cfg)
    low,high=args.range or (0,cfg["shards"])
    if not 0<=low<high<=cfg["shards"]:
        raise ValueError("invalid half-open shard interval")
    width=cfg["width"]
    tasks=[(folder,cfg,i,groups[i*width:(i+1)*width],cache,seal_hash) for i in range(low,high)]
    print(utc(),args.panel,low,high,"workers",args.workers,"locked",bool(cfg["lock"]),flush=True)
    start=time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for i,status in enumerate(pool.map(worker,tasks),1):
            if i==1 or i%16==0 or i==len(tasks):
                print(utc(),args.panel,i,len(tasks),status,round(time.perf_counter()-start,2),flush=True)
    if args.full:
        if args.replay:
            finish_replay(folder,cfg,cache,seal_hash,args.replay)
        else:
            seal(folder,cfg)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("panel",choices=SPECS)
    parser.add_argument("--workers",type=int,choices=range(1,5),default=1)
    parser.add_argument("--root",type=Path,default=CACHE/"runs")
    parser.add_argument("--cache",type=Path,default=CACHE/"replay")
    parser.add_argument("--replay",type=Path,help="read the sealed run, rerun and write a new report")
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--full",action="store_true")
    mode.add_argument("--range",type=int,nargs=2,metavar=("START","END"))
    mode.add_argument("--seal",action="store_true")
    run(parser.parse_args())
