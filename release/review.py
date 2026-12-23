"""Offline review of the two panels, all registered decisions and four-direction records.

No upstream import or inference. The frozen Monte Carlo bounds remain authoritative.
Also compute the empirical bootstrap law by probability convolution as a sensitivity
check, using only the independently enumerated device outcomes.
"""
from collections import Counter, defaultdict
import argparse
import gzip
import json
import math
from pathlib import Path

import numpy as np

from bench.files import ROOT, canonical, digest, read, save, sha
from bench.independent import packets, physics, observe, require, check_board

REPORTS = ROOT/"reports"


def law(values):
    """Distribution of the sum of n equal-weight resampled integer effects."""
    a = np.asarray(values,dtype=np.int64)
    n = len(a)
    start = int(a.min())
    single = np.bincount(a-start).astype(float)/n
    result = np.ones(1)
    exp = n
    while exp:
        if exp%2:
            result = np.convolve(result,single)
        exp //= 2
        if exp:
            single = np.convolve(single,single)
    require(abs(result.sum()-1)<1e-10 and result.min()>=0,"invalid bootstrap mass")
    return start*n,result/result.sum()


def lower_mean(x,n,p):
    # Solve exp(-n KL(x,q)) = p on q in (0,x). Use symmetry for upper bounds.
    if not x:
        return 0.
    lo,hi = 0.,float(x)
    for _ in range(80):
        q = (lo+hi)/2
        if q==lo or q==hi:
            break
        f = x*math.log(q/x)
        if x<1:
            f += (1-x)*math.log((1-q)/(1-x))
        if n*f<math.log(p):
            lo = q
        else:
            hi = q
    return lo


def independent_bounds(families, tail, cutoff):
    mass = np.ones(1)
    offset = n = groups = points = 0
    finite = 0.
    sparse = False
    widths = set()
    for family,clusters in sorted(families.items()):
        widths.update(len(x) for x in clusters.values())
        require(len(widths)==1,"not equally replicated")
        width = next(iter(widths))
        effects = [sum(x) for x in clusters.values()]
        count = len(effects)
        groups += count
        n += width*count
        points += sum(effects)
        shift,probability = law(effects)
        offset += shift
        mass = np.convolve(mass,probability)
        gain = [x for x in effects if x>0]
        loss = [-x for x in effects if x<0]
        sparse |= min(len(gain),len(loss))<cutoff
        q = tail/(2*len(families))
        lower = lower_mean(sum(gain)/(count*width),count,q)
        upper = 1-lower_mean(1-sum(loss)/(count*width),count,q)
        finite += count*(lower-upper)
    cumulative = mass.cumsum()
    def quantile(q):
        return float(offset+np.searchsorted(cumulative,q))*100/n
    lower = quantile(tail)
    guard = finite*100/groups
    mean = (offset+float(mass@np.arange(len(mass))))*100/n
    require(abs(mean-100*points/n)<1e-9,"bootstrap center")
    return dict(n=n,devices=groups,sparse=sparse,point_pp=100*points/n,
                percentile95=[quantile(.025),quantile(.975)],lower_bootstrap_pp=lower,
                sparse_bound_pp=guard,lower_pp=min(lower,guard) if sparse else lower)


def verify_direction(row, g, item):
    arms = item["results"]["structured"]
    base = arms["C0"]
    j = arms["C1"]["first"]
    require(j==row["first"]==arms["C2"]["first"] and j>=0 and
            set(row["paths"])==set("NSWE") and set(row["choices"])=={"C0","C1","C2"},
            "opportunity")
    sensor = observe(g,"structured",item)
    for a,path in row["paths"].items():
        require(path["path"][:j]==base["path"][:j] and path["path"][j]==a,"changed prefix")
        require(path["cost"]==int(a!=base["path"][j]),"action cost")
        patches = []
        physics(sensor,item,path,"C1",patches)
        prefix = bytearray.fromhex(path["packet"])
        for tick,patch in enumerate(patches[:j+1]):
            prefix.extend(patch[:200])
            previous = path["path"][tick-1] if tick else ""
            for command in "NSWE":
                prefix.extend(b"\0\0\x80?" if command==previous else bytes(4))
            prefix.extend(patch[200:])
        require(digest(prefix)==row["public_prefix"],"input prefix mismatch")
    for arm,a in row["choices"].items():
        require(row["paths"][a]["trace"]==arms[arm]["trace"],"changed observations")
    wins = {a:x["win"] for a,x in row["paths"].items()}
    return max(wins.values())-base["win"],max(wins[a] for a in row["choices"].values())-base["win"]


def verify_panel(name, design):
    root = REPORTS/"runs"/name
    summary = read(REPORTS/f"{name}.json")
    check = read(REPORTS/f"{name}-independent.json")
    replay = read(REPORTS/f"{name}-replay.json")
    directions = read(REPORTS/f"{name}-directions.json")
    direction_file = REPORTS/f"{name}-directions.jsonl.gz"
    require(sha(direction_file)==directions["directions"],"wrong direction paths")
    with gzip.open(direction_file) as stream:
        cases = [json.loads(line) for line in stream]
    points = {row["group"]:row for row in cases}
    require(len(points)==len(cases),"duplicate directions")
    for obj in (summary,check,replay,directions):
        require(obj["panel"]==name and obj["seal"]==sha(root/"seal.json"),"wrong panel")
    cfg = read(root/"plan.json")
    split = ROOT/f"configs/{name}.jsonl.gz"
    require(cfg["lock"]==sha(ROOT/"configs/freeze.json") and sha(split)==cfg["split"],"wrong allocation")
    pairs = defaultdict(Counter)
    devices = defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    totals = Counter()
    hashes = []
    gain = observed = 0
    with gzip.open(split) as groups:
        for group,item in zip(groups,packets(root,cfg),strict=True):
            g = json.loads(group)
            require(item["id"]==g["id"] and g["split"]==name,"group id")
            hashes.append(digest(canonical(item)))
            check_board(g,item)
            for r,arms in item["results"].items():
                k = "transfer" if g["transfer"] else r
                require(sorted(arms)==sorted(cfg["arms"]),"arm omitted")
                for arm,row in arms.items():
                    base = arms[arm[0]+"0"]
                    if not row["cost"]:
                        require(row["trace"]==base["trace"],"inactive parity")
                    totals.update(episodes=1,ticks=row["steps"],changes=row["cost"])
                if k=="structured" and arms["C1"]["cost"]:
                    a,b = verify_direction(points.pop(g["id"]),g,item)
                    gain += a
                    observed += b
                for region,base,_,_ in design["contrasts"]:
                    if k!=region:
                        continue
                    key = k+"-"+base
                    x,y = arms["C1"]["win"],arms[base]["win"]
                    pairs[key].update(n=1,left=x,right=y,rescues=int(x>y),losses=int(y>x),ties=int(x==y))
                    devices[key][g["family"]][g["cluster"]].append(x-y)
    require(not points and replay["complete"] and replay["rows_sha256"]==digest(canonical(hashes)),"replay drift")
    require(len(hashes)==summary["groups"]==replay["groups"]==check["groups"] and
            totals["ticks"]==check["ticks"]==summary["ticks"] and
            totals["episodes"]==summary["episodes"]==replay["episodes"]==check["episodes"] and
            totals["changes"]==len(summary["interventions"]),"count mismatch")
    cap = directions["slices"]["structured"]
    reach = read(REPORTS/f"{name}-reach.json")
    require(gain==cap["gain_over_original"] and observed==reach["slices"]["structured"]["best_observed"]
            and cap["triggers"]==len(cases) and reach["parent"]==sha(REPORTS/f"{name}.json"),"ceiling drift")
    tail = design["family_alpha"]/(len(design["panels"])*len(design["contrasts"]))
    review = {}
    for reg,base,minimum,margin in design["contrasts"]:
        key = reg+"-"+base
        calc = independent_bounds(devices[key],tail,design["sparse_sign_min"])
        contrast = summary["contrasts"][reg]["C1-"+base]
        gate = summary["gates"][key]
        require(pairs[key]==check["paired"][reg]["C1-"+base] and
                all(contrast[k]==v for k,v in pairs[key].items()),"wrong paired totals")
        require(calc["sparse"]==contrast["sparse"] and calc["devices"]==contrast["clusters"] and
                abs(calc["point_pp"]-gate["delta"])<1e-9 and
                abs(calc["sparse_bound_pp"]-contrast["finite_lower_pp"])<1e-9,"bound disagreement")
        boot = contrast["bootstrap_lower_pp"]
        lower = min(boot,calc["sparse_bound_pp"]) if calc["sparse"] else boot
        point_ok = minimum is None or calc["point_pp"]>=minimum
        require(abs(lower-gate["lower"])<1e-9 and (point_ok and lower>margin)==gate["passed"],"gate drift")
        review[key] = dict(**calc,recorded_mc_lower_pp=boot,recorded_pass=gate["passed"],
                           convolution_pass=bool(point_ok and calc["lower_pp"]>margin))
    require(sum(v["recorded_pass"] for v in review.values())==summary["passed"],"wrong decision total")
    return dict(**totals,seal=summary["seal"],groups=len(hashes),directions=4*len(cases),
                direction_gain_limit=gain,review=review,
                sensitivity_changes=[k for k,v in review.items() if v["recorded_pass"]!=v["convolution_pass"]])


def audit():
    lock = read(ROOT/"configs/freeze.json")
    require(lock["commitment"]==digest(canonical({k:v for k,v in lock.items() if k!="commitment"})),
            "invalid internal commitment")
    for k,h in lock["files"].items():
        require(sha(ROOT/k)==h,"changed frozen file "+k)
    result = dict(analysis="post-lock empirical bootstrap convolution sensitivity",
                  lock=lock["commitment"],revision=sha(Path(__file__)),numpy=np.__version__,panels={})
    for name in lock["decisions"]["panels"]:
        result["panels"][name]=verify_panel(name,lock["decisions"])
    return result


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out",type=Path)
    a = p.parse_args()
    result = audit()
    for name,obj in result["panels"].items():
        print(name,obj["episodes"],"episodes,",obj["directions"],"continuations checked",
              "gate changes",obj["sensitivity_changes"])
    if a.out:
        save(a.out,result)
