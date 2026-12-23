"""Audit device overlap by subset signatures, and walls by interleaved bands.

Uses a second pass through the pinned historical layout generators. No flight
plans, rewards, trained checkpoints or policy outputs are read by the audit.
"""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from bench.cohort import load as original, NAMES
from bench.device_review import history as historical_devices, images, signatures
from bench.files import read, save, sha, canonical, digest
from .common import CONFIG, SPECS, REPORT, load
from .population import retire, ac, schedule, shapes
from .boards import restore
from parallax.worlds import source_hash, generate, valid_layout, event


def ensure(test, reason):
    if not test:
        raise ValueError(reason)


def devices():
    past,retired=historical_devices()
    old={k for a,b in past for k in signatures(a|(b<<25),1)}
    recent=set()
    for panel in NAMES:
        for g in original(panel):
            if g["mask"]:
                recent.add((g["mask"],g["other"]))
                retired.update((g["mask"],g["other"]))
    near={k for a,b in recent for k in signatures(a|(b<<25),2)}
    ensure(len(retired)==22169 and len(recent)==3736,"legacy count")
    all_masks=set()
    stats={}
    items=read(CONFIG/"devices.json")
    ensure(digest(canonical(items["panels"]))==items["identity"],"device digest")
    for name,spec in SPECS.items():
        counts=Counter()
        rows=items["panels"][name]
        for k,(family,serial,a,b) in enumerate(rows):
            if k%128==0:
                ac()
            expected=("row","column")[k%2] if k<spec["structured"] else "ordinary"
            index=k if expected!="ordinary" else k-spec["structured"]
            ensure(family==expected and serial==index,"family order or serial")
            ensure(a!=b and not (a^b)&4096,"equal masks or center changed")
            ensure({a,b}.isdisjoint(retired) and {a,b}.isdisjoint(all_masks),
                   "retired or reused individual mask")
            toggle=[divmod(i,5) for i in range(25) if (a^b)>>i&1]
            if family=="ordinary":
                ensure(len(toggle)==spec["distance"],"random stratum")
            else:
                lines=Counter(p[int(family=="column")] for p in toggle)
                ensure(2 not in lines and sorted(lines.values(),reverse=True)==spec["stripes"],"stripe geometry")
            for u,v in zip(images(a),images(b),strict=True):
                for z in (u|(v<<25),v|(u<<25)):
                    ensure(old.isdisjoint(signatures(z,1)),"near published pair")
                    ensure(near.isdisjoint(signatures(z,2)),"near prior or new pair")
            near.update(signatures(a|(b<<25),2))
            counts[family]+=1
            all_masks.update((a,b))
        ensure(sum(counts.values())==spec["structured"]+spec["ordinary"],"device count")
        stats[name]=dict(counts)
    ensure(len(all_masks)==items["fresh_masks"],"wrong mask total")
    return dict(retired_masks=len(retired),published_pairs=len(past),rebound_pairs=len(recent),
                fresh_masks=len(all_masks),panels=stats,device_list=sha(CONFIG/"devices.json"),
                published_radius=2,rebound_radius=4,joint_poses_and_orders=16)


class Bands:
    """A Hamming distance of at most two leaves one residue class mod 3 intact."""
    def __init__(self):
        self.tables=defaultdict(list)
        self.patterns={}

    def keys(self,h,w,mask):
        if (h,w) not in self.patterns:
            self.patterns[h,w]=[sum(1<<k for k in range(r,h*w,3)) for r in range(3)]
        for i,pattern in enumerate(self.patterns[h,w]):
            yield h,w,i,mask&pattern

    def add(self,h,w,mask):
        for key in self.keys(h,w,mask):
            self.tables[key].append(mask)

    def verify_and_add(self,z):
        base=None
        for image in (z,z[::-1,:]):
            for _ in range(4):
                key=int.from_bytes(np.packbits(image.flatten(),bitorder="little").tobytes(),"little")
                if base is None:
                    base=key
                for k in self.keys(*image.shape,key):
                    if any((key^v).bit_count()<=2 for v in self.tables.get(k,())):
                        raise ValueError("layout reused under a symmetry or two edits")
                image=np.rot90(image,-1)
        self.add(*z.shape,base)


def layouts():
    ac()
    inventory=read(CONFIG/"splits.json")
    device_set=read(CONFIG/"devices.json")
    ensure(device_set["identity"]==inventory["devices"],"allocation drift")
    old=sorted(set(map(tuple,retire())))
    ensure(digest(canonical(old))==inventory["historical_sha256"],"historical reconstruction")
    index=Bands()
    for h,w,m in old:
        index.add(h,w,m)
    seen=set()
    clusters=Counter()
    sizes=set()
    per_panel={}
    for name,spec in SPECS.items():
        roster=load(name)
        allowed=set(shapes(name))
        ensure(sizes.isdisjoint(allowed),"shared sender shape")
        sizes.update(allowed)
        schedule_rows=schedule(name,device_set)
        for i,(g,item) in enumerate(zip(roster,schedule_rows,strict=True)):
            if i%128==0:
                ac()
            family,serial,n,a,b,transfer=item
            key=f"cycle/{name}/{family}/{serial}"
            expected=dict(id=i,split=name,family=family,cluster=key,repeat=n,mask=a,other=b,
                          transfer=transfer,topology=spec["transfer"] if transfer else spec["topology"],
                          stress=family=="ordinary" and serial%8==0)
            ensure(all(g[k]==v for k,v in expected.items()),"group membership")
            donor=generate(g["source"])
            ensure(source_hash(donor)==g["source_hash"] and donor.digest==g["native_source"],"donor changed")
            wall=np.array([list(r) for r in donor.rows])!="."
            ensure(tuple(sorted(wall.shape)) in allowed,"wrong donor partition")
            w=restore(g)
            ensure(valid_layout(w) and event(w,g["event"])==g["door"],"receiver or door")
            index.verify_and_add(wall)
            index.verify_and_add(w.walls)
            for x in (g["source_hash"],g["target_hash"]):
                ensure(x not in seen,"exact layout")
                seen.add(x)
            clusters[key]+=1
        ensure(sha(CONFIG/f"{name}.jsonl.gz")==inventory["panels"][name]["sha256"],"changed split")
        counts=Counter(v for k,v in clusters.items() if k.startswith("cycle/"+name+"/"))
        n=spec["repeats"]+int(spec["transfer"] is not None)
        ensure(dict(counts)=={n:spec["structured"],1:spec["healthy"]+spec["ordinary"]},"layout replication")
        per_panel[name]=dict(groups=len(roster),cluster_sizes=dict(counts))
        print(name,len(roster),"donor and receiver layouts verified",flush=True)
    ensure(len(old)+len(seen)==inventory["total_layouts"],"layout totals")
    return dict(retired=len(old),fresh=len(seen),radius=2,poses=8,panels=per_panel,rosters=sha(CONFIG/"splits.json"))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("kind",choices=("devices","layouts"))
    p.add_argument("--out",type=Path)
    args=p.parse_args()
    data=(devices if args.kind=="devices" else layouts)()
    save(args.out or REPORT/(args.kind+".json"),data)
    print(data)
