"""Prospective contrasts, cluster uncertainty and trigger reach on sealed assignments."""
import argparse
from collections import Counter, defaultdict
import math
from pathlib import Path
from bench.files import sha, read, save, canonical, digest, on_power
from bench.shards import records
from bench.score import metrics, pair
from bench.stats import interval, endpoint
from .common import STUDY, CONFIG, LOCKED, CACHE, load
from .independent import recount, validate_plan, ARMS, PAIR_KEYS, require

DESIGN=STUDY["analysis"]
TAIL=DESIGN["alpha"]/(len(DESIGN["tests"])*len(LOCKED))


def differences(cases,contrast):
    if contrast!="interaction":
        return pair(cases,*contrast.split("-"))
    # Scale to [-1,1] for the bounded-mean safeguard, then restore percentage points.
    delta=defaultdict(lambda:defaultdict(list))
    buckets=Counter()
    for g,row in cases:
        d=(row["CL"]["win"]-row["CX"]["win"])-(row["ML"]["win"]-row["MX"]["win"])
        buckets[str(d)]+=1
        delta[g["family"]][g["cluster"]].append(d/2)
    return dict(n=len(cases),difference_counts=dict(buckets)),delta


def estimate(cases,panel,key,contrast):
    counts,deltas=differences(cases,contrast)
    seed=int(digest(canonical([DESIGN["seed"],panel,key,contrast]))[:16],16)
    est=interval(deltas,seed,TAIL,DESIGN["draws"])
    if contrast=="interaction":
        point=100*sum(int(k)*n for k,n in counts["difference_counts"].items())/len(cases)
        for k in ("delta_pp","bootstrap_lower_pp","finite_lower_pp","adjusted_lower_pp"):
            est[k]*=2
        est["ci95_pp"]=[2*v for v in est["ci95_pp"]]
    else:
        point=100*(counts["rescues"]-counts["losses"])/len(cases)
    require(abs(est["delta_pp"]-point)<1e-7,"different weights")
    # Use integer mission counts for inclusive point thresholds.
    est["delta_pp"]=point
    return dict(**counts,**est)


def gates(contrasts):
    out={}
    for key,comparison,minimum,margin,label in DESIGN["tests"]:
        c=contrasts[key][comparison]
        passed=(minimum is None or c["delta_pp"]>=minimum) and c["adjusted_lower_pp"]>margin
        out[label]=dict(regime=key,contrast=comparison,delta=c["delta_pp"],lower=c["adjusted_lower_pp"],
                        min_point=minimum,margin=margin,passed=passed,
                        required=label not in DESIGN["secondary_only"])
    return out


def reach(cases,events,prefix):
    old=prefix+"X"
    new=prefix+"L"
    fixed=prefix+"F"
    base=prefix+"0"
    triggers=[x for x in events if x["arm"]==new]
    searches=[x for x in triggers if x["reason"]=="late"]
    n=len(cases)
    misses=sum(1-x[base]["win"] for _,x in cases)
    old_misses=sum(1-x[old]["win"] for _,x in cases)
    ceiling=sum(1-x["old_won"] for x in searches)
    gains=sum(x["won"]>x["old_won"] for x in searches)
    harms=sum(x["won"]<x["old_won"] for x in searches)
    require(gains-harms==sum(x[new]["win"]-x[old]["win"] for _,x in cases),"unexplained timing difference")
    require(sum(x["won"]-x["fixed_won"] for x in searches)==
            sum(x[new]["win"]-x[fixed]["win"] for _,x in cases),"unexplained direction difference")
    require(len(triggers)==sum(x[new]["cost"] for _,x in cases),"missing change logs")
    device_count=len({g["cluster"] for g,_ in cases})
    def describe(rows):
        return dict(n=len(rows),base_misses=sum(1-x["base_won"] for x in rows),
            compared_misses=sum(1-x["old_won"] for x in rows),
            rescues=sum(x["won"]>x["old_won"] for x in rows),
            losses=sum(x["won"]<x["old_won"] for x in rows),
            wins=sum(x["won"] for x in rows),already_winning=sum(x["old_won"] for x in rows),
            vs_left_rescues=sum(x["won"]>x["fixed_won"] for x in rows),
            vs_left_losses=sum(x["won"]<x["fixed_won"] for x in rows),
            fixed_wins=sum(x["fixed_won"] for x in rows),
            moving_original=sum(not x["base_blocked"] for x in rows),
            blocked_turns=sum(x["new_blocked"] for x in rows),
            blocked_left=sum(x["fixed_blocked"] for x in rows),
            consensus=sum(x["consensus"] for x in rows),
            novel_next=sum(x["new_patch"] is True for x in rows),
            no_next=sum(x["new_patch"] is None for x in rows),
            extra_ticks=sum(x["extra_ticks"] for x in rows),pickup_delta=sum(x["pickup_delta"] for x in rows))
    subsets={
        "previously_untriggered":lambda x:not x["prior_fired"],
        "displaced_later_guard":lambda x:x["prior_fired"],
        "different_command":lambda x:x["issued"]!=x["fixed"],
        "same_command":lambda x:x["issued"]==x["fixed"],
        "actual_return":lambda x:x["window"]["same_cell"],
        "alias":lambda x:not x["window"]["same_cell"],
        "full_match":lambda x:x["window"]["same_full"],
        "untried_exit":lambda x:x["window"]["untried"],
        "repeated_proposal":lambda x:x["window"]["repeated"],
        "on_fourth_bit":lambda x:x["window"]["fourth"]==x["first"],
        "last_ten_commands":lambda x:x["first"]>=50}
    return dict(base=base,comparison=old,chosen=new,n=n,devices=device_count,
        misses=misses,misses_old=old_misses,
        misses_unreached=misses-sum(1-x["base_won"] for x in triggers),
        flat_first=describe([x for x in triggers if x["reason"]=="repeat"]),
        cycle_first=describe([x for x in triggers if x["reason"]=="cycle"]),
        late_first=describe(searches),
        delayed_by_pickup=dict(Counter(str(x["first"]-x["window"]["fourth"]) for x in searches)),
        delay_from_previous=dict(Counter(str(x["first"]-x["window"]["prior"]) for x in searches)),
        overlaps_on_base=sum(x["window"] is not None and x["reason"]!="late" for x in triggers),
        breakdown={k:describe([x for x in searches if f(x)]) for k,f in subsets.items()},
        reached_devices=len({x["cluster"] for x in searches}),ceiling_wins=ceiling,
        timing_ceiling_pp=100*ceiling/n,required_timing_wins=math.ceil(n/100),
        descriptive_eligible_upper_pp=100*endpoint(ceiling/n,device_count,.025,True))


def score(path,independent):
    cfg=validate_plan(path)
    panel=cfg["name"]
    require(panel in LOCKED and independent["seal"]==sha(path/"seal.json") and
            independent["panel"]==panel,"wrong independent sheet")
    groups=load(panel)
    cases=defaultdict(list)
    events=defaultdict(list)
    donor_counts=Counter()
    ticks=episodes=tasks=0
    for g,item in zip(groups,records(path),strict=True):
        require(g["id"]==item["id"],"wrong group")
        donor=item["donor"]
        donor_counts.update(n=1,success=donor["win"],absent=int(donor["packet"]=="00000000"))
        for r,arms in item["results"].items():
            tasks+=1
            ticks+=sum(a["steps"] for a in arms.values())
            episodes+=len(arms)
            k="transfer" if g["transfer"] else r
            cases[k].append((g,arms))
            if r=="structured":
                cases[k+"_"+g["family"]].append((g,arms))
    require((len(groups),episodes,tasks,ticks)==tuple(independent[k] for k in
            ("groups","episodes","tasks","ticks")),"different total")
    for ev in independent["events"]:
        k=ev["regime"]
        events[k].append(ev)
        if k in ("structured","transfer"):
            events[k+"_"+ev["family"]].append(ev)
    summaries={}
    contrasts={}
    reach_data={}
    keys=["CL-"+k for k in ARMS if k!="CL"]+[
        "ML-MF","ML-MX","ML-M0","CF-CX","MF-MX","CX-C0","MX-M0","CX-C2","MX-M1","interaction"]
    for k,rows in cases.items():
        if not on_power():
            raise RuntimeError("AC required for long scoring")
        summaries[k]={arm:metrics(rows,arm) for arm in ARMS}
        if k in independent["paired"]:
            for left,right in PAIR_KEYS:
                require(pair(rows,left,right)[0]==independent["paired"][k][left+"-"+right],
                        "independent pair mismatch")
        reach_data[k]={prefix:reach(rows,events[k],prefix) for prefix in ("C","M")}
        contrasts[k]={key:estimate(rows,panel,k,key) for key in keys}
    tests=gates(contrasts)
    required=[v["passed"] for v in tests.values() if v["required"]]
    meta=[read(path/f"{i:05d}.ok") for i in range(cfg["shards"])]
    screened=read(CONFIG.parent/"reports/development.json")["screen_passed"]
    return dict(panel=panel,seal=independent["seal"],alpha_per_test=TAIL,design=cfg["design"],
                episodes=episodes,tasks=tasks,ticks=ticks,donors=donor_counts,
                gates=tests,passes=sum(required),required=len(required),screen_passed=screened,eligible=screened and all(required),
                summed_seconds=sum(m["seconds"] for m in meta),
                max_worker_bytes=max(m["system"]["peak_bytes"] for m in meta),
                regimes=summaries,contrasts=contrasts,reach=reach_data)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    p.add_argument("--workers",type=int,choices=range(1,5),default=1)
    p.add_argument("--cache",type=Path,default=CACHE/"physics")
    p.add_argument("--out",type=Path,default=CACHE/"analysis")
    a=p.parse_args()
    if not on_power():
        raise SystemExit("connect mains power")
    sheet=recount(a.folder,a.workers,a.cache)
    name=sheet["panel"]
    save(a.out/f"{name}-independent.json",sheet)
    result=score(a.folder,sheet)
    save(a.out/f"{name}.json",result)
    print(name,result["passes"],"of",result["required"],"required gates",result["gates"]["timing"])
