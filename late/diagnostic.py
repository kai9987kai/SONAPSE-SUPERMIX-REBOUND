"""Post-score review of fifth-item visibility, feasibility and command choice.

Static primary boards only. Does not import the decision code or alter outcomes.
"""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
from statistics import median

from bench.files import on_power, read, save, sha
from bench.independent import packets, require, NAMES, DELTAS
from cycle.last_item import distances
from .common import LOCKED, REPORT, CACHE, load


def walk(item,path):
    cells=[tuple(item["start"])]
    remaining=set(map(tuple,item["resources"]))
    fourth=target=None
    for i,cmd in enumerate(path,1):
        y,x=cells[-1]
        dy,dx=DELTAS[NAMES.index(cmd)]
        p=y+dy,x+dx
        if item["walls"][p[0]][p[1]]=="#":
            p=cells[-1]
        cells.append(p)
        if p in remaining:
            remaining.remove(p)
            if len(remaining)==1:
                fourth,target=i,next(iter(remaining))
    return cells,fourth,target


def visible(p,goal):
    return max(abs(p[0]-goal[0]),abs(p[1]-goal[1]))<=2


def analyze(panel,root=REPORT):
    folder=root/"runs"/panel
    seal=sha(folder/"seal.json")
    cfg=read(folder/"plan.json")
    score=read(root/f"{panel}.json")
    sheet=read(root/f"{panel}-independent.json")
    proof=read(root/f"{panel}-directions.json")
    path=root/f"{panel}-directions.jsonl.gz"
    require(all(v["seal"]==seal for v in (score,sheet,proof)) and proof["data"]==sha(path),"join")
    windows={(x["group"],x["arm"]):x["window"] for x in sheet["events"]
             if x["reason"]=="late" and x["regime"]=="structured"}
    with gzip.open(path) as stream:
        branches={(b["group"],b["arm"]):b for b in map(json.loads,stream) if b["regime"]=="structured"}
    require(set(branches)==set(windows),"branch coverage")
    totals={p:defaultdict(Counter) for p in "CM"}
    numbers={p:defaultdict(list) for p in "CM"}
    overlap=Counter()
    for g,item in zip(load(panel),packets(folder,cfg),strict=True):
        if g["id"]%256==0 and not on_power():
            raise RuntimeError("use AC for reviewing the locked missions")
        if g["transfer"] or g["family"] not in ("row","column"):
            continue
        arms=item["results"]["structured"]
        for prefix in "CM":
            primary=prefix+"L"
            old=arms[prefix+"X"]
            new=arms[primary]
            late=new["reason"]=="late"
            base=totals[prefix]
            seq=numbers[prefix]
            cells,fourth,target=walk(item,old["path"])
            require((fourth is not None)==(old["pickups"]>=4),"pickup reconstruction")
            if not old["win"]:
                base["miss"]["all"]+=1
                if fourth is None:
                    base["miss"]["fewer_than_four"]+=1
                else:
                    d=distances(item["walls"],target)
                    feasible=fourth+d[cells[fourth]]<=60
                    after=[t for t in range(fourth,len(cells)-1) if visible(cells[t],target)]
                    label=("reached" if late else "spent" if old["cost"] else "unreached")
                    base["miss"][label]+=1
                    base[label].update(n=1,possible=feasible,no_further_view=not after,
                        possible_but_never_in_view=feasible and not after,
                        never_in_view_anytime=not any(visible(p,target) for p in cells[:-1]),
                        seen_in_time=any(t+d[cells[t]]<=60 for t in after),
                        no_further_command=fourth==60)
            if not late:
                continue
            k=(g["id"],primary)
            event=windows.pop(k)
            b=branches.pop(k)
            t=new["first"]
            require(fourth==event["fourth"]<=t and not visible(cells[t],target),"late timing")
            require(event["same_cell"]==(cells[t]==cells[event["prior"]]),"same location")
            d=distances(item["walls"],target)
            slack=60-t-d[cells[t]]
            best=max(row["win"] for row in b["paths"].values())
            require(slack>=0 or not (best or old["win"]),"impossible route")
            changed,_,goal=walk(item,new["path"])
            require(goal==target and cells[:t+1]==changed[:t+1],"timing prefix")
            delta=d[changed[t+1]]-d[cells[t]]
            require(delta in (-1,0,1),"unit moves")
            labels=["all","same_place" if event["same_cell"] else "alias",
                    "viable" if slack>=0 else "expired",
                    "goal_seen_before" if any(visible(p,target) for p in cells[:t]) else "goal_unknown",
                    "proposal_tried" if event["repeated"] else "proposal_new",
                    "blocked" if not delta else "closer" if delta<0 else "farther",
                    "familiar_full" if event["same_full"] else "central_only"]
            for label in labels:
                base["late_"+label].update(n=1,old_win=old["win"],win=new["win"],
                     rescued=int(new["win"]>old["win"]),lost=int(new["win"]<old["win"]),
                     any_command_wins=best,possible_extra=max(0,best-old["win"]),
                     goal_visible_next=int(t+1<len(changed)-1 and visible(changed[t+1],goal)),
                     viable=int(slack>=0),closer=int(delta<0),blocked=int(delta==0))
            seq["slack"].append(slack)
            seq["fourth_move"].append(fourth)
            seq["changed_move"].append(t+1)
            seq["delay"].append(t-fourth)
            seq["gap"].append(t-event["prior"])
        same=arms["CL"]["trace"]==arms["ML"]["trace"]
        c=arms["CL"]["win"]-arms["CX"]["win"]
        m=arms["ML"]["win"]-arms["MX"]["win"]
        overlap.update(n=1,same_trace=same,shared_rescues=c>0 and m>0,shared_losses=c<0 and m<0,
                       only_candidate_rescues=c>0 and m<=0,only_mapper_rescues=m>0 and c<=0,
                       only_candidate_losses=c<0 and m>=0,only_mapper_losses=m<0 and c>=0)
    require(not branches and not windows and overlap["n"]==8192,"diagnostic coverage")
    for p,table in totals.items():
        old=table["miss"]
        data=score["reach"]["structured"][p]
        require(old["all"]==data["misses_old"]==sum(old[k] for k in
            ("reached","spent","unreached","fewer_than_four")),"miss accounting")
        require(old["reached"]==data["ceiling_wins"] and
                table["late_all"]["n"]==data["late_first"]["n"],"late accounting")
        require(table["late_all"]["possible_extra"]==
                proof["counts"]["structured"][p+"L"]["additional_over_prior"],"ceiling accounting")
    distributions={p:{k:dict(low=min(v),median=median(v),high=max(v)) for k,v in rows.items()}
                   for p,rows in numbers.items()}
    return dict(panel=panel,seal=seal,primary_only=True,post_score=True,deployable=False,
                overlap=overlap,strata=totals,distributions=distributions)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("panel",choices=LOCKED)
    p.add_argument("--root",type=Path,default=REPORT)
    p.add_argument("--out",type=Path,default=CACHE/"diagnostic")
    a=p.parse_args()
    result=analyze(a.panel,a.root)
    save(a.out/f"{a.panel}-mechanism.json",result)
    print(a.panel,result["overlap"],result["strata"]["C"]["miss"])
