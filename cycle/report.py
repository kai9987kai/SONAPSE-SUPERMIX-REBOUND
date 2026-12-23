"""Render the locked summaries and post-score diagnostics into human-readable tables."""
import argparse
from collections import Counter, defaultdict
import csv
from io import StringIO
from pathlib import Path
from bench.files import read, save
from bench.independent import packets, require
from .common import CACHE, STUDY, LOCKED, REPORT
from .figure import render as render_figure
from .review import assignments

TITLES={"confirm":"Confirmation","repeat":"Internal repeat"}
ARMS=("C0","C1","C2","CY","CX","M0","M1","MY","MX")
REGIMES={"structured":"Primary","structured_row":"Rows","structured_column":"Columns",
         "transfer":"Transfer","transfer_row":"Transfer rows","transfer_column":"Transfer columns",
         "healthy":"Healthy","persistent":"Retained","random":"Random","scene":"Wall opening",
         "missing":"Missing cells"}


def pp(x):
    return "0.000" if x==0 else f"{x:+.3f}"


def ci(x):
    return "["+", ".join(map(pp,x["ci95_pp"]))+"]"


def ratio(n,d):
    return f"{100*n/d:.2f}%" if d else "—"


def table(headers,rows):
    def line(row):
        items=list(row)
        if len(items)!=len(headers):
            raise ValueError("report width")
        return "| "+" | ".join(map(str,items))+" |"
    return "\n".join([line(headers),line(["---"]*len(headers)),*(line(row) for row in rows)])


def save_csv(path,rows):
    buf=StringIO(newline="")
    writer=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    save(path,buf.getvalue().encode("utf-8"))


def paired_row(key,report):
    c=report["contrasts"][key]["CX-C2"]
    r=report["reach"][key]["C"]
    return [REGIMES[key],c["n"],c["left"],c["right"],c["rescues"],c["ties"],c["losses"],
            pp(c["delta_pp"]),ci(c),r["cycle_first"]["n"],r["ceiling_wins"]]


def gate_rows(report):
    for key,comparison,minimum,margin,label in STUDY["analysis"]["tests"]:
        gate=report["gates"][label]
        c=report["contrasts"][key][comparison]
        name=label.replace("_"," ")+("" if gate["required"] else " *")
        yield [name,REGIMES[key],comparison,pp(c["delta_pp"]),ci(c),pp(gate["lower"]),
               "yes" if c["sparse"] else "no","—" if minimum is None else pp(minimum),pp(margin),
               "Pass" if gate["passed"] else "Miss"]


def registered_rows(report):
    for arm in ("C2","C0","C1","M0","M1","MX","CY","MY"):
        c=report["contrasts"]["structured"]["CX-"+arm]
        yield [arm,c["right"],ratio(c["right"],c["n"]),c["rescues"],c["ties"],c["losses"],
               pp(c["delta_pp"]),ci(c)]


def reach_rows(report):
    for family in ("C","M"):
        value=report["reach"]["structured"][family]
        for k,reason in (("flat_first","Identical first"),("cycle_first","Alternating first"),
                         ("previously_untriggered","↳ No old trigger"),
                         ("displaced_later_flat","↳ Old trigger displaced")):
            v=value[k]
            yield [family+"X",reason,v["n"],v["compared_misses"],v["rescues"],v["losses"],v["blocked_turns"],
                   v["novel_next"],v["no_next"],v["real_returns"] if k!="flat_first" else "—",
                   v["extra_ticks"],v["pickup_delta"]]


def branch_rows(data):
    for key,values in data["counts"].items():
        for arm in ("CX","MX"):
            x=values[arm]
            yield [REGIMES[key],arm,x["first"],x["prior"],x["actual"],x["best"],x["all_fail"],
                   x["additional_over_prior"],pp(x["max_gain_with_deferral_pp"])]


def diagnostic_rows(info):
    for family in ("C","M"):
        group=info["controllers"][family]
        for reason in ("repeat","cycle"):
            x=group[reason]
            yield [family+"X",reason,*(x.get(k,0) for k in (
                "n","late","proposal_closed_last_route","turn_closed_last_route","solvable_after",
                "failed_despite_feasible_turn","prior_miss","prior_miss_still_feasible",
                "prior_miss_feasible_after","prior_win_lost_on_turn"))]


def visibility_rows(data):
    for name in ("all","row","column"):
        row=data["groups"][name]
        yield [name.capitalize(),*(row.get(key,0) for key in (
            "missed_timeouts","four_collected","too_late_at_fourth","still_feasible",
            "never_visible_after_fourth","visible_only_too_late","visible_in_time","never_visible_anytime"))]


def overlap_row(name,group,arms):
    """One primary assignment with an alternating-first change in either family."""
    fields={}
    for role,new,prior in (("candidate","CX","C2"),("mapper","MX","M1")):
        a,b=arms[new],arms[prior]
        cycle=a["reason"]=="cycle"
        fields[role+"_turn"]=a["first"]+1 if cycle else None
        fields[role+"_net"]=a["win"]-b["win"]
        if cycle:
            t=a["first"]
            require(0<=t<min(len(a["path"]),len(b["path"])) and
                    a["path"][:t]==b["path"][:t] and a["path"][t]!=b["path"][t],"first split")
        else:
            require(a["trace"]==b["trace"] and a["win"]==b["win"],"change outside alternating window")
    if fields["candidate_turn"] is None and fields["mapper_turn"] is None:
        return None
    return dict(panel=name,group=group["id"],cluster=group["cluster"],orientation=group["family"],
                **fields,advice=arms["CX"]["status"],
                same_prior_trace=arms["C2"]["trace"]==arms["M1"]["trace"],
                same_new_trace=arms["CX"]["trace"]==arms["MX"]["trace"])


def overlap_summary(rows,score):
    pairs=score["contrasts"]["structured"]
    for family,key in (("candidate","CX-C2"),("mapper","MX-M1")):
        for delta,field in ((1,"rescues"),(-1,"losses")):
            require(sum(row[family+"_net"]==delta for row in rows)==pairs[key][field],"mismatched rescue count")
    both=[r for r in rows if r["candidate_net"]==r["mapper_net"]==1]
    return dict(shared=len(both),matched=sum(r["same_prior_trace"] and r["same_new_trace"] and
                r["candidate_turn"]==r["mapper_turn"] for r in both),
                advised=sum(r["advice"]=="valid" for r in both),
                candidate_only=pairs["CX-C2"]["rescues"]-len(both),
                mapper_only=pairs["MX-M1"]["rescues"]-len(both))


def emit_panel(name,report,post,info,review,visibility,overlap):
    spec=STUDY["panels"][name]
    c=report["contrasts"]["structured"]["CX-C2"]
    reach=report["reach"]["structured"]["C"]
    new=reach["cycle_first"]
    conv=review["panels"][name]
    best=post["counts"]["structured"]["CX"]["additional_over_prior"]
    donors=report["donors"]
    w=report["regimes"]["structured"]
    interaction=report["contrasts"]["structured"]["interaction"]
    support=c["support"]
    positive=sum(v["positive"] for v in support.values())
    negative=sum(v["negative"] for v in support.values())
    last=visibility["groups"]["all"]
    require(last["missed_timeouts"]==info["controllers"]["C"]["base"]["none_misses"] and
            last["four_collected"]==info["controllers"]["C"]["base"]["four_collected"] and
            last["four_collected"]==last["too_late_at_fourth"]+last["still_feasible"] and
            last["still_feasible"]==sum(last[k] for k in ("never_visible_after_fourth",
                "visible_only_too_late","visible_in_time")),"inconsistent visibility breakdown")
    out=[f"## {TITLES[name]}",
         f"Primary layouts use {spec['topology']} walls. The transfer layout is {spec['transfer'].replace('_',' ')}. "
         f"The three edited lines contain {' + '.join(map(str,spec['stripes']))} bits. "
         f"Of {donors['n']:,} donors, {donors['success']:,} finished and {donors['absent']:,} sent an empty packet. "
         "All donors remain in the results.",
         f"**CX won {c['left']:,} of {c['n']:,} ({ratio(c['left'],c['n'])}).** "
         f"C2 won {c['right']:,}. The new rule rescued {c['rescues']} routes and lost {c['losses']} old wins. "
         f"That is a {pp(c['delta_pp'])} pp difference with a simultaneous lower bound of "
         f"{pp(c['adjusted_lower_pp'])} pp. **{report['passes']} of {report['required']} required checks passed.**",
         f"The alternating pattern came first on {new['n']} routes across {reach['reached_devices']} devices. "
         f"C2 timed out on {reach['ceiling_wins']} of them, so changing the exit at those same opportunities could add "
         f"at most {reach['timing_ceiling_pp']:.3f} pp even before testing directions. "
         f"The one-sided descriptive upper bound on the eligible proportion is {reach['descriptive_eligible_upper_pp']:.3f}%. "
         f"Replaying all four commands and allowing deferral reduced the hindsight limit to {best} wins "
         f"({100*best/c['n']:.3f} pp). The locked target requires {reach['required_timing_wins']} net wins.",
         f"Across eight primary layouts per device, {positive} of {c['clusters']:,} devices gained wins "
         f"and {negative} lost wins on balance. "
         f"The other {c['clusters']-positive-negative:,} devices had zero net change. "
         f"The unadjusted sign count alone misses the risk of an adverse device absent from the sample. "
         f"The decision uses the smaller of the adjusted bootstrap lower bound ({pp(c['bootstrap_lower_pp'])} pp) "
         f"and the sparse-data bound ({pp(c['finite_lower_pp'])} pp).",
         "### Did the cooperative receiver rescue different missions?",
         f"The new trigger yielded {overlap['shared']} rescues in common, {overlap['candidate_only']} unique to the "
         f"cooperative receiver and {overlap['mapper_only']} unique to the mapper. "
         f"On {overlap['matched']} shared rescues the first changed command occurred at the same time and both pairs of "
         "full observation and command histories matched exactly (C2 with M1, CX with MX). "
         f"The candidate received a valid packet on {overlap['advised']} of the shared rescues. "
         f"The interaction was {pp(interaction['delta_pp'])} pp. The matching histories describe behavior. "
         "They cannot establish how the receiver used a packet internally.",
         "### Primary results against every other controller",
         "Wins refer to the comparator. A rescue is a CX win and a comparator timeout. A loss is the reverse. "
         "The cycle-only arms are descriptive.",
         table(["Against","Wins","Success","Rescued","Tied","Lost","Δ pp","95% interval"],registered_rows(report)),
         "### Conditions and orientations",
         "Every row compares CX and C2 on identical missions. The final column counts C2 failures where the alternating rule could act first.",
         table(["Population","Missions","CX","C2","Rescued","Tied","Lost","Δ pp","95% interval","ABAB first","Eligible"],
               (paired_row(k,report) for k in REGIMES)),
         "### Nine-arm control table",
         "Entries count complete missions. Rows and columns above are subsets of their parent populations.",
         table(["Population","Missions",*ARMS],([REGIMES[k],v["CX"]["counts"]["n"],
                *(v[a]["counts"]["won"] for a in ARMS)] for k in REGIMES for v in [report["regimes"][k]])),
         "### Decisions under the lock",
         "All effect columns are percentage points. Minimum is inclusive. The one-sided lower bound must strictly exceed the margin. "
         "The starred mapper check is explanatory. The interaction is (CX − C2) − (MX − M1).",
         table(["Test","Population","Contrast","Δ","95% interval","Lower","Sparse","Minimum","Margin","Decision"],
               gate_rows(report)),
         f"The independent convolution calculation gave the same pass or miss on {conv['unchanged']} of {len(conv['gates'])} decisions. "
         "The prospective procedure determines the verdict.",
         "### What happened on the primary routes",
         "All turns include the blocked ones. The indented rows partition the alternating-first events. "
         "Differences use C2 for CX and M1 for MX. New means a next patch unseen earlier in that episode. "
         "Return requires two distinct physical positions with the original continuation returning to the start twice. "
         "Ticks and pickups are total changes on the listed routes.",
         table(["Arm","First opportunity","Fires","Old misses","Rescued","Lost","Blocked","New","No next",
                "Returns","Δ ticks","Δ pickups"],reach_rows(report)),
         "### Intervention cost on primary missions",
         "Original wins and lost wins use the same controller with its guard disabled. Total calls exclude the shared donor. "
         "Correctness applies only on frames where the controller identified a fault mask.",
         table(["Arm","Turns","On old wins","Lost wins","Delayed wins","Added ticks on winners","Pickups",
                "Hits","Mean moves","Calls","Identified","Correct"],(
                [a,x["fired"],f"{x['needless']}/{x['original_wins']}",x["lost_original"],x["delayed_original"],
                 x["added_ticks_on_winners"],x["pickups"],x["hits"],f"{w[a]['mean_ticks']:.2f}",x["calls"],
                 x["identified"],ratio(x["correct"],x["identified"])] for a in ARMS for x in [w[a]["counts"]])),
         "### Best and worst primary devices",
         "Values are percentage-point differences from M0 on eight layouts. Ties use the identifier order in the scorer.",
         table(["Arm","Worst device","Δ pp","Best device","Δ pp"],(
              [a,e["worst"][1],pp(100*e["worst"][0]),e["best"][1],pp(100*e["best"][0])]
              for a in ARMS for e in [w[a]["device_extremes_vs_mapper"]])),
         "### Four exits from each new opportunity",
         "Each branch uses the same advice, observations and command prefix. Only the current ordinary command is forced. "
         "Best counts any successful continuation among the four. Deferral may also keep the prior rule, including a later identical trigger. "
         "This is hindsight. A deployed guard does not know which route would win.",
         table(["Population","Arm","Opportunities","Prior wins","Left wins","Best","All fail","Extra with deferral","Limit pp"],
               branch_rows(post)),
         "### How late was the turn?",
         "This additional descriptive check uses the static primary maps after scoring. A perfect navigator can see all remaining resources "
         "and use any number of future choices. Late means the shortest possible route no longer fits the remaining moves before the command. "
         "Closed means that particular command consumed the last feasible path. Feasible after a turn does not imply the original controller can finish.",
         table(["Arm","Trigger","Turns","Late","Proposal closed","Turn closed","Viable after","Timed out despite viability",
                "Prior misses","Viable before","Viable after on misses","Old wins closed"],diagnostic_rows(info))]
    for family in ("C","M"):
        row=info["controllers"][family]
        base=row["base"]
        n=base.get("none_misses",0)
        rate=row["distributions"].get("unreached_first_infeasible_after",{}).get("median","—")
        end=row["unreached_suffix"]
        out.append(f"**{family}0** had {base.get('misses',0):,} timeouts, {base.get('initially_impossible',0):,} "
                   f"of them infeasible at the start. Neither rule reached {n:,} timeouts. Of these, "
                   f"{base.get('four_collected',0):,} ended with four resources collected. The first state with insufficient "
                   f"time followed a median of {rate} commands. At the deadline, {end.get('stationary',0):,} ended with a stationary "
                   f"repetition, {end.get('shuttle',0):,} with a two-position shuttle, {end.get('longer',0):,} with a longer repetition, "
                   f"and {end.get('no_match',0):,} with no repeated closing segment.")
    out.extend(["### Where was the fifth pickup?",
        "This retrospective check selects C0 timeouts that neither rule reached. Among the routes with four pickups, "
        "the evaluator identifies the one remaining target and measures the shortest path to it. "
        "Too late and viable partition those routes at pickup four. The next three columns partition the viable set by "
        "what the sensor showed after pickup four. The final column separately counts all four-pickup timeouts with "
        "no view of that target at any decision, even before pickup four.",
        table(["Orientation","Unreached","Four pickups","Too late","Viable","No later view","Only late views",
               "Timely view","Never seen at all"],visibility_rows(visibility)),
        f"Across these {last['four_collected']:,} four-pickup timeouts the median fourth pickup was on command "
        f"{visibility['median_fourth']:g}. The median spare budget after subtracting the shortest distance was "
        f"{visibility['median_remaining_slack']:g} commands. Visibility uses the resource bits in the 5 × 5 view "
        "before each command. There is no observation after command 60. Neither target identity nor distance "
        "was supplied to the controller. A viable route may require many different future commands."])
    out.append(f"[Paired score]({name}.json) · [Independent physics]({name}-independent.json) · "
               f"[Replay]({name}-replay.json) · [Four choices]({name}-directions.json) · "
               f"[Static feasibility]({name}-feasibility.json) · [Final pickup]({name}-last-item.json) · "
               f"[Assignment seal](runs/{name}/seal.json)")
    return out


def device_effects(name,score,overlaps):
    """One primary row per device. No transfer maps enter this file."""
    root=REPORT/"runs"/name
    cfg=read(root/"plan.json")
    data=defaultdict(Counter)
    for g,item in zip(assignments(name,cfg),packets(root,cfg),strict=True):
        if g["transfer"] or g["family"] not in ("row","column"):
            continue
        a=item["results"]["structured"]
        row=overlap_row(name,g,a)
        if row is not None:
            overlaps.append(row)
        c=a["CX"]["win"]-a["C2"]["win"]
        m=a["MX"]["win"]-a["M1"]["win"]
        device=data[g["family"],g["cluster"]]
        device.update(n=1,net_cx_c2=c,net_mx_m1=m,interaction=c-m,
                      cx_rescues=int(c==1),cx_losses=int(c==-1),
                      cx_cycles=int(a["CX"]["reason"]=="cycle"),
                      mx_cycles=int(a["MX"]["reason"]=="cycle"),
                      **{label:a[label]["win"] for label in ARMS})
    require(len(data)==1024 and all(x["n"]==8 for x in data.values()),"primary clusters")
    paired=score["contrasts"]["structured"]["CX-C2"]
    for field in ("rescues","losses"):
        require(sum(x["cx_"+field] for x in data.values())==paired[field],"cluster "+field)
    for (family,identity),row in sorted(data.items()):
        yield dict(panel=name,family=family,cluster=identity,**row)


def export_tables(out,parsed):
    counts=[]
    pairs=[]
    events=[]
    devices=[]
    turns=[]
    overlap={}
    for name in LOCKED:
        score=parsed[name]
        paired_turns=[]
        devices.extend(device_effects(name,score,paired_turns))
        overlap[name]=overlap_summary(paired_turns,score)
        turns.extend(paired_turns)
        observed=read(REPORT/f"{name}-independent.json")
        for key in REGIMES:
            for arm in ARMS:
                raw=score["regimes"][key][arm]
                counts.append(dict(panel=name,regime=key,arm=arm,**raw["counts"],
                                   success_pct=raw["success_pct"],mean_ticks=raw["mean_ticks"],
                                   mean_pickups=raw["mean_pickups"]))
            for label,c in score["contrasts"][key].items():
                row=dict(panel=name,regime=key,contrast=label)
                row.update({k:c.get(k) for k in ("n","left","right","rescues","ties","losses",
                         "clusters","delta_pp","bootstrap_lower_pp","finite_lower_pp","adjusted_lower_pp","sparse")})
                row.update(ci95_low=c["ci95_pp"][0],ci95_high=c["ci95_pp"][1])
                registered=next((k for k,x in score["gates"].items()
                                 if x["contrast"]==label and x["regime"]==key),None)
                gate=score["gates"].get(registered,{})
                row.update(registered=registered,required=gate.get("required"),passed=gate.get("passed"))
                pairs.append(row)
        for event in observed["events"]:
            events.append(dict(**event,command=event["first"]+1))
    save_csv(out/"arm-metrics.csv",counts)
    save_csv(out/"paired-effects.csv",pairs)
    save_csv(out/"turns.csv",events)
    save_csv(out/"device-effects.csv",devices)
    save_csv(out/"matched-turns.csv",turns)
    return overlap


def render(out):
    review=read(REPORT/"review.json")
    native=read(REPORT/"conformance.json")
    portable=read(REPORT/"standalone.json")
    browser=read(REPORT/"browser.json")
    timing=read(REPORT/"timing.json")
    parsed={name:read(REPORT/f"{name}.json") for name in LOCKED}
    overlap=export_tables(out,parsed)
    render_figure(out)
    panels=review["panels"]
    complete=review["engineering_pass"] and review["statistical_pass"]
    headline="All required checks passed" if complete else "The candidate did not qualify"
    text=["# REBOUND · Two observations and two commands",f"**{headline}.** "
          "The one-turn limit applies to the entire 60-command route. CX keeps the old identical-frame trigger and adds "
          "two repetitions of an alternating patch and command. C2 only checks identical frames. Both turn left. "
          "MX and M1 implement the same comparison on the mapper with no donor advice.",
          table(["Panel","CX vs C2","Net wins","Δ pp","Adjusted lower","Required passed"],
                ([TITLES[name],f"{c['left']:,} vs {c['right']:,}",c["rescues"]-c["losses"],pp(c["delta_pp"]),
                  pp(c["adjusted_lower_pp"]),f"{s['passes']}/{s['required']}"] for name,s in parsed.items()
                 for c in [s["contrasts"]["structured"]["CX-C2"]])),
          "The primary denominator is 8,192 missions per panel across 1,024 device pairs with eight layouts each. "
          "Row and column faults are balanced. The internal repeat uses different devices and layout families. "
          "No primary analysis pools the two populations. This study used a local prospective lock on one Windows host.",
          "![13 actual rescues out of 22 opportunities on confirmation, 3 of 6 on repeat. Both required 82 wins.](timing-limit.svg)",
          "Each reported interval is a marginal 95% paired percentile interval with 50,000 draws. Whole devices are "
          "resampled within orientation. Healthy tasks use individual maps. One-sided decision bounds share 0.05 "
          "across 26 registered comparisons, including the two explanatory contrasts. Fewer than 12 positive or "
          "negative devices in any stratum activates the more cautious bounded-mean check. Zero observed losses do not "
          "imply a zero possible loss rate. The independence approximation and scope are described in the [protocol](../PROTOCOL.md).",
          "The orientation, transfer, erasure and cycle-only comparisons are descriptive. The four-direction and "
          "shortest-path analyses use evaluator information after scoring. They have no role in promotion. "
          "A repeated closing segment means two identical complete command sequences ending on the same cell with the same "
          "resources remaining. The shortest such segment is counted. Two observed repetitions cannot establish an infinite loop.",
          "The [case library](../studio/index.html) includes every alternating-first decision by CX and MX. "
          "The [arm metrics](arm-metrics.csv), [paired effects](paired-effects.csv), [device totals](device-effects.csv), "
          "[matched primary turns](matched-turns.csv) and [turn log](turns.csv) include both panels. "
          "Only rows with a registered label use the adjusted bounds for a decision. Blank paired counts on interaction rows refer to "
          "differences of differences."]
    for name,score in parsed.items():
        post=read(REPORT/f"{name}-directions.json")
        diagnostic=read(REPORT/f"{name}-feasibility.json")
        visibility=read(REPORT/f"{name}-last-item.json")
        if len({post["seal"],diagnostic["seal"],visibility["seal"],score["seal"],panels[name]["seal"]})!=1:
            raise ValueError("different experiment")
        text.extend(emit_panel(name,score,post,diagnostic,review,visibility,overlap[name]))
    text.extend(["## Engineering and checks",
        table(["Panel","Groups","Tasks","Episodes","Commands","New-arm commands","New-arm turns","Peak worker MiB"],
              ([TITLES[k],*(f"{x[field]:,}" for field in ("groups","tasks","episodes","ticks","new_ticks","new_turns")),
                f"{x['max_worker_bytes']/2**20:.2f}"] for k,x in panels.items())),
        "Each group has a separate donor run. Episodes and commands in the table count receivers. New arms are CX, CY, MX and MY. "
        "The independent physical recount checks all nine arms. Full deployment replay checks every donor and receiver against the "
        "sealed rows. The native checks replay only the four new arms.",
        f"The C99 state uses {native['state_bytes']} bytes. The measured Python bytes object occupied {timing['python_bytes']} bytes. "
        f"The [native report](conformance.json) covers {native['vectors']['records']:,} guard vectors per target, "
        "and the integrated receiver on Windows ARM64, emulated x64, both sanitized builds and Node WebAssembly. "
        "The native executables repeated each step from restored state. Node checked the outputs and all 19 guard bytes at every step.",
        f"The [standalone guard](../native/README.md) is {portable['size']:,} bytes and imports no model or library. "
        f"Its [separate replay](standalone.json) matched {sum(p['ticks'] for p in portable['panels'].values()):,} "
        "commands from the original proposals and sensor inputs. The [engineering notes](../ENGINEERING.md) separate "
        "code size, working memory and persistent state.",
        "The [timing data](timing.json) use five historical fixtures, one warm pass and four timed passes on Python 3.12.10 "
        "under x64 emulation. The transition row measures only the guard. All times below are microseconds per decision.",
        table(["Arm","Decisions","Median","p90","p95","p99","Max"],
              ([k,x["n"],*(f"{x[field]:.2f}" for field in ("p50_us","p90_us","p95_us","p99_us","p100_us"))]
               for k,x in timing["ticks"].items())),
        f"Chrome {browser['browser']} verified the offline recordings and checked a private live build against the recorded tapes. "
        "The live build needs the original model. It is excluded from the evidence ZIP.",
        table(["Edition","Examples","Decisions","Panels","Conditions","Widths","Console errors"],
              (["Live" if x["live"] else "Recorded",x["cases"],f"{x['checks']:,}",x["panels"],x["conditions"],
                len(x["widths"]),len(x["console_errors"])] for x in browser["checks"])),
        "[Review calculation](review.json) · [Browser receipts](browser.json) · [Reproduction](../REPRODUCE.md) · [Verdict](../VERDICT.md)"])
    save(out/"RESULTS.md",("\n\n".join(text)+"\n").encode("utf-8"))
    print("Rendered",out)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,default=CACHE/"tables")
    render(parser.parse_args().out)
