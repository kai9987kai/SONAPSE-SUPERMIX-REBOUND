"""Descriptive reach of the locked predicate on factual CX and MX paths.

A separate diagnostic outside the study lock. No alternative action is tried.
For each nested condition count a mission once, at the first qualifying decision.
"""
import argparse
from collections import Counter, OrderedDict
from pathlib import Path

from bench.files import read, save, sha, on_power
from bench.independent import observe, packets, physics, require
from cycle.last_item import distances
from .common import CACHE, LOCKED, REPORT, load
from .diagnostic import walk

STAGES = ("four", "next", "free", "hidden", "junction", "changed", "seen", "retained", "tried")
LABELS = ("Fourth pickup", "Has a next decision", "Recovery still free",
          "Last item out of view", "At least three apparent exits", "Different preceding wall view",
          "Matching junction seen before", "Still in the three-key bank", "Proposal already tried")
OUTCOMES = ("won", "viable_timeout", "expired_timeout")


def first_hits(path, patches, fourth, parent_turn):
    """Track the first match for each prefix before the parent's intervention."""
    require(0 < fourth <= len(path) == len(patches), "invalid fourth pickup")
    times = {"four": fourth}
    if fourth < len(path):
        times["next"] = fourth
    stop = parent_turn if parent_turn >= 0 else len(path)
    previous = None
    all_keys = set()
    recent = OrderedDict()
    for t in range(stop):
        wall = patches[t][:100]
        junction = sum(wall[4*i:4*i+4] == bytes(4) for i in (7, 11, 13, 17)) >= 3
        if t >= fourth:
            tests = (True, not any(patches[t][100:200]), junction, wall != previous,
                     wall in all_keys, wall in recent, path[t] in recent.get(wall, ()))
            for stage, passed in zip(STAGES[2:], tests, strict=True):
                if not passed:
                    break
                times.setdefault(stage, t)
            if "tried" in times:
                break
        if junction:
            all_keys.add(wall)
            recent.setdefault(wall, set()).add(path[t])
            recent.move_to_end(wall)
            if len(recent) > 3:
                recent.popitem(last=False)
        previous = wall
    return times


def count(panel):
    run = REPORT/"runs"/panel
    cfg = read(run/"plan.json")
    seal = sha(run/"seal.json")
    scored = panel in LOCKED
    if scored:
        require(all((REPORT/f"{p}.json").exists() for p in LOCKED), "finish both scores first")
        require(cfg["choice"] == "full-return", "selected gate changed")
        score = read(REPORT/f"{panel}.json")
        require(score["seal"] == seal, "different score")
    out = {}
    for role in "CM":
        out[role] = dict(missions=0, fewer_than_four=0,
                         reached={s:Counter(dict.fromkeys(OUTCOMES, 0)) for s in STAGES},
                         feasible={s:0 for s in STAGES})
    for g,item in zip(load(panel), packets(run, cfg), strict=True):
        if g["id"] % 128 == 0:
            require(on_power(), "AC required")
        require(g["id"] == item["id"], "group order")
        if g["family"] not in ("row","column") or g["transfer"]:
            continue
        sensor = observe(g, "structured", item)
        arms = item["results"]["structured"]
        for role in "CM":
            old = arms[role+"X"]
            new = arms[role+"L"+("" if scored else ".full-return")]
            dest = out[role]
            dest["missions"] += 1
            expected = new["first"] if new["reason"] == "late" else None
            if old["pickups"] < 4:
                require(expected is None and not old["win"], "early timing")
                dest["fewer_than_four"] += 1
                continue
            patches = []
            physics(sensor, item, old, role+"X", patches)
            pos, fourth, target = walk(item, old["path"])
            require(fourth and fourth <= 60 and (fourth == 60 or
                    (any(patches[fourth][-4:]) and sum(any(p[-4:]) for p in patches[:fourth+1]) == 4)),
                    "observed fourth pickup")
            d = distances(item["walls"], target)
            at_four = fourth + d[pos[fourth]] <= 60
            require(at_four or not old["win"], "infeasible win")
            cohort = "won" if old["win"] else ("viable_timeout" if at_four else "expired_timeout")
            hits = first_hits(old["path"], patches, fourth, old["first"])
            require(hits.get("tried") == expected, "different late eligibility")
            for stage,t in hits.items():
                dest["reached"][stage][cohort] += 1
                if cohort == "viable_timeout" and t + d[pos[t]] <= 60:
                    dest["feasible"][stage] += 1
    for role, dest in out.items():
        reached = dest["reached"]
        require(dest["fewer_than_four"] + sum(reached["four"].values()) == dest["missions"], "population")
        series = [list(reached[s].values())+[dest["feasible"][s]] for s in STAGES]
        require(all(y<=x for a,b in zip(series,series[1:]) for x,y in zip(a,b,strict=True)), "nested stages")
        if scored:
            ref = score["reach"]["structured"][role]
            last = reached["tried"]
            require(ref["n"] == dest["missions"] and
                    ref["misses_old"] == dest["missions"]-reached["four"]["won"] and
                    ref["late_first"]["n"] == sum(last.values()) and
                    ref["ceiling_wins"] == last["viable_timeout"]+last["expired_timeout"],
                    "score disagreement")
    return dict(panel=panel, seal=seal, registered=False, primary_only=True, rule="full-return", parents=out)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("panel",choices=("smoke","development",*LOCKED))
    p.add_argument("--out",type=Path,default=CACHE/"diagnostic")
    args=p.parse_args()
    data=count(args.panel)
    save(args.out/f"{args.panel}-coverage.json",data)
    print(args.panel, data["parents"]["C"])
