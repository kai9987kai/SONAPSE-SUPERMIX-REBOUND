"""Warm single-worker policy latency. No engine side channels or action feedback."""
from collections import defaultdict
from pathlib import Path
import argparse
import time
import sys
import numpy as np
from src.controller import Navigator
from .history import fixtures,worlds
from .agent_run import run
from .files import ROOT, save, system, read
from src.guard import EMPTY, advance


def summarize(t):
    return dict(n=len(t),**{f"p{q}_us":float(np.percentile(t,q))/1000 for q in (50,90,95,99,100)})


def measure():
    series = defaultdict(list)
    h = read(ROOT/"reports/development.json")["threshold"]
    agents = {name:Navigator(name,h) for name in ("M0","C0","C1","M1","C2")}
    if (ROOT/"configs/selector.json").exists() and read(ROOT/"configs/selector.json")["eligible"]:
        from .learn import learned_factory
        agents["C3"]=learned_factory("C3",h)
    start = time.perf_counter()
    for g,d,r in fixtures():
        for name,p in agents.items():
            row,events,_ = run(worlds.Timeline(g,r),d,name,h,trace=True,factory=lambda a,b:p)
            frames = [bytes.fromhex(f["obs"]) for f in events]
            for rep in range(5):
                p.reset(bytes.fromhex(row["packet"]))
                for obs,f in zip(frames,events):
                    then = time.perf_counter_ns()
                    decision = p.step(obs)
                    now = time.perf_counter_ns()
                    if decision.action!=f["action"]:
                        raise ValueError("timing replay drift")
                    if rep:
                        series[name].append(now-then)
                if name=="C1":
                    state = EMPTY
                    for obs,f in zip(frames,events):
                        then = time.perf_counter_ns()
                        dec = advance(state,obs,f["proposal"],f["shadow"],h)
                        now = time.perf_counter_ns()
                        state = dec.state
                        if rep:
                            series["guard_only"].append(now-then)
    return dict(ticks={k:summarize(v) for k,v in series.items()},environment=system(),
                extra_python_state_bytes=sys.getsizeof(EMPTY),seconds=time.perf_counter()-start,
                units="microseconds per tick, one warm + four measured, five historical fixtures")


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out",type=Path)
    args = parser.parse_args()
    result = measure()
    if args.out:
        save(args.out,result)
    print(result)
