"""Extra conformance check over reachable histories up to the mission horizon.

The guard reads a valid patch by equality and pickup status. Number old
patches by order of occurrence within each pickup class. Each next patch must
match one of the most recent three, or be new within that class. A missing
wall discards the window. No action labels or counters are identified with
each other. One transition per reachable canonical state and input class is
enough because the implementation carries no absolute time.
"""
from collections import Counter, deque
from functools import lru_cache
from pathlib import Path
from struct import pack
import argparse

from bench.files import ROOT, save, sha
from .guard import advance

UNKNOWN=-1
TURNS=(2,3,1,0)


@lru_cache(None)
def sample(label):
    # Minimal canonical representatives of distinct equality classes.
    vals=[0]*55
    if label==UNKNOWN:
        vals[0]=-1
    else:
        vals[0]=(label>>1)&1
        vals[1]=(label>>2)&1
        vals[54]=label&1
    return pack("<55f",*vals)


def frame(label,proposal):
    return ((label>>1)|((label&1)<<50)).to_bytes(7,"little")+bytes([proposal])


def encode(history, count, spent, alternating):
    a=frame(*history[-1]) if history else bytes(8)
    b=frame(*history[-2]) if len(history)>=2 else bytes(8)
    return a+bytes([count,int(spent)])+b+bytes([alternating])


def rename(history):
    names=[{},{}]
    labels=[]
    for token,command in history:
        sign=token&1
        old=names[sign]
        labels.append((old.setdefault(token,2*len(old)+sign),command))
    return tuple(labels)


def classes(history):
    active={token for token,_ in history}
    for sign in (0,1):
        active.add(2*sum(1 for token in active if token%2==sign)+sign)
    return [UNKNOWN,*sorted(active)]


def literal(seq):
    for length in range(len(seq),0,-1):
        part=seq[-length:]
        if any(token&1 for token,_ in part):
            continue
        if length>=2 and (part[0][0]==part[1][0] or part[0][1]==part[1][1]):
            continue
        if part[2:]==part[:-2]:
            return length
    return 0


def check(mode,horizon=60):
    if mode not in ("either","cycle") or not 1<=horizon<=60:
        raise ValueError("invalid automaton request")
    initial=((),0,0,0)
    queue=deque([(initial,0)])
    seen={initial}
    outcomes=Counter()
    depths=Counter()
    while queue:
        (history,count,spent,alternating),depth=queue.popleft()
        depths[str(depth)]+=1
        if depth==horizon:
            continue
        state=encode(history,count,spent,alternating)
        for token in classes(history):
            for action in range(4):
                result=advance(state,sample(token),action,mode)
                if token==UNKNOWN:
                    window=()
                    streak=suffix=0
                    reason="unknown"
                else:
                    current=token,action
                    window=history+(current,)
                    streak=count+1 if history and history[-1]==current else 1
                    suffix=literal(window)
                    flat=len(window)==4 and len(set(window))==1
                    reason=("spent" if spent else "cycle" if suffix==4 else
                            "repeat" if mode=="either" and flat else "wait")
                fired=reason in ("cycle","repeat")
                paid=int(spent or fired)
                issued=TURNS[action] if fired else action
                target=encode(window,streak,paid,suffix)
                if result!=(target,issued,reason) or (spent and issued!=action):
                    raise ValueError((mode,depth,history,state,token,action,result,target,issued,reason))
                outcomes[reason]+=1
                next_state=rename(window[-3:]),streak,paid,suffix
                if next_state not in seen:
                    seen.add(next_state)
                    queue.append((next_state,depth+1))
    return dict(depth=horizon,classes=len(seen),transitions=sum(outcomes.values()),
                first_reach_depth=depths,events=outcomes)


def verify():
    paths=("cycle/guard.py","src/guard.py","cycle/automaton.py")
    results={mode:check(mode) for mode in ("cycle","either")}
    return dict(sources={path:sha(ROOT/path) for path in paths},modes=results,
                assumption="Only patch equality, pickup and missing flags enter the transition after decoding.",
                scope="Representative well-formed inputs over abstract patches. No exhaustive float or binary certification.")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path)
    args=p.parse_args()
    data=verify()
    if args.out:
        save(args.out,data)
    for mode,row in data["modes"].items():
        print(mode,row["classes"],row["transitions"],row["events"])
