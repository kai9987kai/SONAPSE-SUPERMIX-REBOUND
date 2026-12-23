"""Compile the analysis appendix and machine-readable paired tables from sealed data."""
import argparse
from collections import Counter, defaultdict
from csv import DictWriter
import gzip
from io import StringIO
from pathlib import Path

from bench.files import read, sha, save, on_power
from bench.independent import packets, require
from .common import REPORT, LOCKED, STUDY, CACHE, load
from .figure import TITLES, draw, limits
from .coverage import STAGES, LABELS, OUTCOMES

REGIMES=("structured","structured_row","structured_column","transfer","transfer_row","transfer_column",
         "healthy","persistent","random","scene","missing")
REGIME_LABELS=("Structured","Row edits","Column edits","Held-out layout","Transfer rows","Transfer columns",
               "Healthy","Retained","Random replacement","Wall opening","Missing walls")
ARMS=("C0","C1","C2","CX","CF","CL","M0","M1","MX","MF","ML")
KEYS=("CL-CX","CL-CF","CL-C0","CL-C1","CL-C2","CL-M0","CL-M1","CL-MX","CL-MF","CL-ML",
      "ML-MX","ML-MF","ML-M0","MX-M0","MX-M1","CX-C0","CX-C2","CF-CX","MF-MX","interaction")


def csv_bytes(rows):
    f=StringIO(newline="")
    writer=DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return f.getvalue().encode("utf-8")


def table(labels,rows):
    def line(values):
        return "| "+" | ".join(map(str,values))+" |"
    return "\n".join([line(labels),line(["---"]+["---:"]*(len(labels)-1)),*(line(r) for r in rows)])


def signed(x):
    return f"{x:+.3f}" if x else "0.000"


def interval(v):
    return " to ".join(signed(x) for x in v["ci95_pp"])


def percent(x,n):
    return f"{100*x/n:.2f}%" if n else "—"


def comparison_rows(panel,data):
    for regime in REGIMES:
        for key in KEYS:
            rec=data["contrasts"][regime][key]
            test=next((v for v in data["gates"].values() if
                       (v["regime"],v["contrast"])==(regime,key)),None)
            yield dict(panel=panel,regime=regime,contrast=key,n=rec["n"],units=rec["clusters"],
                       left=rec.get("left"),right=rec.get("right"),rescued=rec.get("rescues"),
                       tied=rec.get("ties"),lost=rec.get("losses"),delta_pp=rec["delta_pp"],
                       low95=rec["ci95_pp"][0],high95=rec["ci95_pp"][1],
                       sparse=int(rec["sparse"]),bootstrap_lower=rec["bootstrap_lower_pp"],
                       finite_lower=rec["finite_lower_pp"],lower_pp=rec["adjusted_lower_pp"],
                       registered=int(test is not None),required=test["required"] if test else None,
                       passed=test["passed"] if test else None)


def turn_rows(panel,evidence):
    for ev in evidence["events"]:
        if ev["reason"]!="late":
            continue
        w=ev["window"]
        require(w["t"]==ev["first"] and w["selected"]==ev["issued"],"turn mismatch")
        yield dict(panel=panel,group=ev["group"],cluster=ev["cluster"],regime=ev["regime"],
                   family=ev["family"],arm=ev["arm"],fourth_pickup=w["fourth"],
                   guard_move=w["t"]+1,matching_move=w["prior"]+1,remaining_before=60-w["t"],
                   attempted_oldest_first=w["tried"],apparent_exits=w["exits"],proposed=w["proposal"],
                   issued=w["selected"],fixed_left=ev["fixed"],untried=int(w["untried"]),
                   same_location=int(w["same_cell"]),same_full_patch=int(w["same_full"]),
                   earlier_rule_displaced=int(ev["prior_fired"]),blocked=int(ev["new_blocked"]),
                   fixed_blocked=int(ev["fixed_blocked"]),novel_patch=ev["new_patch"],
                   consensus=int(ev["consensus"]),base_win=ev["base_won"],parent_win=ev["old_won"],
                   late_win=ev["won"],fixed_win=ev["fixed_won"],extra_steps=ev["extra_ticks"],
                   pickup_change=ev["pickup_delta"])


def matched_turn(panel,g,arms):
    """One primary assignment with a late intervention by either receiver."""
    row=dict(panel=panel,group=g["id"],device=g["cluster"],family=g["family"])
    for bank in ("C","M"):
        new,old,fixed=(arms[bank+k] for k in "LXF")
        active=new["reason"]=="late"
        t=new["first"] if active else None
        delta=new["win"]-old["win"]
        if active:
            require(4<=t<min(len(old["path"]),len(new["path"])) and
                    old["path"][:t]==new["path"][:t] and new["path"][t]!=old["path"][t] and
                    fixed["first"]==t,"turn identity")
        else:
            require(not delta and new["trace"]==old["trace"],"unexplained change")
        row[bank+"_move"]=t+1 if active else None
        row[bank+"_proposal"]=old["path"][t] if active else None
        row[bank+"_issued"]=new["path"][t] if active else None
        row[bank+"_parent_win"]=old["win"]
        row[bank+"_fixed_win"]=fixed["win"]
        row[bank+"_late_win"]=new["win"]
        row[bank+"_delta"]=delta
    if not (row["C_move"] or row["M_move"]):
        return None
    row["both_late"]=int(bool(row["C_move"] and row["M_move"]))
    row["same_decision"]=int(row["both_late"] and
        all(row["C_"+k]==row["M_"+k] for k in ("move","proposal","issued")))
    row["same_parent_trace"]=int(arms["CX"]["trace"]==arms["MX"]["trace"])
    row["same_selected_trace"]=int(arms["CL"]["trace"]==arms["ML"]["trace"])
    row["interaction"]=row["C_delta"]-row["M_delta"]
    return row


def matched_table(rows,phase):
    """Check agreement with the locked mechanism analysis, then summarize shared changes."""
    def matching(v):
        return all(v[k] for k in ("same_decision","same_parent_trace","same_selected_trace"))
    summary=[]
    for code,label in ((1,"Rescued"),(-1,"Lost")):
        both=[v for v in rows if v["C_delta"]==v["M_delta"]==code]
        require(len(both)==phase["overlap"]["shared_"+("rescues" if code==1 else "losses")],
                "different overlap")
        summary.append([label,len(both),sum(matching(v) for v in both),
                        sum(v["C_delta"]==code for v in rows)-len(both),
                        sum(v["M_delta"]==code for v in rows)-len(both)])
    return table(("Change from own parent","Shared","Also identical histories and turn","CL only","ML only"),summary)


def devices(panel,score,matched,budget=None):
    folder=REPORT/"runs"/panel
    cfg=read(folder/"plan.json")
    counts=defaultdict(Counter)
    for g,row in zip(load(panel),packets(folder,cfg),strict=True):
        require(row["id"]==g["id"],"wrong assignment")
        for regime,arms in row["results"].items():
            key="transfer" if g["transfer"] else regime
            if budget is not None:
                for arm,x in arms.items():
                    cap=budget[arm]
                    require(x["cost"] in (0,1) and x["cost"]==int(x["first"]>=0)
                            and 0<len(x["path"])==x["steps"]<=60 and x["probes"]<=2 and x["peak_calls"]<=2,
                            "episode budget")
                    cap.update(n=1,moves=x["steps"],substituted=x["cost"],late=int(x["reason"]=="late"),
                               probes=x["probes"],calls=x["calls"])
                    for k in ("steps","cost","probes","peak_calls"):
                        cap["max_"+k]=max(cap["max_"+k],x[k])
            if key=="structured":
                decision=matched_turn(panel,g,arms)
                if decision is not None:
                    matched.append(decision)
            dest=counts[key,g["family"],g["cluster"]]
            dest["n"]+=1
            dest.update({k:arms[k]["win"] for k in ARMS})
            dest.update({k+"_search":int(arms[k]["reason"]=="late") for k in ("CL","ML")})
    sums=defaultdict(Counter)
    result=[]
    for (key,family,cluster),totals in sorted(counts.items()):
        require(totals["n"]==(8 if key=="structured" else 1),"unequal layout counts")
        sums[key].update(totals)
        result.append(dict(panel=panel,regime=key,family=family,unit=cluster,**totals))
    for k,c in sums.items():
        for arm in ARMS:
            stat=score["regimes"][k][arm]["counts"]
            require(c["n"]==stat["n"] and c[arm]==stat["won"],"unit tally")
        for arm in ("CL","ML"):
            require(c[arm+"_search"]==score["reach"][k][arm[0]]["late_first"]["n"],"unit turns")
    return result


def budget_table(data,budget):
    require(sum(b["n"] for b in budget.values())==data["episodes"] and
            sum(b["moves"] for b in budget.values())==data["ticks"],"episode totals")
    rows=[]
    for arm in ARMS:
        b=budget[arm]
        require(b["n"]==data["tasks"] and b["late"]<=b["substituted"],"arm totals")
        rows.append([arm,b["n"],b["moves"],b["substituted"],b["late"],b["max_cost"],
                     b["max_steps"],b["probes"],b["max_probes"],b["calls"],b["max_peak_calls"]])
    return table(("Arm","Episodes","Moves","Changes","Of these, late","Max changes","Max moves",
                  "Probes","Max probes","Calls","Max calls per move"),rows)


def arm_tables(data):
    rows=[]
    meters=[]
    for arm in ARMS:
        summary=data["regimes"]["structured"][arm]
        x=summary["counts"]
        why=summary["reasons"]
        rows.append([arm,x["won"],percent(x["won"],x["n"]),x["timeouts"],x["fired"],why.get("repeat",0),
                     why.get("cycle",0),why.get("late",0),x["lost_original"],x["needless"]])
        meters.append([arm,round(summary["mean_ticks"],3),round(summary["mean_pickups"],3),
                       x["hits"],x["calls"],x["probes"],x["agreement_fires"],x["changed_next"],x["after_win"],
                       percent(x["correct"],x["identified"])])
    return [table(("Arm","Wins","Success","Timeouts","Paid","Repeat","Cycle","Late","Lost base wins","Base already won"),rows),
            "Repeat and cycle are reason codes for the combined rules. C1, C2 and M1 record their fallback type instead. Base means the corresponding unguarded controller. A paid command on a base win measures exposure to disruption.",
            table(("Arm","Mean moves","Mean pickups","Blocked","Calls","Probes","Agreement at turn","Changed next patch","Post-turn wins","Mask accuracy"),meters),
            "Mask accuracy is conditional on an identified mask. An immediate patch change can reflect a pickup or event. A first-time patch counts separately in the trigger review."]


def pair_table(data):
    rows=[]
    for comparison in KEYS:
        x=data["contrasts"]["structured"][comparison]
        rows.append([comparison,x.get("left","—"),x.get("right","—"),x.get("rescues","—"),x.get("ties","—"),
                     x.get("losses","—"),signed(x["delta_pp"]),interval(x),"yes" if x["sparse"] else "no"])
    return table(("Comparison","Left wins","Right wins","Rescued","Tied","Lost","Δ pp","95% interval","Sparse"),rows)


def gate_table(data,review):
    rows=[]
    for *_,name in STUDY["analysis"]["tests"]:
        x=data["gates"][name]
        alt=review["gates"][name]
        label=x["contrast"]+("" if x["required"] else " *")
        rows.append([x["regime"],label,signed(x["delta"]),x["min_point"] if x["min_point"] is not None else "—",
                     signed(x["lower"]),x["margin"],"Pass" if x["passed"] else "Miss",
                     signed(alt["lower"]),"Yes" if alt["agrees"] else "No"])
    return table(("Regime","Contrast","Δ pp","Min Δ","Adjusted lower","Must exceed","Decision","Convolution lower","Agrees"),rows)


def strata(data):
    rows=[]
    for k,title in zip(REGIMES,REGIME_LABELS,strict=True):
        raw=data["contrasts"][k]
        x=raw["CL-CX"]
        rows.append([title,x["n"],x["clusters"],x["left"],x["right"],x["rescues"],x["losses"],
                     signed(x["delta_pp"]),interval(x),*[signed(raw["CL-"+b]["delta_pp"]) for b in ("CF","C0","M0","ML")]])
    return table(("Population","N","Units","CL","CX","Rescued","Lost","Δ pp","95% interval","vs CF","vs C0","vs M0","vs ML"),rows)

def reach_tables(data,post,phase):
    rows=[]
    for bank in ("C","M"):
        x=data["reach"]["structured"][bank]
        for name,sub in [("Repeat first",x["flat_first"]),("Cycle first",x["cycle_first"]),("Late first",x["late_first"]),
                         *list(x["breakdown"].items())]:
            rows.append([bank,name.replace("_"," "),sub["n"],sub["compared_misses"],sub["rescues"],sub["losses"],
                         sub["vs_left_rescues"],sub["vs_left_losses"],sub["blocked_turns"],sub["blocked_left"],
                         sub["novel_next"],sub["no_next"],sub["extra_ticks"],sub["pickup_delta"]])
    output=[table(("Base","Opportunity","N","Parent misses","Rescued","Lost","vs left +","vs left −",
                   "Blocked","Left blocked","Novel","No next","Δ moves","Δ pickups"),rows),
            "The first three rows per controller partition paid turns. Following rows describe overlapping subsets of late turns. Novel means the next observed patch had never appeared on that route. Changes are relative to the parent CX or MX."]
    rows=[]
    for key,label in zip(REGIMES,REGIME_LABELS,strict=True):
        if key not in post["counts"]:
            continue
        for role in ("CL","ML"):
            t=post["counts"][key][role]
            b=data["reach"][key][role[0]]
            rows.append([label,role,t["first"],b["ceiling_wins"],t["actual"],t["prior"],t["best"],t["all_fail"],
                         t["net_fixed"],t["additional_over_prior"],signed(t["max_gain_with_deferral_pp"])])
    output.extend(["### Four commands from the identical history",
                   table(("Population","Arm","Late turns","Parent misses","Actual wins","Parent wins","Any wins",
                          "All fail","Net","Possible extra","Upper Δ pp"),rows),
                   "Any wins counts opportunities with at least one successful continuation among four legal actions, including the original proposal. Possible extra counts parent misses that could be won with hindsight. The reviewer may defer to the parent on other missions. These are finite limits for the recorded opportunities with the fixed continuation."])
    for role in "CM":
        x=data["reach"]["structured"][role]
        sub=phase["strata"][role]
        misses=Counter(sub["miss"])
        stats=phase["distributions"][role]
        m=x["late_first"]
        detail=f'{x["reached_devices"]:,} devices reached {m["n"]:,} late turns. The observed upper bound from parent losses alone was {x["timing_ceiling_pp"]:.3f} pp. Its descriptive one-sided 97.5% device upper limit was {x["descriptive_eligible_upper_pp"]:.3f} pp.'
        output.extend([f"### {role} routes on the primary maps",detail,
            f'Of {misses["all"]:,} parent timeouts, {misses["fewer_than_four"]:,} had fewer than four pickups, {misses["spent"]:,} had four with an earlier intervention and no late turn, {misses["reached"]:,} had a late turn available, and {misses["unreached"]:,} had four with no intervention by either rule.',
            table(("Parent timeout","Count","Feasible at four","No further view","Feasible and no view",
                   "Never seen anytime","In-time view","No more moves"),
                  [[k,*[sub.get(k,{}).get(v,0) for v in ("n","possible","no_further_view","possible_but_never_in_view",
                        "never_in_view_anytime","seen_in_time","no_further_command")]] for k in ("reached","spent","unreached")])])
        if m["n"]:
            output.append(table(("Timing at late turns","Minimum","Median","Maximum"),
                            [[k.replace("_"," "),v["low"],v["median"],v["high"]] for k,v in stats.items()]))
            output.append(table(("Late turns","Count","Parent wins","Wins","Rescued","Lost","Viable",
                                  "Closer","Blocked","Visible next","Possible extra"),
                         [[k[5:].replace("_"," "),*[v[j] for j in ("n","old_win","win","rescued","lost","viable",
                            "closer","blocked","goal_visible_next","possible_extra")]]
                          for k,v in sub.items() if k.startswith("late_")]))
    o=phase["overlap"]
    output.extend(["### Advice and overlap",
        f'The complete CL and ML observation and command traces matched on {o["same_trace"]:,} of {o["n"]:,} primary tasks. Relative to their own parents, the controllers shared {o["shared_rescues"]} rescues and {o["shared_losses"]} losses. CL alone rescued {o["only_candidate_rescues"]} and lost {o["only_candidate_losses"]}. ML alone rescued {o["only_mapper_rescues"]} and lost {o["only_mapper_losses"]}.',
        "Feasible means a shortest path to the remaining item still fit the deadline. Slack is the number of unused commands beyond that path at the decision. A visible item within range need not be accessible by a direct move. Physical motion, position and post-run branch outcomes are evaluator-only."])
    return output


def coverage_tables(panel,phase):
    data=read(REPORT/f"{panel}-coverage.json")
    require(data["seal"]==phase["seal"] and data["registered"] is False,"eligibility source")
    out=["### When does a mission qualify?",
         "This supplementary review follows only the existing CX and MX paths. Each row counts missions meeting every condition so far at a single decision. We stop before an earlier intervention and count each mission once per row. The last column counts initially feasible timeouts with enough moves left when they first reached that row. No alternate policy is scored."]
    for role,record in data["parents"].items():
        rows=[]
        sub=phase["strata"][role]
        misses=Counter(sub["miss"])
        require(record["fewer_than_four"]==misses["fewer_than_four"] and
                record["reached"]["four"]["viable_timeout"]==sum(
                   sub.get(k,{}).get("possible",0) for k in ("spent","unreached","reached")),
                "different fourth-pickup classification")
        viable=Counter(sub.get("late_viable",{}))
        require(record["feasible"]["tried"]==viable["n"]-viable["old_win"],"timely opportunities")
        for key,label in zip(STAGES,LABELS,strict=True):
            tallies=record["reached"][key]
            rows.append([label,sum(tallies.values()),*[tallies[k] for k in OUTCOMES],record["feasible"][key]])
        out.append(table((role+"X path","Reached","Parent win","Timeout, viable at four",
                          "Timeout, too late at four","Timeout, still viable"),rows))
    out.append("The fourth-pickup row includes pickups on the final move. Later rows require an available decision. Matching walls can occur at different cells. The historical-key check uses an unlimited log only in this review. The deployed guard retains three keys. Feasibility uses the true static board and remaining item, both hidden from the controller.")
    return out


def development():
    r=read(REPORT/"development.json")
    independent=read(REPORT/"development-independent.json")
    require(independent["seal"]==r["seal"],"development event source")
    rows=[]
    returns=[]
    for key,v in r["candidates"].items():
        x=v["cases"]
        s=x["structured"]["CL-CX"]
        fired=[e for e in independent["events"] if e["regime"]=="structured" and
               e["arm"]=="CL."+key and e["reason"]=="late"]
        require(len(fired)==s["late"],"development turns")
        same=sum(e["window"]["same_cell"] for e in fired)
        returns.append([key,len(fired),same,percent(same,len(fired)),len(fired)-same,
                        sum(e["window"]["same_full"] for e in fired),
                        sum(e["new_blocked"] for e in fired)])
        rows.append([key,"Pass" if v["eligible"] else "Miss",s["late"],s["left"],s["right"],s["rescues"],
                     s["losses"],v["rank"][0],v["rank"][1],x["healthy"]["CL-CX"]["late"],
                     *[x[k]["CL-CX"]["left"]-x[k]["CL-CX"]["right"] for k in ("healthy","persistent","random","scene")]])
    return [f'The development-only selection chose `{r["choice"]}` across {r["tasks"]:,} paired tasks and {r["episodes"]:,} episodes. The [screen](../DEVELOPMENT.md) used 1,536 structured tasks, 1,024 healthy maps and 256 pairs per ordinary condition. Values in the last four columns are net wins relative to CX.',
            table(("Setting","Screen","Late","CL","CX","Rescued","Lost","Net","vs CF","Healthy turns",
                   "Healthy","Retained","Random","Opening"),rows),
            table(("Setting","Late","Same cell","Share","Different cell","Full match","Blocked"),returns),
            "The second table uses structured development turns only. A physical return is to the cell of the most recent matching junction. These evaluator-only labels explain ambiguity in the observations. They were excluded from the development ranking."]


def summary(out):
    review=read(REPORT/"review.json")
    timing=read(REPORT/"timing.json")
    conf=read(REPORT/"conformance.json")
    require(review["commitment"]==conf["commitment"]==read(REPORT.parent/"configs/freeze.json")["commitment"],
            "commitment")
    lines=["# Results for late search after pickup four",
           "All primary contrasts use 8,192 matched missions on 1,024 structured devices per panel. A successful mission collects all five crystals within 60 moves. CL is the selected candidate, CX keeps the earlier rules, CF turns left at the same time and ML applies the selected rule to the mapper. See the [arm definitions](../PROTOCOL.md).",
           "![Measured net gains and hindsight limits](timing-limit.svg)",
           "## Development",*development()]
    pairs,turns,units,resources,matched=[],[],[],[],[]
    for panel in LOCKED:
        require(on_power(),"use AC to compile reports")
        data=read(REPORT/f"{panel}.json")
        evidence=read(REPORT/f"{panel}-independent.json")
        branches=read(REPORT/f"{panel}-directions.json")
        phase=read(REPORT/f"{panel}-mechanism.json")
        rerun=read(REPORT/f"{panel}-replay.json")
        audit=review["panels"][panel]
        stamp=sha(REPORT/"runs"/panel/"seal.json")
        require(all(v["seal"]==stamp for v in (data,evidence,phase,branches,rerun,audit)),"wrong seal")
        pairs.extend(comparison_rows(panel,data))
        observed=list(turn_rows(panel,evidence))
        require(len(observed)==branches["opportunities"],"missing branches")
        turns.extend(observed)
        panel_rows=[]
        budget=defaultdict(Counter)
        units.extend(devices(panel,data,panel_rows,budget))
        require(all(sum(bool(r[k+"_move"]) for r in panel_rows)==
                data["reach"]["structured"][k]["late_first"]["n"] for k in "CM"),"paired union")
        matched.extend(panel_rows)
        resources.append([TITLES[panel],data["tasks"],data["episodes"],data["ticks"],rerun["new_ticks"],
                          round(data["summed_seconds"]/3600,3),round(rerun["summed_shard_seconds"]/3600,3),
                          round(data["max_worker_bytes"]/2**20,2),round(rerun["max_worker_bytes"]/2**20,2)])
        d=data["donors"]
        lines.extend([f'## {TITLES[panel]}',
            f'{data["passes"]} of {data["required"]} required comparisons passed. {d["success"]:,} of {d["n"]:,} donors finished. {d["absent"]:,} sent an abstention. All assigned missions remain in the denominator.',
            f'Seal `{stamp}`',
            "### Primary outcomes",*arm_tables(data),
            "### Primary paired effects",pair_table(data),
            "Positive differences favor the left arm. Interaction is (CL − CX) − (ML − MX). Marginal two-sided 95% intervals come from 50,000 device-cluster resamples. Sparse marks a stratum with fewer than twelve positive or twelve negative device changes. An all-tie bootstrap interval does not certify no harm.",
            "### Registered comparisons",gate_table(data,audit),
            "Asterisks mark the two explanatory mapper comparisons. Each lower tail uses 0.05 / 32, including both panels and both explanatory tests. The sparse safeguard can widen a bound. Convolution recomputes the empirical bootstrap distribution as a sensitivity check. Decisions use the locked draws and unrounded values.",
            "### Generalisation and controls",strata(data),
            "Left wins, right wins, rescues, losses and intervals refer to CL against CX. The final columns give CL differences in percentage points. Transfer uses one secondary layout per structured device. The row and column subsets partition their parent cohorts. They are never added to the main denominator.",
            "### One-move budget across all conditions",budget_table(data,budget),
            "Each arm ran once on all 18,112 paired tasks. Maxima for changes, moves and probes are per episode. A change replaces the proposal within the ordinary move limit. The late count excludes earlier repeat and alternating turns. Calls include the original proposal cost even when the guard intervenes.",
            "### Timing and action costs",*reach_tables(data,branches,phase),
            matched_table(panel_rows,phase),
            "Identical means CX matched MX and CL matched ML over their respective complete observation and issued-command traces, with the same move, proposal and substitution. Reset advice is excluded from these trace digests.",
            *coverage_tables(panel,phase)])
    lines.extend(["## CPU and validation",
          table(("Panel","Tasks","Episodes","Commands","Late-arm commands","Run h","Replay h","Run MiB","Replay MiB"),resources),
          "Hours sum per-shard elapsed seconds across workers. They measure neither wall time nor summed CPU instruction time. MiB values are peak working sets of individual simulation workers.",
          table(("Arm","Calls timed","p50 μs","p95 μs","p99 μs","Max μs"),
                [[name,t["n"],*[round(t["p"+k+"_us"],3) for k in ("50","95","99","100")]]
                for name,t in timing["ticks"].items()]),
          "One warm run and four timed passes on the historical fixtures. See [engineering details](../ENGINEERING.md).",
          "## Audit files",
          "[Paired comparisons](comparisons.csv) · [Every late turn](late-turns.csv) · [Matched primary turns](matched-turns.csv) · [Independent unit totals](units.csv.gz) · [Reproduction](../REPRODUCE.md)"])
    save(out/"comparisons.csv",csv_bytes(pairs))
    save(out/"late-turns.csv",csv_bytes(turns))
    save(out/"matched-turns.csv",csv_bytes(matched))
    save(out/"units.csv.gz",gzip.compress(csv_bytes(units),mtime=0))
    save(out/"timing-limit.svg",draw({k:limits(k) for k in LOCKED}))
    save(out/"RESULTS.md",("\n\n".join(lines)+"\n").encode("utf-8"))
    print(len(pairs),"contrasts",len(turns),"late decisions",len(units),"units by condition")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,default=CACHE/"summary")
    summary(p.parse_args().out)
