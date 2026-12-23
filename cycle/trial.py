"""Identical factual rollouts using the existing PARALLAX donor and receiver meter."""
from bench.agent_run import run
from bench.layout import regimes
from .boards import restore
from .policy import factory
from parallax.runner import deploy
from parallax.worlds import Timeline

NEW=("CX","MX","CY","MY")
EVENTS=("wait","unknown","spent","repeat","cycle")
EXPAND={0:bytes(4),63:bytes.fromhex("0000803f"),191:bytes.fromhex("000080bf")}


def encode_frames(buf,label,result,steps):
    """Store lossless inputs for later native checks. Keep expected outputs outside the policy."""
    buf.extend(bytes.fromhex(result["packet"])+bytes((1 if label[0]=="M" else 2,
               1 if label[1]=="X" else 2,4,len(steps))))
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
        if len(row)!=84:
            raise ValueError("wrong serialized size")
        buf.extend(row)


def compare(arms):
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
    for prefix,old in (("C","C2"),("M","M1")):
        both=arms[prefix+"X"]
        candidates=[(arms[k]["first"],k) for k in (old,prefix+"Y") if arms[k]["cost"]]
        if len(candidates)==2 and candidates[0][0]==candidates[1][0]:
            raise ValueError("exclusive predicates")
        t,chosen=min(candidates,default=(-1,prefix+"0"))
        cause="none" if t<0 else ("repeat" if chosen==old else "cycle")
        if (both["trace"],both["first"],both["reason"])!=(arms[chosen]["trace"],t,cause):
            raise ValueError("trigger competition mismatch")


def evaluate(g,config,capture=None):
    w=restore(g)
    donor=deploy(g)
    results={}
    for r in regimes(g):
        tl=Timeline(g,r,w)
        arms={}
        for label in config["arms"]:
            traced=capture is not None and label in NEW
            row=run(tl,donor,label,4,trace=traced,factory=factory)
            if traced:
                row,events,_=row
                encode_frames(capture,label,row,events)
            arms[label]=row
        compare(arms)
        results[r]=arms
    return dict(id=g["id"],donor=donor,walls=["".join("#" if v else "." for v in s) for s in w.walls],
                start=w.start,resources=sorted(w.res0),results=results)
