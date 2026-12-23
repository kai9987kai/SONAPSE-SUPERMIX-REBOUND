"""Independent mask audit, with no controller, RNG, generator or NumPy imports.

A pair contains exactly ten set bits in two concatenated 25-bit fields.
Distance <=2 means sharing a nine-bit subset. Distance <=4 means sharing
an eight-bit subset. Index all smaller signatures in the identity pose and
query every joint symmetry and both pair orders.
"""
from collections import Counter
from itertools import combinations
import argparse
import csv
import gzip
import json
from pathlib import Path

from .files import ROOT, read, sha, save, digest

OLD = ROOT/".upstream/p"
PANELS = ("smoke","train","development","confirm","repeat")


def signatures(z,drop):
    bits = []
    while z:
        bit = z & -z
        bits.append(bit)
        z ^= bit
    if len(bits)!=10 or drop not in (1,2):
        raise ValueError("incorrect signature size")
    full = sum(bits)
    if drop==1:
        return [full^b for b in bits]
    return [full^a^b for a,b in combinations(bits,2)]


def positions(m):
    if not 0<m<1<<25 or m.bit_count()!=5:
        raise ValueError("incorrect fault weight")
    return [divmod(i,5) for i in range(25) if m>>i & 1]


def images(m):
    cells = positions(m)
    for flip in (False,True):
        pts = [(y,4-x if flip else x) for y,x in cells]
        for _ in range(4):
            yield sum(1<<(5*y+x) for y,x in pts)
            pts = [(4-x,y) for y,x in pts]


def history():
    root = OLD/"v1/runs"
    old = set()
    masks = set(read(root/"fixtures.json")["masks"])
    for name in ("smoke","profile","development","confirm","replication","reverse"):
        rows = (read(root/"supplement/reverse-inputs.json") if name=="reverse" else
                read(root/name/"groups.json")["groups"])
        old.update(tuple(sorted((x["mask"],x["other"]))) for x in rows if x["mask"])
    for name in ("stress","twins","evidence","bridge"):
        with (OLD/"PARALLAX"/name/"episodes.csv").open(encoding="utf-8") as f:
            for row in csv.DictReader(f):
                a = int(row.get("mask",row.get("alias_mask")))
                masks.add(a)
                if "changed" in row:
                    old.add(tuple(sorted((a,int(row["changed"])))))
    for a,b in old:
        positions(a)
        positions(b)
        masks.update((a,b))
    return old,masks-{0}


def check_family(name,row):
    a,b = row["mask"],row["other"]
    if not a and not b and row["family"]=="healthy":
        return
    coords = {divmod(i,5) for i in range(25) if (a^b)>>i & 1}
    if a==b or (2,2) in coords:
        raise ValueError("center drift")
    if row["family"]=="ordinary":
        if len(coords)!=2*(1+PANELS.index(name)):
            raise ValueError("wrong random stratum")
        return
    if row["family"]=="column":
        coords = {(x,y) for y,x in coords}
    elif row["family"]!="row":
        raise ValueError("unknown family")
    lines = {y for y,x in coords}
    if len(lines)!=2 or 2 in lines:
        raise ValueError("nonparallel edit")
    u,v = [{x for y,x in coords if y==i} for i in sorted(lines)]
    aligned = name in ("smoke","development","confirm")
    span = {"smoke":2,"train":3,"development":3,"confirm":4,"repeat":4}[name]
    if len(u)!=span or len(v)!=span or (u==v)!=aligned:
        raise ValueError("gap geometry")


def audit():
    previous,retired = history()
    old = {k for a,b in previous for k in signatures(a|(b<<25),1)}
    fresh = set()
    masks = set()
    inventory = read(ROOT/"configs/splits.json")
    if len(retired)!=inventory["retired_nonzero"]:
        raise ValueError("historical inventory differs")
    result = dict(source=sha(Path(__file__)),retired_masks=len(retired),old_pairs=len(previous),
                  masks_per_device=2,ordered_joint_poses=16,old_radius=2,new_radius=4,panels={})
    for panel in PANELS:
        ids = {}
        counts = Counter()
        file = ROOT/f"configs/{panel}.jsonl.gz"
        raw = gzip.decompress(file.read_bytes())
        meta = inventory["panels"][panel]
        if digest(raw)!=meta["logical_sha256"]:
            raise ValueError("unregistered panel")
        for row in map(json.loads,raw.splitlines()):
            check_family(panel,row)
            if not row["mask"]:
                continue
            pair = row["mask"],row["other"]
            key = row["cluster"]
            if key in ids:
                if ids[key]!=pair:
                    raise ValueError("device changed")
                continue
            a,b = pair
            if a in masks or b in masks or a in retired or b in retired:
                raise ValueError("repeated component")
            for u,v in zip(images(a),images(b),strict=True):
                for z in (u|(v<<25),v|(u<<25)):
                    if not old.isdisjoint(signatures(z,1)):
                        raise ValueError("near historical device")
                    if not fresh.isdisjoint(signatures(z,2)):
                        raise ValueError("near new device")
            fresh.update(signatures(a|(b<<25),2))
            masks.update(pair)
            ids[key]=pair
            counts[row["family"]]+=1
        if len(ids)!=meta["devices"]:
            raise ValueError("device total")
        result["panels"][panel]=dict(devices=len(ids),families=dict(counts),sha256=sha(file))
    result["new_masks"]=len(masks)
    result["new_devices"]=len(masks)//2
    return result


if __name__=="__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out",type=Path)
    args = cli.parse_args()
    obj = audit()
    if args.out:
        save(args.out,obj)
    print(obj["old_pairs"],"published pairs and",obj["new_devices"],"fresh devices checked")
