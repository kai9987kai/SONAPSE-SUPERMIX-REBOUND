"""Write-once assignment shards for development and locked arms and a separate full deployment replay."""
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
from .basis import dependencies, implementations, labels, choice
from cycle.runner import replay_item, finish_replay

LOCK=CONFIG/"freeze.json"


def plan(name):
    import numpy
    if sys.version_info[:2]!=(3,12) or numpy.__version__!="2.3.5":
        raise RuntimeError("use Python 3.12 + NumPy 2.3.5")
    if any(os.getenv(k)!="1" for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS")):
        raise RuntimeError("set BLAS and OMP to one thread")
    if name in LOCKED:
        from .lock import verify
        base=verify()
    else:
        base=dependencies()
    groups=load(name)
    width=STUDY["width"]
    n=len(groups)
    cfg=dict(schema=STUDY["schema"],name=name,threshold=4,arms=labels(name),width=width,
             choice=choice() if name in LOCKED else None,
             groups=n,shards=(n+width-1)//width,design=sha(CONFIG.parent/"design.json"),
             split=sha(CONFIG/f"{name}.jsonl.gz"),lock=sha(LOCK) if name in LOCKED else None,
             original=STUDY["parent_lock"],imported=digest(canonical(base["upstream"])),
             sources=implementations())
    return cfg,groups


def check_power(name,dest):
    if not on_power():
        raise RuntimeError("AC disconnected, resume with the same command")
    if shutil.disk_usage(dest).free<1_000_000_000:
        raise OSError("allow 1 GB disk reserve")


def worker(task):
    folder,cfg,i,groups,replay,seal_hash=task
    from .trial import evaluate, TELEMETRY
    observed=[k for k in cfg['arms'] if k[:2] in TELEMETRY]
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
                    armed+=len(observed)
                    decisions+=sum(arms[k]["steps"] for k in observed)
                    turns+=sum(arms[k]["cost"] for k in observed)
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
                 len(capture)!=8*armed+97*decisions):
                raise ValueError("changed deployment or event encoding")
            data=save(out/f"{i:05d}.gz",gzip.compress(bytes(capture),compresslevel=1,mtime=0))
            save(out/f"{i:05d}.json",dict(**stats,seal=seal_hash,stream=digest(capture),packed=sha(data),
                                      seconds=time.perf_counter()-start,system=system()))
        return "replayed" if replay is not None else "completed"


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
