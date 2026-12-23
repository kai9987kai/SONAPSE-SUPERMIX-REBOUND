"""Outcome-free assignment. No policy calls, donor deployment or reward access."""
import argparse
import csv
from collections import defaultdict
from itertools import combinations
import gzip
import random
import numpy as np
from .files import ROOT, canonical, digest, read, save, sha, on_power
from .layout import board
from src.vendor import PILOT, V1
from parallax.partition import pools
from parallax.worlds import generate, target, stream, source_hash, target_hash, event

NAMES = ("smoke","train","development","confirm","repeat")
RUNS = V1 / "runs"
SPECS = read(ROOT/"configs/design.json")["panels"]
SIZES = sorted({tuple(sorted((h,w))) for h in range(9,14) for w in range(9,15)})


def transforms(z):
    for _ in range(4):
        yield z
        yield z[:,::-1]
        z = np.rot90(z)


PERMS = [list(map(int,p.flat)) for p in transforms(np.arange(25).reshape(5,5))]


def orbit(x):
    return [sum(1<<p[i] for i in range(25) if x>>i & 1) for p in PERMS]


class Devices:
    """Individual exact exclusions plus D4 unordered pair distance checks."""
    def __init__(self):
        self.used = set(read(RUNS/"fixtures.json")["masks"])
        self.peers = defaultdict(set)
        self.neighbours = defaultdict(set)
        for folder in ("smoke","profile","development","confirm","replication","reverse"):
            data = (read(RUNS/"supplement/reverse-inputs.json") if folder=="reverse"
                    else read(RUNS/folder/"groups.json")["groups"])
            for g in data:
                if g["mask"]:
                    self.add(g["mask"],g["other"],old=True)
        for panel in ("stress","twins"):
            with (PILOT/panel/"episodes.csv").open(encoding="utf8") as f:
                for r in csv.DictReader(f):
                    self.add(int(r["mask"]),int(r["changed"]),old=True)
        available,reserved = pools(self.used)
        self.reserved = reserved
        self.inventory = dict(retired_nonzero=len(self.used-{0}),
                              remaining={k:len(v) for k,v in available.items()})

    def near(self,a,b):
        if a == b or a in self.used or b in self.used:
            return True
        # Total Hamming <= 2 to a published pair (either order and any D4).
        # For new pairs also exclude <= 4 including one swap in each member.
        for u,v in zip(orbit(a),orbit(b)):
            for x,y in ((u,v),(v,u)):
                if any((y^z).bit_count() <= 2 for z in self.peers.get(x,())):
                    return True
                for partial in subsets(x):
                    if any((x^p).bit_count()+(y^q).bit_count() <= 4
                           for p,q in self.neighbours.get(partial,())):
                        return True
        return False

    def add(self,a,b,old=False):
        self.used.update((a,b))
        for x,y in ((a,b),(b,a)):
            self.peers[x].add(y)
            if not old:
                for partial in subsets(x):
                    self.neighbours[partial].add((x,y))

    def draw(self,name,family,index):
        spec = SPECS[name]
        rng = random.Random(stream(spec["seed"],"pairs/"+family,index))
        span = spec["span"]
        for _ in range(30000):
            if family=="ordinary":
                a,b = [sum(1<<i for i in rng.sample(range(25),5)) for _ in range(2)]
                if (a^b)&4096 or a in self.reserved or b in self.reserved:
                    continue
                # Assign entire distance strata on ordinary device pairs.
                if (a^b).bit_count() != dict(smoke=2,train=4,development=6,confirm=8,repeat=10)[name]:
                    continue
            else:
                lines = rng.sample((0,1,3,4),2)
                s = rng.sample(range(5),span)
                t = s if spec["aligned"] else rng.sample(range(5),span)
                if not spec["aligned"] and set(s)==set(t):
                    continue
                toggle = [(5*i+j if family=="row" else 5*j+i)
                          for i,cols in zip(lines,(s,t)) for j in cols]
                rng.shuffle(toggle)
                common = rng.sample(sorted(set(range(25))-set(toggle)),5-span)
                a = sum(1<<i for i in common+toggle[:span])
                b = sum(1<<i for i in common+toggle[span:])
            if not self.near(a,b):
                self.add(a,b)
                return a,b
        raise ValueError(f"insufficient distinct devices {name} {family} {index}")


def subsets(x):
    return [x^(1<<i) for i in range(25) if x>>i&1]


def pairs():
    dev = Devices()
    data = {name:[] for name in NAMES}
    # Scarcer aligned structures first. Reserve all structured devices before ordinary.
    for name in ("confirm","repeat","development","train","smoke"):
        for i in range(SPECS[name]["structured"]):
            family = ("row","column")[i%2]
            data[name].append((family,i,*dev.draw(name,family,i)))
    for name in NAMES:
        spec = SPECS[name]
        for i in range(spec["ordinary"]):
            data[name].append(("ordinary",i,*dev.draw(name,"ordinary",i)))
        data[name].extend(("healthy",i,0,0) for i in range(spec["healthy"]))
    return data,dev.inventory


def wall_bits(z):
    return int.from_bytes(np.packbits(z,bitorder="little").tobytes(),"little")


def source_walls(l):
    return np.array([[c!="." for c in row] for row in l.rows],bool)


class Layouts:
    """Hamming radius 2 under every rotation/reflection, ignoring point labels."""
    def __init__(self):
        self.index = defaultdict(list)
        self.keys = set()
        self.reject = 0

    def add(self,z):
        key = wall_bits(z)
        self.keys.add((z.shape,key))
        for i,chunk in enumerate(chunks(key,z.size)):
            self.index[z.shape,i,chunk].append(key)

    def collision(self,z):
        for image in transforms(z):
            key = wall_bits(image)
            for i,chunk in enumerate(chunks(key,z.size)):
                if any((key^x).bit_count() <= 2 for x in self.index.get((image.shape,i,chunk),())):
                    self.reject += 1
                    return True
        return False


def chunks(key,n):
    # Any two changed cells leave at least one third untouched.
    width = (n+2)//3
    return [(key>>(i*width)) & ((1<<width)-1) for i in range(3)]


def past():
    for panel in ("stress","twins","evidence","bridge"):
        with (PILOT/panel/"episodes.csv").open(encoding="utf8") as f:
            for r in csv.DictReader(f):
                if "source" in r:
                    yield source_walls(generate(int(r["source"])))
                yield target(int(r["target"])).walls
    for folder in ("smoke","profile","development","confirm","replication","reverse"):
        data = (read(RUNS/"supplement/reverse-inputs.json") if folder=="reverse"
                else read(RUNS/folder/"groups.json")["groups"])
        for g in data:
            l = generate(g["source"])
            w = target(g["target"], g["topology"])
            if source_hash(l)!=g["source_hash"] or target_hash(w,g["topology"])!=g["target_hash"]:
                raise ValueError("historical layout mismatch")
            yield source_walls(l)
            yield w.walls


def group(name,idx,family,i,rep,a,b,transfer,layouts):
    spec = SPECS[name]
    topology = spec["transfer"] if transfer else spec["topology"]
    seed = spec["seed"]
    for attempt in range(1000):
        s = 1+stream(seed,"source1",[idx,attempt])%4294967295
        l = generate(s)
        size = tuple(sorted((len(l.rows),len(l.rows[0]))))
        if SIZES.index(size)%len(NAMES)!=NAMES.index(name):
            continue
        z = source_walls(l)
        if not layouts.collision(z):
            layouts.add(z)
            break
    else:
        raise ValueError("exhausted source layouts")
    for attempt in range(1000):
        t = stream(seed,"receiver1",[idx,attempt])%4294967296
        w = board(t,topology)
        if not layouts.collision(w.walls):
            layouts.add(w.walls)
            break
    else:
        raise ValueError("exhausted targets")
    ev = stream(seed,"event1",idx)
    return dict(id=idx, split=name, family=family, cluster=f"{name}/{family}/{i}", repeat=rep,
                topology=topology, transfer=transfer, source=s, target=t, event=ev,
                source_hash=source_hash(l), target_hash=target_hash(w,topology),
                native_source=l.digest, native_target=w.fingerprint(), door=event(w,ev),
                mask=a,other=b,stress=family=="ordinary" and i%8==0)


def load(name):
    return [__import__("json").loads(line) for line in gzip.decompress(
        (ROOT/f"configs/{name}.jsonl.gz").read_bytes()).splitlines()]


def generate_all(out):
    data, audit = pairs()
    layouts = Layouts()
    for z in past():
        layouts.add(z)
    audit.update(historical_wall_layouts=len(layouts.keys), panels={})
    print(audit, flush=True)
    for name,items in data.items():
        spec = SPECS[name]
        ids = []
        for family,i,a,b in items:
            repeated = family in ("row","column")
            reps = spec["repeats"] if repeated else 1
            for rep in range(reps+int(repeated and bool(spec["transfer"]))):
                ids.append((family,i,rep,a,b,rep==reps))
        random.Random(stream(spec["seed"],"order")).shuffle(ids)
        groups = []
        for idx,item in enumerate(ids):
            if idx%128 == 0 and not on_power():
                raise RuntimeError("connect to AC for generation")
            groups.append(group(name,idx,*item,layouts))
        raw = b"".join(canonical(g)+b"\n" for g in groups)
        save(out/f"{name}.jsonl.gz",gzip.compress(raw,compresslevel=6,mtime=0))
        audit["panels"][name] = dict(groups=len(groups),logical_sha256=digest(raw),
                                     devices=spec["structured"]+spec["ordinary"],
                                     shapes=[s for s in SIZES if SIZES.index(s)%5==NAMES.index(name)])
        print(name,len(groups),flush=True)
    audit.update(total_wall_layouts=len(layouts.keys), near_layout_rejections=layouts.reject)
    save(out/"splits.json",audit)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out",type=type(ROOT),default=ROOT/".work/cohorts")
    cli.add_argument("--pairs",action="store_true")
    args = cli.parse_args()
    if args.pairs:
        print(pairs()[1])
    else:
        generate_all(args.out)
