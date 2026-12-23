"""Post-score visibility audit of failures missed by both fixed triggers.

Only primary C0 timeouts with exactly four pickups and no CX intervention
are included. This describes stored paths. No new controller is run or tuned.
"""
import argparse
from collections import Counter, deque
from pathlib import Path
from statistics import median
from struct import unpack

from bench.files import on_power, read, save, sha
from bench.independent import DELTAS, NAMES, packets, require, physics, observe
from .common import CACHE, LOCKED, REPORT
from .review import assignments


def distances(walls,target):
    todo=deque([target])
    d={target:0}
    while todo:
        p=todo.popleft()
        for a,b in DELTAS:
            q=p[0]+a,p[1]+b
            if q not in d and walls[q[0]][q[1]]==".":
                d[q]=1+d[p]
                todo.append(q)
    return d


def final_target(walls,start,initial,path):
    """Reconstruct the timing of the fourth pickup and every pre-command position."""
    remaining=set(map(tuple,initial))
    positions=[tuple(start)]
    fourth=None
    for i,command in enumerate(path,1):
        y,x=positions[-1]
        dy,dx=DELTAS[NAMES.index(command)]
        q=y+dy,x+dx
        positions.append(q if walls[q[0]][q[1]]=="." else (y,x))
        if positions[-1] in remaining:
            remaining.remove(positions[-1])
            if len(remaining)==1:
                fourth=i
    require(len(remaining)==1 and fourth is not None,"fourth pickup reconstruction")
    return positions,fourth,remaining.pop()


def visible_window(positions,fourth,target,d,patches=None):
    """Index t counts moves already spent. Patches are before the next action."""
    seen=[]
    for t,(y,x) in enumerate(positions[:-1]):
        a,b=target[0]-y,target[1]-x
        inside=max(abs(a),abs(b))<=2
        if patches is not None:
            flags=unpack("<25f",patches[t][100:200])
            if inside:
                require(flags[(a+2)*5+b+2]==1,"missing resource signal")
            if t>=fourth:
                require(sum(flags)==int(inside),"unexpected resource signal")
        if inside:
            seen.append(t)
    after=[t for t in seen if t>=fourth]
    in_time=[t for t in after if t+d[positions[t]]<=60]
    reachable=fourth+d[positions[fourth]]<=60
    if not reachable:
        label="too_late_at_fourth"
    elif in_time:
        label="visible_in_time"
    elif after:
        label="visible_only_too_late"
    else:
        label="never_visible_after_fourth"
    return dict(slack=60-fourth-d[positions[fourth]],ever_seen=bool(seen),after=bool(after),
                before=any(t<fourth for t in seen),sighted_in_time=bool(in_time),
                still_feasible=reachable,label=label)


def analyze(name):
    folder=REPORT/"runs"/name
    cfg=read(folder/"plan.json")
    recorded=read(REPORT/f"{name}-feasibility.json")
    require(recorded["seal"]==sha(folder/"seal.json"),"seal")
    expected=recorded["controllers"]["C"]["base"]
    groups={"all":Counter(),"row":Counter(),"column":Counter()}
    timing=[]
    slack=[]
    for g,item in zip(assignments(name,cfg),packets(folder,cfg),strict=True):
        if not g["id"]%512 and not on_power():
            raise RuntimeError("use AC power")
        if g["transfer"] or g["family"] not in ("row","column"):
            continue
        arms=item["results"]["structured"]
        orig=arms["C0"]
        if orig["win"] or arms["CX"]["cost"]:
            continue
        counters=(groups["all"],groups[g["family"]])
        for counts in counters:
            counts["missed_timeouts"]+=1
        if orig["pickups"]!=4:
            continue
        require(orig["trace"]==arms["CX"]["trace"] and len(orig["path"])==60,"unexpected divergence")
        patches=[]
        physics(observe(g,"structured",item),item,orig,"C0",patches)
        points,t4,target=final_target(item["walls"],item["start"],item["resources"],orig["path"])
        summary=visible_window(points,t4,target,distances(item["walls"],target),patches)
        require(not summary["sighted_in_time"] or summary["still_feasible"],"inconsistent deadline")
        timing.append(t4)
        slack.append(summary["slack"])
        for counts in counters:
            counts["four_collected"]+=1
            counts[summary["label"]]+=1
            counts["never_visible_anytime"]+=int(not summary["ever_seen"])
            counts["visible_before_fourth"]+=int(summary["before"])
            counts["still_feasible"]+=int(summary["still_feasible"])
            counts["visible_after_fourth"]+=int(summary["after"])
            counts["fourth_on_last_move"]+=int(t4==60)
    all_rows=groups["all"]
    require(all_rows["missed_timeouts"]==expected["none_misses"] and
            all_rows["four_collected"]==expected["four_collected"],"different denominator")
    require(all_rows["too_late_at_fourth"]+all_rows["still_feasible"]==len(timing) and
            all_rows["still_feasible"]==sum(all_rows[k] for k in
                ("visible_in_time","visible_only_too_late","never_visible_after_fourth")),"partition")
    return dict(panel=name,seal=recorded["seal"],groups=groups,
                median_fourth=median(timing) if timing else None,
                median_remaining_slack=median(slack) if slack else None,
                scope="Static primary C0 timeouts with four pickups and neither guard firing. "
                      "Fifth target selected by hindsight. No policy access or gate use.",
                post_score=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,default=CACHE/"diagnostic")
    args=parser.parse_args()
    for panel in LOCKED:
        row=analyze(panel)
        save(args.out/f"{panel}-last-item.json",row)
        print(panel,row["groups"]["all"],row["median_fourth"],row["median_remaining_slack"],flush=True)
