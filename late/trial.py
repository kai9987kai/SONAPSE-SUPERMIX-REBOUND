"""Identical factual rollouts using the existing PARALLAX donor and receiver meter."""
from functools import partial
from bench.agent_run import run
from bench.layout import regimes
from .boards import restore
from .policy import factory, NEW as TELEMETRY
from .basis import GRID
from parallax.runner import deploy
from parallax.worlds import Timeline

EVENTS=("wait","unknown","spent","repeat","cycle","late")
EXPAND={0:bytes(4),63:bytes.fromhex("0000803f"),191:bytes.fromhex("000080bf")}


def encode_frames(buf,label,rule,result,steps):
    """Store lossless inputs for later native checks. Keep expected outputs outside the policy."""
    buf.extend(bytes.fromhex(result["packet"])+bytes((1 if label[0]=="M" else 2,
               1 if label[1]=="L" else 2,1+GRID.index(rule),len(steps))))
    for f in steps:
        raw=bytes.fromhex(f["obs"])
        tags=raw[3::4]
        if len(raw)!=220 or b"".join(map(EXPAND.__getitem__,tags))!=raw:
            raise ValueError("not a canonical observation")
        code=f["action"]+4*EVENTS.index(f["reason"])
        details=bytes((code,f["proposal"],f["shadow"],f["calls"],f["probe"],f["active"],
                       f["local"] if f["active"] else 255,f["donor"] if f["active"] else 255,
                       f["revoked"],f["mask"] is not None))
        row=tags+details+bytes.fromhex(f["state"])
        if len(row)!=97:
            raise ValueError("wrong serialized size")
        buf.extend(row)


def compare(arms,selected):
    if arms["C1"]["first"]!=arms["C2"]["first"]:
        raise ValueError("original timing mismatch")
    for name,row in arms.items():
        base=arms[name[0]+"0"]
        if row["cost"] not in (0,1) or row["cost"]!=int(row["first"]>=0):
            raise ValueError("intervention budget")
        if not row["cost"] and row["trace"]!=base["trace"]:
            raise ValueError("unexpected no-trigger change")
        if row["first"]>=0:
            t=row["first"]
            if row["path"][:t]!=base["path"][:t] or row["path"][t]==base["path"][t]:
                raise ValueError("first change drift")
    for prefix in ("C","M"):
        parent=arms[prefix+"X"]
        for suffix in ([""] if selected else ["."+rule for rule in GRID]):
            late=arms[prefix+"L"+suffix]
            left=arms[prefix+"F"+suffix]
            if (late["first"],late["reason"])!=(left["first"],left["reason"]):
                raise ValueError("late timing mismatch")
            if late["reason"]!="late":
                if not late["trace"]==left["trace"]==parent["trace"]:
                    raise ValueError("unexplained change from parent")
            else:
                t=late["first"]
                if parent["cost"] and parent["first"]<=t:
                    raise ValueError("early guard lost priority")
                if late["path"][t]==left["path"][t] and late["trace"]!=left["trace"]:
                    raise ValueError("same changed action but different continuation")


def evaluate(g,config,capture=None):
    w=restore(g)
    donor=deploy(g)
    results={}
    for r in regimes(g):
        tl=Timeline(g,r,w)
        arms={}
        for label in config["arms"]:
            arm,_,variant=label.partition(".")
            rule=variant or config["choice"]
            traced=capture is not None and arm in TELEMETRY
            row=run(tl,donor,arm,4,trace=traced,factory=partial(factory,rule=rule))
            if traced:
                row,events,_=row
                encode_frames(capture,arm,rule,row,events)
            arms[label]=row
        compare(arms,config["choice"])
        results[r]=arms
    return dict(id=g["id"],donor=donor,walls=["".join("#" if v else "." for v in s) for s in w.walls],
                start=w.start,resources=sorted(w.res0),results=results)
