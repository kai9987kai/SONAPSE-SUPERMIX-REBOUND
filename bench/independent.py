"""Standalone integrity, geometry and paired-outcome recount. No policy or study imports.

python bench/independent.py reports/runs/confirm --out path.json
NumPy is needed only to regenerate erased cells on the missing-wall challenge.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import gzip
import json
from pathlib import Path
from struct import Struct

ROOT = Path(__file__).resolve().parents[1]
PACK = Struct("<55f")
NAMES = "NSWE"
DELTAS = ((-1,0),(1,0),(0,-1),(0,1))


def require(ok, label):
    if not ok:
        raise ValueError(label)


def dump(obj):
    return json.dumps(obj, sort_keys=True, separators=(",",":"), allow_nan=False).encode()


def hashfile(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def packets(out,cfg):
    n = cfg["shards"]
    stamp = read(out/"seal.json")
    require(stamp["plan"]==hashfile(out/"plan.json") and len(stamp["markers"])==n,"bad seal")
    for ext in (".ok",".jsonl.gz"):
        files = {p.name for p in out.glob("*"+ext)}
        require(files=={f"{i:05d}{ext}" for i in range(n)}, "missing or surplus shard")
    require(not list(out.glob("invalid-*.json")), "recorded invalid")
    counter = 0
    for i,h in enumerate(stamp["markers"]):
        f = out/f"{i:05d}.ok"
        data = out/f"{i:05d}.jsonl.gz"
        rec = read(f)
        require(hashfile(f)==h and rec["index"]==i and rec["sha256"]==hashfile(data),"bad checksum")
        require(rec["plan"]==sha256(dump(cfg)).hexdigest(),"bad plan reference")
        require(rec["range"]==[counter,min(counter+cfg["width"],cfg["groups"])],"range")
        raw = gzip.decompress(data.read_bytes())
        require(sha256(raw).hexdigest()==rec["logical"],"logical digest")
        for line in raw.splitlines():
            item = json.loads(line)
            require(item["id"]==counter, "gap, duplicate, or reordered group")
            yield item
            counter += 1
        require(counter==rec["range"][1],"shard size")
    require(counter==cfg["groups"],"incomplete")


def check_board(g,item):
    walls = item["walls"]
    require(len(walls)==13 and all(len(s)==13 and set(s)<=set("#.") for s in walls),"shape")
    require(all(s[0]==s[-1]=="#" for s in walls) and walls[0]==walls[-1]=="#"*13,"border")
    pts = [tuple(x) for x in [item["start"], *item["resources"]]]
    require(len(set(pts))==len(pts)==6 and all(0<r<12 and 0<c<12 and walls[r][c]=="." for r,c in pts),"points")
    bits = "".join("1" if c=="#" else "0" for s in walls for c in s)
    packed = int(bits+"0"*7,2).to_bytes(22,"big").hex()
    identity = dict(walls=packed,shape=[13,13],resources=sorted(pts[1:]),start=pts[0],topology=g["topology"])
    require(sha256(dump(identity)).hexdigest()==g["target_hash"], "layout drift")
    d = item["donor"]
    require(d["g"]==g["id"] and d["steps"]==len(d["path"]) and set(d["path"])<=set(NAMES)
            and d["win"] in (0,1) and d["path"].startswith("ES") and d["probes"]==2, "donor")
    require(d["packet"] in ("00000000",(g["mask"]|1<<25).to_bytes(4,"little").hex()), "source word")


def observe(g,r,item):
    mask = g["other"] if r in ("structured","random") else g["mask"]
    bits = [(mask>>i)&1 for i in range(25)]
    walls = {(y,x) for y,s in enumerate(item["walls"]) for x,c in enumerate(s) if c=="#"}
    if r=="missing":
        import numpy as np
        seed = int(sha256(dump([g["event"],"missing",0])).hexdigest()[:16],16)
        missing = (np.random.default_rng(seed).random((60,25)) < .1).tolist()
    else:
        missing = None
    door = g["door"] if r=="scene" else (-1,-1,-1)
    return walls,bits,missing,door


def physics(sensor,item,row,arm,patches=None):
    blocks,bits,missing,door = sensor
    blocks = blocks.copy()
    points = set(map(tuple,item["resources"]))
    y,x = item["start"]
    picked = hits = unknown = 0
    previous = -1
    path = row["path"]
    checks = sha256()
    require(1<=len(path)==row["steps"]<=60 and set(path)<=set(NAMES), "illegal path")
    require(row["packet"]==(item["donor"]["packet"] if arm.startswith("C") else "00000000"),
            "wire allocation")
    require(0<=row["peak_calls"]<=2 and 0<=row["calls"]<=row["peak_calls"]*len(path),"inference cap")
    require(row["probe_ticks"]>>min(8,len(path))==0 and 0<=row["probes"]==row["probe_ticks"].bit_count()<=2,"probes")
    require(0<=row["correct"]<=row["identified"]<=len(path), "calibration")
    changed = None
    prior = None
    would_block = []
    for t,a in enumerate(path):
        require(points,"action after terminal")
        if t==door[0]:
            blocks.remove(tuple(door[1:]))
        seen = []
        resources = []
        for i in range(25):
            py,px = y+i//5-2,x+i%5-2
            wall = not (0<=py<13 and 0<=px<13) or (py,px) in blocks
            seen.append(-1 if missing and missing[t][i] else int(wall)^bits[i])
            resources.append(int((py,px) in points))
        unknown += -1 in seen
        obs = PACK.pack(*seen,*resources,*(int(j==previous) for j in range(4)),picked)
        patch = obs[:200]+obs[-4:]
        if patches is not None:
            patches.append(patch)
        if row["first"]>=0 and t==row["first"]+1:
            changed = patch!=prior
        prior = patch
        idx = NAMES.index(a)
        checks.update(obs+bytes([idx]))
        previous = idx
        dy,dx = DELTAS[idx]
        wall = (y+dy,x+dx) in blocks
        would_block.append(wall)
        if not wall:
            y,x = y+dy,x+dx
        hits += wall
        picked = int((y,x) in points)
        points.discard((y,x))
    require(not points or len(path)==60, "premature termination")
    require((int(not points),hits,5-len(points),unknown,changed,checks.hexdigest())==
            (row["win"],row["hits"],row["pickups"],row["unknown"],row["exposed"],row["trace"]),
            f"physics mismatch {item['id']} {arm}")
    return would_block


def recount(out):
    cfg = read(out/"plan.json")
    name = cfg["name"]
    split = ROOT/f"configs/{name}.jsonl.gz"
    require(hashfile(split)==cfg["split"],"wrong split")
    if name in ("confirm","repeat"):
        lock = ROOT/"configs/freeze.json"
        require(hashfile(lock)==cfg["lock"],"wrong freeze")
        study = read(lock)
        require(cfg["arms"]==study["arms"] and cfg["threshold"]==study["threshold"]
                and cfg["split"]==study["files"][f"configs/{name}.jsonl.gz"],"unregistered design")
    totals = defaultdict(lambda:defaultdict(Counter))
    episodes = groups = ticks = 0
    with gzip.open(split) as stream:
        for line,item in zip(stream,packets(out,cfg),strict=True):
            g = json.loads(line)
            groups += 1
            require(g["id"]==item["id"] and g["split"]==name,"identity")
            check_board(g,item)
            rs = {"healthy"} if g["family"]=="healthy" else {"structured"}
            if g["family"]=="ordinary":
                rs = {"persistent","random","scene"}|({"missing"} if g["stress"] else set())
            require(set(item["results"])==rs,"missing regime")
            for r,arms in item["results"].items():
                key = "transfer" if g["transfer"] else r
                require(sorted(arms)==sorted(cfg["arms"]),"method coverage")
                sensor = observe(g,r,item)
                for label,row in arms.items():
                    physics(sensor,item,row,label)
                    episodes += 1
                    ticks += row["steps"]
                    base = arms[label[0]+"0"]
                    first = next((i for i,(a,b) in enumerate(zip(row["path"],base["path"])) if a!=b),-1)
                    require(row["first"]==first and row["cost"]==int(first>=0),"override accounting")
                    if first<0:
                        require(row["trace"]==base["trace"],"no change parity")
                    if label.startswith("C1"):
                        require(arms["C2"+label[2:]]["first"]==first,"timing drift")
                    if label.startswith(("C2","M1")) and first>=0:
                        require(row["path"][first]=="WESN"[NAMES.index(base["path"][first])],"turn")
                    for ref,other in arms.items():
                        if label==ref:
                            continue
                        a,b = row["win"],other["win"]
                        totals[key][label+"-"+ref].update(n=1,left=a,right=b,rescues=int(a>b),
                                                          losses=int(a<b),ties=int(a==b))
    return dict(panel=name,seal=hashfile(out/"seal.json"),groups=groups,episodes=episodes,
                ticks=ticks,paired=totals)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder",type=Path)
    parser.add_argument("--out",type=Path)
    args = parser.parse_args()
    result = recount(args.folder)
    if args.out:
        args.out.parent.mkdir(parents=True,exist_ok=True)
        with args.out.open("x",encoding="utf8",newline="\n") as f:
            json.dump(result,f,sort_keys=True,indent=2)
            f.write("\n")
    print({k:v for k,v in result.items() if k!="paired"})
