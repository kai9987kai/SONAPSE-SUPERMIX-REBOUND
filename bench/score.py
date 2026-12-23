"""Frozen paired scorer. Requires an independent physics recount for every sealed row."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
from .files import ROOT, read, save, sha, digest, canonical, on_power
from .shards import records, LOCKED, plan
from .stats import interval


def diff(a,b):
    return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),-1)


def pair(cases,left,right):
    tally = Counter()
    changes = defaultdict(lambda:defaultdict(list))
    for g,arms in cases:
        x,y = arms[left],arms[right]
        a,b = x["win"],y["win"]
        changes[g["family"]][g["cluster"]].append(a-b)
        tally.update(n=1,left=a,right=b,rescues=int(a>b),ties=int(a==b),losses=int(a<b))
    return dict(tally),changes


def metrics(cases,arm):
    counts = Counter()
    reasons = Counter()
    first = Counter()
    by_device = defaultdict(Counter)
    for g,arms in cases:
        x = arms[arm]
        y = arms[arm[0]+"0"]
        fired = x["first"]>=0
        delay = x["steps"]-y["steps"]
        index = diff(x["path"],arms["M0"]["path"])
        first[str(index)] += 1
        reasons[x["reason"]] += 1
        counts.update(n=1,won=x["win"],ticks=x["steps"],pickups=x["pickups"],hits=x["hits"],
                      timeouts=1-x["win"],calls=x["calls"],probes=x["probes"],
                      unknown_frames=x["unknown"],identified=x["identified"],correct=x["correct"],
                      agreement_frames=x["agree"],absent=int(x["status"]=="absent"),
                      rejected=int(x["reject"]>=0),fired=int(fired),
                      abstained=int(not fired),agreement_fires=int(x["consensus"]),
                      changed_next=int(x["exposed"] is True),no_next=int(fired and x["exposed"] is None),
                      after_win=int(fired and x["win"]),original_wins=y["win"],
                      needless=int(fired and y["win"]),lost_original=int(x["win"]<y["win"]),
                      delayed_original=int(y["win"] and delay>0),
                      added_ticks_on_winners=max(0,delay)*y["win"],
                      triggers_t=int(max(0,x["first"])),streak_sum=x["longest"])
        by_device[g["cluster"]].update(wins=x["win"],delta=x["win"]-arms["M0"]["win"],n=1)
    n = counts["n"]
    def rate(a,b):
        return counts[a]/counts[b] if counts[b] else None
    rank = sorted((v["delta"]/v["n"],k) for k,v in by_device.items())
    return dict(counts=counts,reasons=reasons,first_vs_mapper=first,success_pct=100*counts["won"]/n,
                mean_ticks=counts["ticks"]/n,mean_pickups=counts["pickups"]/n,
                calibration_when_identified=rate("correct","identified"),
                trigger_rate_on_original_wins=rate("needless","original_wins"),
                completion_after_trigger=rate("after_win","fired"),
                device_extremes_vs_mapper=dict(worst=rank[0],best=rank[-1]))


def outcomes(out,independent):
    from .freeze import verify
    from .layout import regimes, stratum
    from .independent import observe, physics
    lock = verify()
    cfg = read(out/"plan.json")
    name = cfg["name"]
    if name not in LOCKED:
        raise ValueError("locked panels only")
    expected,groups = plan(name)
    if expected!=cfg or independent["seal"]!=sha(out/"seal.json") or independent["panel"]!=name:
        raise ValueError("plan or independent recount drift")
    study = lock["decisions"]
    comparisons = list(study["contrasts"])
    main = lock["chosen"]
    if main=="C3":
        comparisons.append(study["if_learned"])
    tail = study["family_alpha"]/(len(comparisons)*len(study["panels"]))
    series = defaultdict(list)
    assignments = []
    donors = Counter()
    n = ticks = 0
    for g,item in zip(groups,records(out),strict=True):
        if set(item["results"])!=set(regimes(g)) or g["id"] != item["id"]:
            raise ValueError("case mismatch")
        donors.update(n=1,won=item["donor"]["win"],absent=int(item["donor"]["packet"]=="00000000"))
        for r,arms in item["results"].items():
            if set(arms)!=set(cfg["arms"]):
                raise ValueError("incomplete arm set")
            k = stratum(g,r)
            series[k].append((g,arms))
            if r=="structured":
                series[k+"_"+g["family"]].append((g,arms))
            n += len(arms)
            ticks += sum(a["steps"] for a in arms.values())
            for method,a in arms.items():
                if method not in ("C0","M0") and a["first"]>=0:
                    b = arms[method[0]+"0"]
                    sensor = observe(g,r,item)
                    patches = []
                    t = a["first"]
                    stopped = physics(sensor,item,b,method[0]+"0")[t]
                    blocked = physics(sensor,item,a,method,patches)[t]
                    novel = (patches[t+1] not in patches[:t+1]) if t+1<len(patches) else None
                    assignments.append(dict(group=g["id"],regime=k,arm=method,first=a["first"],
                        original_blocked=stopped,override_blocked=blocked,new_patch=novel,
                        delta=a["win"]-b["win"],mapper_delta=a["win"]-arms["M0"]["win"],
                        extra_ticks=a["steps"]-b["steps"],consensus=a["consensus"],reason=a["reason"]))
    if (n,ticks,len(groups))!=(independent["episodes"],independent["ticks"],independent["groups"]):
        raise ValueError("denominator mismatch")
    details = {}
    contrasts = {}
    for k,cases in series.items():
        details[k] = {a:metrics(cases,a) for a in cfg["arms"]}
        contrasts[k] = {}
        paired = independent["paired"].get(k)
        for left in cfg["arms"]:
            for right in cfg["arms"]:
                if left==right:
                    continue
                count,changes = pair(cases,left,right)
                key = left+"-"+right
                if paired is not None and count!=paired[key]:
                    raise ValueError(f"pair discrepancy {k} {key}")
                if left!=main:
                    continue
                seed = int(digest(canonical([study["seed"],name,k,key]))[:16],16)
                est = interval(changes,seed,tail,study["draws"])
                if abs(est["delta_pp"]-100*(count["left"]-count["right"])/count["n"])>1e-8:
                    raise ValueError("unexpected weights")
                contrasts[k][key] = dict(**count,**est)
    gates = {}
    for key,control,minimum,margin in comparisons:
        a = contrasts[key][main+"-"+control]
        gates[key+"-"+control] = dict(delta=a["delta_pp"],lower=a["adjusted_lower_pp"],
                      passed=bool((minimum is None or a["delta_pp"]>=minimum) and a["adjusted_lower_pp"]>margin))
    markers = [read(out/f"{i:05d}.ok") for i in range(cfg["shards"])]
    return dict(panel=name,chosen=main,alpha_per_test=tail,seal=sha(out/"seal.json"),
                groups=len(groups),episodes=n,ticks=ticks,donors=donors,regimes=details,
                contrasts=contrasts,gates=gates,passed=sum(x["passed"] for x in gates.values()),
                methods=cfg["arms"],interventions=assignments,shard_seconds=sum(a["seconds"] for a in markers),
                max_worker_bytes=max(a["system"]["peak_bytes"] for a in markers))


if __name__=="__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("name",choices=LOCKED)
    cli.add_argument("--runs",type=Path,default=ROOT/"reports/runs")
    cli.add_argument("--out",type=Path,default=ROOT/".work/analysis")
    args = cli.parse_args()
    if not on_power():
        raise SystemExit("connect AC for full locked scoring")
    from .independent import recount
    folder = args.runs/args.name
    independent = recount(folder)
    save(args.out/(args.name+"-independent.json"),independent)
    score = outcomes(folder,independent)
    save(args.out/(args.name+".json"),score)
    print(score["panel"],score["episodes"],score["gates"])
