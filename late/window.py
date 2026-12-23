"""Independent review of raw observation tapes using strings and occurrence times.

The review reconstructs the first search opportunity on the original path.
Absolute times and positions are used only for forensic annotations.
"""
from bench.independent import require
from cycle.independent import TURN

OPPOSITE=dict(zip("NSWE","SNEW"))
INNER=(6,7,8,11,12,13,16,17,18)
EXITS=dict(zip("NSWE",(7,17,11,13)))


def opportunity(path,patches,rule):
    full=rule.startswith("full-")
    capacity=3 if full else 6
    # key -> (most recent time, {command: last attempt time})
    history={}
    count=0
    previous=None
    fourth=None
    for i,(proposal,patch) in enumerate(zip(path,patches,strict=True)):
        if patch[-4:]!=bytes(4):
            count+=1
            if count==4:
                fourth=i
        walls=patch[3:100:4]
        if 191 in walls:
            history.clear()
            previous=None
            continue
        key=walls if full else bytes(walls[j] for j in INNER)
        exits=[cmd for cmd,p in EXITS.items() if not walls[p]]
        if len(exits)>=3:
            time,attempts=history.get(key,(None,{}))
            if (count==4 and not any(patch[100:200]) and time is not None and previous!=key
                    and (rule.endswith("-any") or proposal in attempts)):
                candidates=[cmd for cmd in exits if cmd!=proposal]
                order=[TURN[proposal],OPPOSITE[TURN[proposal]],OPPOSITE[proposal]]
                def rank(cmd):
                    return attempts.get(cmd,-1),cmd==OPPOSITE[path[i-1]],order.index(cmd)
                choice=min(candidates,key=rank)
                return dict(t=i,fourth=fourth,prior=time,selected=choice,proposal=proposal,
                            exits="".join(exits),tried="".join(sorted(attempts,key=attempts.get)),
                            untried=choice not in attempts,repeated=proposal in attempts,
                            same_full=walls==patches[time][3:100:4])
            attempts[proposal]=i
            history[key]=(i,attempts)
            if len(history)>capacity:
                del history[min(history,key=lambda k:history[k][0])]
        previous=key
    return None


def verify_late(arm,row,base,parent,window):
    new=window is not None and (parent["first"]<0 or window["t"]<parent["first"])
    first=window["t"] if new else parent["first"]
    changed=next((i for i,(a,b) in enumerate(zip(base["path"],row["path"])) if a!=b),-1)
    require(first==row["first"]==changed and row["cost"]==int(first>=0),"search trigger or charge")
    if not new:
        require(parent["trace"]==row["trace"] and row["reason"]==parent["reason"],"changed early path")
    else:
        a=window["selected"] if arm[1]=="L" else TURN[base["path"][first]]
        require(row["reason"]=="late" and row["path"][first]==a,"search reason or command")
    return new
