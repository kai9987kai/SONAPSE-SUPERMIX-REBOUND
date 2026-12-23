"""Single-process CPU timing with factual commands and a fixed historical workload."""
from functools import partial
import time
import sys
from collections import defaultdict
from bench.history import fixtures
from bench.agent_run import run
from bench.files import system, on_power, save
from bench.timing import summarize
from .common import STUDY, REPORT
from .guard import advance, EMPTY
from .policy import factory as configured
from .basis import choice
from parallax.worlds import Timeline


def measure():
    if not on_power():
        raise RuntimeError("connect mains power for timing")
    records=defaultdict(list)
    rule=choice()
    factory=partial(configured,rule=rule)
    start=time.perf_counter()
    for g,d,r in fixtures():
        for name in STUDY["arms"]:
            controller=factory(name,4)
            result,events,_=run(Timeline(g,r),d,name,4,trace=True,factory=factory)
            inputs=[bytes.fromhex(e["obs"]) for e in events]
            for i in range(5):
                controller.reset(bytes.fromhex(result["packet"]))
                for obs,ev in zip(inputs,events,strict=True):
                    a=time.perf_counter_ns()
                    decision=controller.step(obs)
                    elapsed=time.perf_counter_ns()-a
                    if decision.action!=ev["action"] or decision.state.hex()!=ev["state"]:
                        raise ValueError("timing decision drift")
                    if i:
                        records[name].append(elapsed)
                if name=="CL":
                    state=EMPTY
                    for obs,ev in zip(inputs,events,strict=True):
                        a=time.perf_counter_ns()
                        d2=advance(state,obs,ev["proposal"],rule)
                        elapsed=time.perf_counter_ns()-a
                        state=d2.state
                        if state.hex()!=ev["state"]:
                            raise ValueError("standalone state drift")
                        if i:
                            records["transition"].append(elapsed)
    if not on_power():
        raise RuntimeError("incomplete mains timing")
    return dict(choice=rule,ticks={k:summarize(v) for k,v in records.items()},host=system(),
                seconds=time.perf_counter()-start,state_bytes=len(EMPTY),python_bytes=sys.getsizeof(EMPTY),
                protocol="five historical fixtures, one warm and four timed tapes, microseconds")


if __name__=="__main__":
    data=measure()
    save(REPORT/"timing.json",data)
    print(data["ticks"]["CL"],data["ticks"]["transition"])
