"""Deterministic outcome-free allocation using versioned wall inventories.

Checkpoints cover the historical index, then 128 groups per block. Each cached
block is tied to its parent, the generator code and the device allocation.
"""
import argparse
import gzip
import json
from pathlib import Path
import random
import numpy as np
from bench.cohort import (Layouts, SIZES, NAMES, past, source_walls, wall_bits,
                          load as previous_groups)
from bench.layout import restore as previous_board
from bench.files import save, sha, digest, canonical, read, ROOT, on_power
from bench.freeze import verify
from parallax.worlds import generate, source_hash, target_hash, stream, event
from apex.world import Random32
from .boards import board
from .common import HERE, CACHE, CONFIG, SPECS, STUDY

BLOCK=128


def ac():
    if not on_power():
        raise RuntimeError("Connect mains power, then repeat this command")


def entry(z):
    return [*map(int,z.shape),wall_bits(z)]


def expand(record):
    h,w,mask = record
    raw = mask.to_bytes((h*w+7)//8,"little")
    return np.unpackbits(np.frombuffer(raw,np.uint8),bitorder="little")[:h*w].reshape(h,w).astype(bool)


def retire():
    # No outcomes or controllers. Verify both PICO and APEX identities.
    for i,z in enumerate(past()):
        if i%512==0:
            ac()
        yield entry(z)
    for panel in NAMES:
        for g in previous_groups(panel):
            if g["id"]%256==0:
                ac()
            donor = generate(g["source"])
            if source_hash(donor)!=g["source_hash"]:
                raise ValueError("previous donor drift")
            yield entry(source_walls(donor))
            yield entry(previous_board(g).walls)


def history(cache):
    path=cache/"history.json.gz"
    if not path.exists():
        ac()
        old=sorted(set(map(tuple,retire())))
        if len(old)!=62480:
            raise ValueError("changed retirement inventory")
        save(path,gzip.compress(canonical(old),mtime=0))
    raw=gzip.decompress(path.read_bytes())
    old=json.loads(raw)
    if len(old)!=62480:
        raise ValueError("incomplete history")
    return old,digest(raw)


def schedule(name, devices):
    spec=SPECS[name]
    items=[]
    for family,serial,a,b in devices["panels"][name]:
        structured=family in ("row","column")
        reps=spec["repeats"] if structured else 1
        for n in range(reps+int(structured and bool(spec["transfer"]))):
            items.append((family,serial,n,a,b,n==reps))
    items.extend(("healthy",i,0,0,0,False) for i in range(spec["healthy"]))
    random.Random(stream(spec["seed"],"cycle-v1/order")).shuffle(items)
    return items


def shapes(name):
    return [s for i,s in enumerate(SIZES) if i%len(SPECS)==list(SPECS).index(name)]


def group(name, i, args, layouts, sizes):
    spec=SPECS[name]
    family,serial,n,a,b,transfer=args
    grid=spec["transfer"] if transfer else spec["topology"]
    seed=spec["seed"]
    for attempt in range(1024):
        src=1+stream(seed,"cycle-v1/sender",[i,attempt])%4294967295
        # Match the first two draws of the pinned generator before constructing a map.
        rng=Random32(src)
        size=tuple(sorted((9+rng.draw(5),9+rng.draw(6))))
        if size not in sizes:
            continue
        l=generate(src)
        z=source_walls(l)
        if tuple(sorted(z.shape))!=size:
            raise ValueError("sender shape drift")
        if not layouts.collision(z):
            layouts.add(z)
            break
    else:
        raise ValueError("sender pool")
    for attempt in range(1024):
        tgt=stream(seed,"cycle-v1/receiver",[i,attempt])%4294967296
        w=board(tgt,grid)
        if not layouts.collision(w.walls):
            layouts.add(w.walls)
            break
    else:
        raise ValueError("receiver pool")
    ev=stream(seed,"cycle-v1/event",i)
    g=dict(id=i,split=name,family=family,cluster=f"cycle/{name}/{family}/{serial}",repeat=n,
           topology=grid,transfer=transfer,mask=a,other=b,source=src,target=tgt,event=ev,
           source_hash=source_hash(l),native_source=l.digest,target_hash=target_hash(w,grid),
           native_target=w.fingerprint(),door=event(w,ev),stress=family=="ordinary" and serial%8==0)
    return g,[entry(z),entry(w.walls)]


def generate_all(out,cache):
    ac()
    lock=verify()
    if lock["commitment"]!=STUDY["parent_lock"]:
        raise RuntimeError("wrong RC1")
    devices=read(CONFIG/"devices.json")
    if digest(canonical(devices["panels"]))!=devices["identity"]:
        raise ValueError("device inventory")
    identity=digest(canonical([lock["commitment"],devices["identity"],STUDY,
                  *[sha(HERE/p) for p in ("boards.py","population.py","devices.py","common.py")]]))
    cache=cache/identity
    old,signature=history(cache)
    index=Layouts()
    for row in old:
        index.add(expand(row))
    meta=dict(generation=identity,devices=devices["identity"],historical_layouts=len(index.keys),
              historical_sha256=signature,panels={})
    print("Excluded",len(index.keys),"earlier wall layouts",flush=True)
    for name in SPECS:
        schedule_rows=schedule(name,devices)
        sizes=shapes(name)
        rows=[]
        for start in range(0,len(schedule_rows),BLOCK):
            ac()
            if start%1024==0:
                print(name,start,len(schedule_rows),flush=True)
            path=cache/name/f"{start:05d}.json.gz"
            if path.exists():
                batch=json.loads(gzip.decompress(path.read_bytes()))
                if batch["parent"]!=identity or digest(canonical(batch["rows"]))!=batch["digest"]:
                    raise ValueError("population cache drift")
                for g,images in batch["rows"]:
                    if g["id"]!=len(rows) or g["split"]!=name:
                        raise ValueError("wrong cached identity")
                    for record in images:
                        index.add(expand(record))
                    rows.append(g)
                index.reject+=batch["rejects"]
            else:
                before=index.reject
                current=[group(name,i,schedule_rows[i],index,sizes)
                         for i in range(start,min(start+BLOCK,len(schedule_rows)))]
                batch=dict(parent=identity,rows=current,digest=digest(canonical(current)),
                           rejects=index.reject-before)
                save(path,gzip.compress(canonical(batch),compresslevel=3,mtime=0))
                rows.extend(g for g,_ in current)
        if len(rows)!=len(schedule_rows):
            raise ValueError("allocation count")
        raw=b"".join(canonical(g)+b"\n" for g in rows)
        roster=save(out/f"{name}.jsonl.gz",gzip.compress(raw,compresslevel=6,mtime=0))
        meta["panels"][name]=dict(groups=len(rows),logical=digest(raw),sha256=sha(roster),shapes=sizes)
    meta.update(total_layouts=len(index.keys),rejected_near=index.reject)
    if len(index.keys)!=len(old)+2*sum(x["groups"] for x in meta["panels"].values()):
        raise ValueError("repeated map")
    save(out/"splits.json",meta)
    print("Allocated",meta["total_layouts"]-len(old),"new layouts",flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,default=CONFIG)
    p.add_argument("--cache",type=Path,default=CACHE/"allocation")
    a=p.parse_args()
    generate_all(a.out,a.cache)
