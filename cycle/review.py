"""Offline audit of the cycle extension without the upstream simulator or model.

Join sealed receipts to the nine-arm allocations. Check registered decisions,
calculate bootstrap sensitivity by convolution and validate all diagnostic
branches using the independent physical simulator.
"""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import struct

import numpy as np
from bench.files import ROOT, canonical, digest, read, save, sha, on_power
from bench.independent import packets, physics, observe, require, check_board
from release.review import law, lower_mean

HERE = ROOT / "cycle"
REPORT = HERE / "reports"
CONFIG = HERE / "configs"
NEW = ("CX", "MX", "CY", "MY")
DIAGNOSTICS = ("CX", "MX")


def close(a, b, why, tol=1e-8):
    require(abs(a-b) <= tol, why)


def bound(families, tail, limit, scale=1):
    """Integer device totals preserve the full support of the interaction."""
    mass = np.ones(1)
    offset = n = clusters = net = 0
    corrected = 0.
    sparse = False
    sizes = set()
    support = {}
    for name, devices in sorted(families.items()):
        sizes.update(len(row) for row in devices.values())
        require(len(sizes)==1 and min(sizes)>0, "unequal replication")
        k = next(iter(sizes))
        a = [sum(row) for row in devices.values()]
        require(max(map(abs,a)) <= scale*k, "effect out of range")
        m = len(a)
        n += m*k
        net += sum(a)
        clusters += m
        shift, p = law(a)
        offset += shift
        mass = np.convolve(mass,p)
        pos = [v for v in a if v>0]
        neg = [-v for v in a if v<0]
        sparse |= min(len(pos),len(neg)) < limit
        support[name] = dict(n=m,positive=len(pos),negative=len(neg))
        q = tail/(2*len(families))
        lower = lower_mean(sum(pos)/(k*scale*m),m,q)
        upper = 1-lower_mean(1-sum(neg)/(k*scale*m),m,q)
        corrected += m*scale*(lower-upper)
    require(n>0,"empty trial")
    close(sum(mass),1,"mass error")
    close(offset+float(mass @ np.arange(len(mass))),net,"center error",1e-6)
    cdf = mass.cumsum()
    def quantile(q):
        return 100*(offset+int(np.searchsorted(cdf,q)))/n
    raw, guard = quantile(tail), 100*corrected/clusters
    return dict(n=n,clusters=clusters,net=net,point=100*net/n,sparse=sparse,support=support,
                percentile95=[quantile(.025),quantile(.975)],lower_bootstrap=raw,
                finite=guard,lower=min(raw,guard) if sparse else raw)


def verify_branch(entry, g, item, r, arm):
    """Verify the decision prefix, cost and observable result of each branch."""
    results = item["results"][r]
    base = results[arm[0]+"0"]
    prior = results["C2" if arm=="CX" else "M1"]
    chosen = results[arm]
    t = chosen["first"]
    require(chosen["reason"]=="cycle" and 3<=t<60 and t==entry["first"], "wrong event")
    require(prior["first"]==entry["repeat_at"] and entry["prior_won"]==prior["win"] and
            (prior["first"]<0 or prior["first"]>t), "earlier intervention")
    proposed, action = base["path"][t], chosen["path"][t]
    require(proposed==entry["proposed"] and action==entry["chosen"] and proposed!=action,
            "wrong actions")
    require(g["family"]==entry["family"] and entry["regime"]==("transfer" if g.get("transfer") else r)
            and entry["arm"]==arm and entry["group"]==g["id"] and entry["condition"]==r,
            "wrong branch identity")
    require(set(entry["paths"])==set("NSWE"), "missing branch")
    sensor = observe(g,r,item)
    for letter, case in entry["paths"].items():
        require(case["path"][:t+1]==base["path"][:t]+letter, "different history")
        require(case["cost"]==int(letter!=proposed), "different cost")
        patches = []
        physics(sensor,item,case,arm,patches)
        buf = bytearray.fromhex(case["packet"])
        for j, patch in enumerate(patches[:t+1]):
            prev = case["path"][j-1] if j else ""
            buf.extend(patch[:200])
            buf.extend(struct.pack("<4f",*(float(prev==a) for a in "NSWE")))
            buf.extend(patch[200:])
        buf.extend(base["path"][:t].encode())
        require(digest(buf)==entry["prefix"], "mismatched public prefix")
    require(entry["paths"][proposed]["trace"]==base["trace"] and
            entry["paths"][action]["trace"]==chosen["trace"], "factual divergence")
    best = max(row["win"] for row in entry["paths"].values())
    return dict(first=1,actual=chosen["win"],prior=prior["win"],best=best,all_fail=1-best,
                additional_over_prior=max(0,best-prior["win"]))


def assignments(panel, cfg):
    path = CONFIG/f"{panel}.jsonl.gz"
    split = read(CONFIG/"splits.json")["panels"][panel]
    raw = gzip.decompress(path.read_bytes())
    require(cfg["split"]==sha(path) and digest(raw)==split["logical"],"changed assignment")
    return map(json.loads,raw.splitlines())


def decisions(design, summary, paired, samples, interaction):
    a = design["analysis"]
    tests = a["tests"]
    explanations = a["secondary_only"]
    alpha = a["alpha"]/len(tests)/len(a["panels"])
    close(alpha,summary["alpha_per_test"],"wrong alpha allocation")
    require({row[-1] for row in tests}==set(summary["gates"]),"missing gate")
    reviewed = {}
    for key, contrast, minimum, margin, name in tests:
        est = summary["contrasts"][key][contrast]
        is_interaction = contrast=="interaction"
        calc = bound(samples[key,contrast],alpha,a["sparse_sign_min"],2 if is_interaction else 1)
        if is_interaction:
            require(est["difference_counts"]==dict(interaction),"interaction bins")
        else:
            for field,value in paired[key,contrast].items():
                require(est[field]==value,"wrong paired tally")
        require(all(est[k]==calc[k] for k in ("n","clusters","sparse","support")),"device support")
        close(calc["point"],est["delta_pp"],"different point")
        close(calc["finite"],est["finite_lower_pp"],"different finite guard")
        lower = est["bootstrap_lower_pp"]
        if calc["sparse"]:
            lower = min(lower,calc["finite"])
        close(lower,est["adjusted_lower_pp"],"sparse safeguard")
        point_ok = minimum is None or calc["point"]>=minimum
        actual = point_ok and lower>margin
        exact = point_ok and calc["lower"]>margin
        row = summary["gates"][name]
        require(row==dict(regime=key,contrast=contrast,delta=calc["point"],lower=est["adjusted_lower_pp"],
                          min_point=minimum,margin=margin,passed=actual,required=name not in explanations),
                "different gate "+name)
        reviewed[name] = dict(**calc,locked_lower=est["adjusted_lower_pp"],passed=actual,
                              convolution_passed=exact,agrees=exact==actual)
    required = [r["passed"] for k,r in reviewed.items() if k not in explanations]
    require((summary["passes"],summary["required"],summary["eligible"])==
            (sum(required),len(required),all(required)), "wrong eligibility")
    return reviewed


def verify_markers(folder, cfg, replay, totals, native, targets):
    marks = [read(folder/f"{i:05d}.ok") for i in range(cfg["shards"])]
    require(replay["complete"] and replay["blocks"]==len(marks) and
            replay["rows"]==digest(canonical([m["logical"] for m in marks])), "replay mismatch")
    keys = ("new_episodes","new_ticks","new_turns")
    require([x["start"] for x in native["batches"]]==list(range(0,len(marks),16)), "native grouping")
    for b in native["batches"]:
        group = marks[b["start"]:b["start"]+16]
        require(set(b["elapsed"])==targets and min(b["elapsed"].values())>0, "target coverage")
        for k in keys:
            require(sum(x[k] for x in group)==b[k], "target batch count")
    for k in keys:
        require(sum(m[k] for m in marks)==native[k]==totals[k]==replay[k], "native coverage")
    return marks


def check_direction_count(data, base, tally, expected, n):
    fields = ("first","actual","prior","best","all_fail","additional_over_prior")
    values = {k:tally[k] for k in fields}
    values.update(n=n,net_fixed=tally["actual"]-tally["prior"],best_forced_net=tally["best"]-tally["prior"],
                  max_gain_with_deferral_pp=100*tally["additional_over_prior"]/n)
    require(data==values,"wrong direction totals")
    require(base["cycle_first"]["n"]==tally["first"]==expected["n"] and
            base["ceiling_wins"]==expected["ceiling"] and base["cycle_first"]["rescues"]==expected["gains"]
            and base["cycle_first"]["losses"]==expected["harms"],"reach mismatch")
    close(100*expected["ceiling"]/n,base["timing_ceiling_pp"],"reach bound")


def verify_panel(panel, design, conformance):
    folder = REPORT/"runs"/panel
    seal = sha(folder/"seal.json")
    cfg = read(folder/"plan.json")
    summary = read(REPORT/f"{panel}.json")
    recount = read(REPORT/f"{panel}-independent.json")
    replay = read(REPORT/f"{panel}-replay.json")
    directions = read(REPORT/f"{panel}-directions.json")
    native = conformance["panels"][panel]
    require(cfg["lock"]==sha(CONFIG/"freeze.json") and cfg["name"]==panel and
            cfg["arms"]==design["arms"] and cfg["design"]==summary["design"]==sha(HERE/"design.json"),
            "incorrect plan")
    for path,h in cfg["sources"].items():
        require(sha(ROOT/path)==h,"source mismatch "+path)
    require(all(data["seal"]==seal for data in (summary,recount,replay,directions,native)), "wrong seal")
    require(summary["panel"]==recount["panel"]==panel, "incorrect panel")
    path = REPORT/f"{panel}-directions.jsonl.gz"
    require(directions["data"]==sha(path) and directions["post_score"] and not directions["deployable"],
            "direction archive")
    with gzip.open(path) as f:
        branches = [json.loads(line) for line in f]
    by_id = {(entry["group"],entry["condition"],entry["arm"]):entry for entry in branches}
    require(len(branches)==directions["opportunities"]==len(by_id) and
            len(branches)*4==directions["continuations"], "duplicate record")
    samples = defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    paired = defaultdict(Counter)
    counts = defaultdict(Counter)
    options = defaultdict(Counter)
    reached = defaultdict(Counter)
    interaction, totals, sizes = Counter(), Counter(), Counter()
    tests = defaultdict(list)
    for key,contrast,*_ in design["analysis"]["tests"]:
        tests[key].append(contrast)
    details = {(x["group"],x["regime"],x["arm"]):x for x in recount["events"]}
    require(len(details)==len(recount["events"]),"duplicate event")
    for g,item in zip(assignments(panel,cfg),packets(folder,cfg),strict=True):
        if not g["id"]%512 and not on_power():
            raise RuntimeError("use AC for the full review")
        require(g["id"]==item["id"] and g["split"]==panel, "origin")
        check_board(g,item)
        totals["groups"] += 1
        for r,arms in item["results"].items():
            k = "transfer" if g["transfer"] else r
            require(set(arms)==set(design["arms"]),"unknown arm")
            wins = {arm:row["win"] for arm,row in arms.items()}
            require(set(wins.values())<={0,1},"invalid outcome")
            sizes[k] += 1
            totals["tasks"] += 1
            totals["episodes"] += len(arms)
            totals["ticks"] += sum(x["steps"] for x in arms.values())
            for arm,row in arms.items():
                require(row["cost"] in (0,1) and row["cost"]==int(row["first"]>=0)
                        and len(row["path"])==row["steps"]<=60, "budget")
                if arm in NEW:
                    totals["new_episodes"] += 1
                    totals["new_ticks"] += row["steps"]
                    totals["new_turns"] += row["cost"]
                keys = [k,k+"_"+g["family"]] if r=="structured" else [k]
                for name in keys:
                    counts[name,arm].update(n=1,won=row["win"],ticks=row["steps"],pickups=row["pickups"],
                                            fired=row["cost"],hits=row["hits"],calls=row["calls"])
                if arm in DIAGNOSTICS:
                    old = "C2" if arm=="CX" else "M1"
                    if row["cost"]:
                        detail = details.pop((g["id"],k,arm))
                        require(detail["first"]==row["first"] and detail["won"]==row["win"] and
                                detail["old_won"]==wins[old] and detail["reason"]==row["reason"],
                                "diagnostic event")
                    if row["reason"]=="cycle":
                        entry = by_id.pop((g["id"],r,arm))
                        options[k,arm].update(verify_branch(entry,g,item,r,arm))
                        reached[k,arm].update(n=1,ceiling=1-wins[old],gains=int(row["win"]>wins[old]),
                                              harms=int(row["win"]<wins[old]))
                    else:
                        require(row["trace"]==arms[old]["trace"], "unexpected timing divergence")
            for name in tests[k]:
                if name=="interaction":
                    delta = wins["CX"]-wins["C2"]-wins["MX"]+wins["M1"]
                    interaction[str(delta)] += 1
                else:
                    left,right = (wins[x] for x in name.split("-"))
                    delta = left-right
                    paired[k,name].update(n=1,left=left,right=right,rescues=int(delta>0),
                                          ties=int(delta==0),losses=int(delta<0))
                samples[k,name][g["family"]][g["cluster"]].append(delta)
    require(not by_id and not details, "extra branch or trigger")
    require(sizes==dict(structured=8192,transfer=1024,healthy=4096,persistent=1536,
                        random=1536,scene=1536,missing=192),"wrong denominators")
    for (name,arm),tally in counts.items():
        source = summary["regimes"][name][arm]
        require(all(source["counts"][k]==v for k,v in tally.items()),"aggregate metrics")
        close(source["success_pct"],100*tally["won"]/tally["n"],"completion")
    for k,n in sizes.items():
        for arm in DIAGNOSTICS:
            check_direction_count(directions["counts"][k][arm],summary["reach"][k][arm[0]],
                                  options[k,arm],reached[k,arm],n)
    for k,v in totals.items():
        require(recount[k]==v, "recount "+k)
        if k!="tasks":
            require(replay[k]==v, "replay "+k)
        if k in ("tasks","episodes","ticks"):
            require(summary[k]==v,"scorer "+k)
    gate_check = decisions(design,summary,paired,samples,interaction)
    marks = verify_markers(folder,cfg,replay,totals,native,set(conformance["engines"]))
    require(max(m["system"]["peak_bytes"] for m in marks)==summary["max_worker_bytes"],"worker size")
    max_bytes = max(replay["max_worker_bytes"],summary["max_worker_bytes"])
    return dict(seal=seal,**totals,opportunities=len(branches),continuations=4*len(branches),
                max_worker_bytes=max_bytes,worker_pass=max_bytes<design["analysis"]["peak_worker_mib"]*2**20,
                gates=gate_check,unchanged=sum(row["agrees"] for row in gate_check.values()),
                required_passed=summary["passes"],eligible=summary["eligible"])


def verify_inputs():
    design = read(HERE/"design.json")
    lock = read(CONFIG/"freeze.json")
    h = lock.pop("commitment")
    require(digest(canonical(lock))==h and lock["design"]==design, "commitment")
    for path,expected in lock["files"].items():
        require(sha(ROOT/path)==expected,"changed prospective source "+path)
    require(read(ROOT/"configs/freeze.json")["commitment"]==design["parent_lock"],"parent study")
    timing = read(REPORT/"timing.json")
    worst = max(timing["ticks"][arm]["p95_us"] for arm in design["arms"])
    return design,h,worst


def review():
    design,h,worst = verify_inputs()
    conf = read(REPORT/"conformance.json")
    smoke = read(REPORT/"conformance-smoke.json")
    require(conf["complete"] and conf["commitment"]==h and
            conf["state_bytes"]==design["guard_bytes"] and conf["state_bytes"]<=32,"native commitment")
    for key in ("checkpoint","vector_sha256","vectors","sources"):
        require(conf[key]==smoke[key],"changed implementation "+key)
    targets = {"arm64","arm64-ubsan","x64","x64-ubsan","wasm"}
    require(set(conf["engines"])==targets, "native targets")
    for k in targets:
        require(conf["engines"][k]["sha256"]==smoke["engines"][k]["sha256"],"binary drift")
    panels = {}
    for panel in design["analysis"]["panels"]:
        panels[panel] = verify_panel(panel,design,conf)
        print(panel,"reviewed",panels[panel]["unchanged"],"of",len(panels[panel]["gates"]),
              "decisions unchanged by convolution",flush=True)
    engineering = all(p["worker_pass"] for p in panels.values()) and worst<design["analysis"]["p95_us"]
    return dict(commitment=h,panels=panels,targets=sorted(targets),max_p95_us=worst,
                engineering_pass=engineering,statistical_pass=all(p["eligible"] for p in panels.values()),
                convolution="Sensitivity only. The locked Monte Carlo decisions are retained.")


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out",type=Path)
    args = p.parse_args()
    results = review()
    if args.out:
        save(args.out,results)
    print("Statistical gates",results["statistical_pass"],"engineering",results["engineering_pass"])
