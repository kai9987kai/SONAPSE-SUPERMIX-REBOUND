"""Descriptive evaluator of static primary routes, outside the decision procedure.

Read only after the scores and forced continuations are sealed. No inference
or exploratory controller selection. Full map access belongs to this audit only.
"""
import argparse
from collections import Counter, defaultdict, deque
from functools import lru_cache
from pathlib import Path
from statistics import median

from bench.files import read, save, sha, on_power
from bench.independent import NAMES, DELTAS, require, packets
from .common import REPORT, LOCKED, CACHE
from .review import assignments


class Shortest:
    """Distance on the true board to collect a specified subset, in any order."""
    def __init__(self, walls, targets):
        self.walls=walls
        self.targets=tuple(map(tuple,targets))
        self.bits={p:1<<i for i,p in enumerate(self.targets)}
        self.full=(1<<len(self.targets))-1
        self.distance=[]
        for origin in self.targets:
            frontier=deque([origin])
            known={origin:0}
            while frontier:
                y,x=frontier.popleft()
                for dy,dx in DELTAS:
                    p=y+dy,x+dx
                    if p not in known and walls[p[0]][p[1]]==".":
                        known[p]=known[y,x]+1
                        frontier.append(p)
            self.distance.append(known)
        # Caching on this board alone avoids retaining all previously visited maps.
        @lru_cache(None)
        def finish(i,mask):
            if not mask:
                return 0
            return min(d[self.targets[i]]+finish(j,mask^(1<<j))
                       for j,d in enumerate(self.distance) if mask&(1<<j))
        self.finish=finish

    def minimum(self,pos,mask):
        if not mask:
            return 0
        return min(d[pos]+self.finish(i,mask^(1<<i))
                   for i,d in enumerate(self.distance) if mask&(1<<i))

    def step(self,pos,mask,command):
        dy,dx=DELTAS[NAMES.index(command)]
        y,x=pos[0]+dy,pos[1]+dx
        if self.walls[y][x]==".":
            pos=y,x
        return pos,mask & ~self.bits.get(pos,0)

    def states(self,start,path):
        states=[(tuple(start),self.full)]
        for command in path:
            states.append(self.step(*states[-1],command))
        return states

    def viable(self,states,t):
        return t+self.minimum(*states[t])<=60

    def boundary(self,states):
        # Feasibility cannot return after loss on a fixed board with uniform move cost.
        if not self.viable(states,0):
            return 0
        if self.viable(states,len(states)-1):
            return None
        lo=0
        hi=len(states)-1
        while lo+1<hi:
            mid=(lo+hi)//2
            if self.viable(states,mid):
                lo=mid
            else:
                hi=mid
        return hi


def suffix(path,states):
    """Shortest closing period of two identical complete terminal segments."""
    for p in range(1,len(path)//2+1):
        if (path[-2*p:-p]==path[-p:] and
                states[-1-2*p]==states[-1-p]==states[-1]):
            if len({s[0] for s in states[-p-1:]})==1:
                return "stationary"
            return "shuttle" if p==2 else "longer"
    return "no_match"


def quantiles(xs):
    if not xs:
        return dict(n=0,median=None,min=None,max=None)
    return dict(n=len(xs),median=median(xs),min=min(xs),max=max(xs))


def describe(name):
    report=read(REPORT/(name+".json"))
    post=read(REPORT/(name+"-directions.json"))
    root=REPORT/"runs"/name
    cfg=read(root/"plan.json")
    stamp=sha(root/"seal.json")
    require(stamp==report["seal"]==post["seal"],"not scored")
    tally=defaultdict(Counter)
    terminal=defaultdict(Counter)
    samples=defaultdict(lambda:defaultdict(list))
    regimes=Counter()
    case_count=0
    for g,item in zip(assignments(name,cfg),packets(root,cfg),strict=True):
        if not g["id"]%512 and not on_power():
            raise RuntimeError("use mains power")
        if g["transfer"] or g["family"] not in ("row","column"):
            continue
        rows=item["results"]["structured"]
        case_count+=1
        board=None
        for key,old in (("C","C2"),("M","M1")):
            base,chosen,prior=rows[key+"0"],rows[key+"X"],rows[old]
            if base["win"] and not chosen["cost"]:
                continue
            if board is None:
                board=Shortest(item["walls"],item["resources"])
            states=board.states(item["start"],base["path"])
            require(int(not states[-1][1])==base["win"] and 5-states[-1][1].bit_count()==base["pickups"],
                    "different trajectory")
            t=chosen["first"]
            if not base["win"]:
                end=board.boundary(states)
                require(end is not None,"unfinished but viable at expiry")
                kind=chosen["reason"]
                row=tally[key]
                row["misses"]+=1
                row["initially_impossible"]+=int(end==0)
                row[kind+"_misses"]+=1
                if kind=="none":
                    row["four_collected"]+=int(base["pickups"]==4)
                    terminal[key][suffix(base["path"],states)]+=1
                    samples[key]["unreached_first_infeasible_after"].append(end)
                    samples[key]["unreached_collected"].append(base["pickups"])
                    samples[key]["unreached_visited"].append(len({p for p,m in states}))
                else:
                    row["too_late_on_base_miss"]+=int(end<=t)
                    row["saved"]+=chosen["win"]
                    row["missed_after_turn"]+=1-chosen["win"]
                    samples[key]["reached_first_infeasible_after"].append(end)
            if t<0:
                continue
            reason=chosen["reason"]
            event=tally[key+"_"+reason]
            event["n"]+=1
            before=board.viable(states,t)
            new=board.step(*states[t],chosen["path"][t])
            after=t+1+board.minimum(*new)<=60
            keep=board.viable(states,t+1)
            require(not (chosen["win"] and not after) and not (after and not before),"invalid bound")
            event["late"]+=int(not before)
            event["turn_closed_last_route"]+=int(before and not after)
            event["proposal_closed_last_route"]+=int(before and not keep)
            event["solvable_after"]+=int(after)
            event["failed_despite_feasible_turn"]+=int(after and not chosen["win"])
            event["prior_miss"]+=1-prior["win"]
            event["prior_miss_still_feasible"]+=int(before and not prior["win"])
            event["prior_miss_feasible_after"]+=int(after and not prior["win"])
            event["prior_win_lost"]+=int(prior["win"]>chosen["win"])
            event["prior_win_lost_on_turn"]+=int(prior["win"]>chosen["win"] and not after)
            event["saved_vs_prior"]+=int(chosen["win"]>prior["win"])
            samples[key][reason+"_command"].append(t+1)
            samples[key][reason+"_slack_before"].append(60-t-board.minimum(*states[t]))
            regimes[reason]+=1
    require(case_count==8192,"primary denominator")
    result={}
    for k in ("C","M"):
        reach=report["reach"]["structured"][k]
        require(reach["misses"]==tally[k]["misses"] and
                reach["misses_unreached"]==tally[k]["none_misses"]==sum(terminal[k].values()),
                "unreached recount")
        for source,field in (("cycle","cycle_first"),("repeat","flat_first")):
            require(tally[k+"_"+source]["n"]==reach[field]["n"],"event recount")
        require(reach["ceiling_wins"]==tally[k+"_cycle"]["prior_miss"] and
                post["counts"]["structured"][k+"X"]["additional_over_prior"]<=
                tally[k+"_cycle"]["prior_miss_still_feasible"],"impossible counterfactual")
        result[k]=dict(base=tally[k],unreached_suffix=terminal[k],repeat=tally[k+"_repeat"],
                       cycle=tally[k+"_cycle"],distributions={v:quantiles(xs) for v,xs in samples[k].items()})
    return dict(panel=name,seal=stamp,primary=case_count,events=regimes,controllers=result,
                post_score=True,used_for_gates=False,static_only=True,
                note="An optimistic path with perfect knowledge and unlimited later choices. "
                     "No route, position or distance is sent to the policy.")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,default=CACHE/"diagnostic")
    args=parser.parse_args()
    for panel in LOCKED:
        result=describe(panel)
        save(args.out/f"{panel}-feasibility.json",result)
        print(panel,result["events"],result["controllers"]["C"]["base"],flush=True)
