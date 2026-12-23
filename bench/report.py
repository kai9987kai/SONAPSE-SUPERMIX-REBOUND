"""Render the readable study tables from the immutable machine reports."""
import argparse
from pathlib import Path
from .files import ROOT, read, sha, save

DIR = ROOT/"reports"
NAMES = {"structured":"Gapped lines", "structured_row":"Rows", "structured_column":"Columns",
         "healthy":"Healthy", "persistent":"Retained", "random":"Random", "scene":"Wall opening",
         "transfer":"Transfer", "transfer_row":"Transfer rows", "transfer_column":"Transfer columns",
         "missing":"Wall erasures"}
ARMS = ("M0","C0","M1","C2","C1")


def table(headers,rows):
    values = ["| "+" | ".join(headers)+" |", "|---|"+"---:|"*(len(headers)-1)]
    for row in rows:
        if len(row)!=len(headers):
            raise ValueError("wrong report width")
        values.append("| "+" | ".join(map(str,row))+" |")
    return "\n".join(values)


def rate(a,b):
    return f"{100*a/b:.2f}%" if b else "—"


def paired(label,x,gate=None):
    lo,hi = x["ci95_pp"]
    if (x["left"]-x["right"]!=x["rescues"]-x["losses"] or
        x["n"]!=x["rescues"]+x["losses"]+x["ties"]):
        raise ValueError(label)
    row = [label,x["clusters"],x["n"],x["left"],x["right"],x["rescues"],x["ties"],x["losses"],
           f'{x["delta_pp"]:+.3f}',f'[{lo:+.3f}, {hi:+.3f}]']
    if gate is not None:
        if gate["lower"]!=x["adjusted_lower_pp"] or gate["delta"]!=x["delta_pp"]:
            raise ValueError("bound mismatch")
        row.extend([f'{x["bootstrap_lower_pp"]:+.3f}',f'{gate["lower"]:+.3f}'+(" ★" if x["sparse"] else ""),
                    "Pass" if gate["passed"] else "Miss"])
    return row


def panel(name,title,design):
    d = read(DIR/f"{name}.json")
    replay = read(DIR/f"{name}-replay.json")
    independent = read(DIR/f"{name}-independent.json")
    reach = read(DIR/f"{name}-reach.json")
    four = read(DIR/f"{name}-directions.json")
    if (not replay["complete"] or d["chosen"]!="C1" or sha(DIR/f"{name}.json")!=reach["parent"] or
        any(a["seal"]!=sha(DIR/"runs"/name/"seal.json") for a in (d,replay,independent,four)) or
        any(a["episodes"]!=d["episodes"] for a in (replay,independent))):
        raise ValueError("different panel")
    donors = d["donors"]
    yield f"## {title} · {d['passed']}/{len(d['gates'])} gates"
    yield (f"{d['groups']:,} donors, {donors['won']:,} successful, {donors['absent']:,} silent. "
           f"{d['episodes']:,} receiver deployments, {d['ticks']:,} commands. "
           f"Peak worker {d['max_worker_bytes']/2**20:.2f} MiB. "
           f"{d['shard_seconds']:.1f} seconds summed across completed shard durations, with overlapping workers. "
           f"[Score]({name}.json) · [independent recount]({name}-independent.json) · "
           f"[full replay]({name}-replay.json) · [sealed inputs and rows](runs/{name}/)")
    details = d["regimes"]
    heads = ["C1 versus","Units","n","C1","Base","Rescue","Tie","Loss","Δ pp","95% pp"]
    gate_rows = []
    for regime,base,minimum,margin in design["contrasts"]:
        contrast = d["contrasts"][regime]["C1-"+base]
        gate = d["gates"][regime+"-"+base]
        expected = (minimum is None or gate["delta"]>=minimum) and gate["lower"]>margin
        if expected!=gate["passed"]:
            raise ValueError("misclassified gate")
        gate_rows.append(paired(NAMES[regime]+" / "+base,contrast,gate))
    yield table(heads+["Boot L","Decision L","Gate"],gate_rows)
    yield "### Wins on each population"
    yield table(["Population","n",*ARMS,"C1 rate"], [
        [title,details[k]["C1"]["counts"]["n"],*[details[k][a]["counts"]["won"] for a in ARMS],
         f'{details[k]["C1"]["success_pct"]:.2f}%'] for k,title in NAMES.items()])
    yield ("Rows and columns partition their parent. Transfer adds one layout per primary device. "
           "Healthy units are individual maps. Retained, random and wall opening share 1,024 tasks. "
           "Erasures reuse a 128-task subset under a further edit.")
    yield "### Family and transfer differences"
    yield table(heads, [paired(NAMES[k]+" / "+base,d["contrasts"][k]["C1-"+base])
                        for k in ("structured_row","structured_column","transfer","transfer_row",
                                  "transfer_column","missing") for base in ("C0","M0")])
    yield "### Structured deployment costs"
    costs = []
    for arm in ARMS:
        x = details["structured"][arm]
        c = x["counts"]
        costs.append([arm,f'{x["mean_ticks"]:.2f}',f'{x["mean_pickups"]:.3f}',c["hits"],c["timeouts"],
                      c["calls"],c["probes"],c["agreement_frames"],c["rejected"],c["fired"],
                      c["after_win"],c["lost_original"]])
    yield table(["Arm","Steps","Items","Blocked","Timeouts","Calls","Probes","Agreed frames",
                 "Rejected","Turns","Then won","Wins lost"],costs)
    yield ("Steps and items are means over all missions. Other columns count events or episodes. "
           "A turn is a single command replacement. Then won includes original wins. "
           "Wins lost compares each armed controller to its own unchanged base.")
    yield "### What C1 changed"
    changes,calibration = [],[]
    for k in ("structured","structured_row","structured_column","healthy","persistent","random","scene",
              "transfer","missing"):
        x = details[k]["C1"]
        c = x["counts"]
        r = reach["slices"][k]
        if r.get("fired",0)!=c["fired"]:
            raise ValueError("missing fires")
        changes.append([NAMES[k],c["fired"],c["abstained"],c["agreement_fires"],
                        c["after_win"],r.get("false_obstruction",0),r.get("override_blocked",0),
                        c["changed_next"],r.get("novel",0),c["no_next"],c["needless"],
                        rate(c["needless"],c["original_wins"]),c["lost_original"],
                        c["delayed_original"],c["added_ticks_on_winners"]])
        calibration.append([NAMES[k],c["ticks"],c["unknown_frames"],c["identified"],c["correct"],
                            rate(c["correct"],c["identified"]),rate(c["identified"],c["ticks"]),
                            f'{c["streak_sum"]/c["n"]:.2f}',x["first_vs_mapper"].get("-1",0),
                            x["first_vs_mapper"].get("0",0)])
    yield table(["Population","Turns","No turn","Agree","Then won","Would move","Still blocked",
                 "Changed","Novel","No next","On wins","% wins","Lost","Slower","Extra moves"],changes)
    yield ("Would move counts false obstruction guesses using the original action at the shared prefix. "
           "Still blocked counts blocked substitutions, even if the original could move. "
           "Changed compares the next patch to the last. Novel compares it to the entire prior history. "
           "On wins counts interventions on original successes, an imperfect proxy for needless turns. "
           "Slower and extra moves charge only positive delays on original wins, including new timeouts.")
    yield table(["Population","Ticks","Unknown","Identified","Correct","Accuracy","Coverage",
                 "Mean longest","Same path","Split at 1"],calibration)
    yield ("Calibration accuracy conditions on complete local identifications. Coverage reports their "
           "fraction of all frames. Unknown counts frames containing wall erasures. Mean longest is "
           "the average maximum matching run per episode. Same path and first-move divergence use M0. "
           "The score JSON contains every first-divergence bin, reason and event.")
    x = details["structured"]["C1"]
    best = x["device_extremes_vs_mapper"]["best"]
    worst = x["device_extremes_vs_mapper"]["worst"]
    n = x["counts"]["fired"]
    yield (f"Structured extremes versus M0 were {worst[0]*100:+.2f} pp on `{worst[1]}` and "
           f"{best[0]*100:+.2f} pp on `{best[1]}`, six missions each. "
           f"Mean intervention move {1+x['counts']['triggers_t']/n:.2f} on a 1-based clock. "
           f"The mapper supplied {x['reasons'].get('mapper',0)} substitutions. The left rule supplied "
           f"{x['reasons'].get('left',0)}. C1 and C2 actually chose different directions on "
           f"{reach['slices']['structured']['c1_c2_different']} of {n} occasions.")
    yield "### Post-study ceiling at the fixed trigger"
    caps = []
    for k in ("structured","structured_row","structured_column"):
        h = four["slices"][k]
        a = reach["slices"][k]
        caps.append([NAMES[k],a["base_misses"],a["no_trigger_misses"],a["reachable"],
                     a["agreement_rescued"],a["agreement_misses"],a["achieved"],a["best_observed"],
                     h["gain_over_original"],h["required_gain"],f'{h["maximum_gain_pp"]:+.3f}'])
    yield table(["Population","C0 misses","No turn","In reach","Agree rescued","Agree misses",
                 "Net gain","Best of 3","All 4","3 pp needs","Ceiling pp"],caps)
    yield (f"Best of 3 gives a reviewer the best completed C0, C1 or C2 trajectory on each mission. "
           f"All 4 enumerates every legal direction at the same opportunity, then follows the original policy. "
           f"The gain is relative to C0. These are descriptive upper bounds with future information. "
           f"The three-point requirement applies to the pooled orientation strata within this panel only. "
           f"[Reach]({name}-reach.json) · [four-direction audit]({name}-directions.json) · "
           f"[continuations]({name}-directions.jsonl.gz)")


def report():
    yield "# REBOUND · Matched results"
    yield ("**Decision — retain M0.** Both new panels miss five of the eight prespecified tests. "
           "The primary repair threshold, superiority over the mapper, both attribution tests and "
           "healthy non-inferiority all fail. Retained, random and wall opening clear their margins.")
    yield ("M0 is the original mapper. C0 is PARALLAX benefit with mapper fallback. C1 is REBOUND. "
           "M1 gives the mapper the same one-turn allowance. C2 replaces C1’s fallback by a timed left turn. "
           "Each success means all five crystals by command 60. A timeout scores zero. "
           "[Protocol](../PROTOCOL.md) · [data dictionary](DATA_DICTIONARY.md)")
    yield ("Each difference is C1 minus the indicated base in percentage points. "
           "A rescue is a C1-only win, a loss a base-only win. Ties include joint failures. "
           "The two-sided 95% intervals are marginal paired bootstrap intervals. "
           "The two L columns are one-sided lower bounds at a tail of 0.05/16, using 50,000 "
           "resamples of devices within orientation or independent maps as appropriate. "
           "A star marks the sparse-sign rule. With fewer than 12 device means of either sign "
           "in any stratum the decision also takes the smaller of that bound and a bounded-mean "
           "Chernoff lower bound. A positive marginal interval alone cannot pass a gate.")
    yield ("Require at least +3 pp and decision L above zero against C0, and L above zero against M0, "
           "M1 and C2 on structured replacement. Against M0 require L above −1 on healthy and above −2 "
           "on retained, random and wall opening. Both panels must pass separately.")
    design = read(ROOT/"configs/decisions.json")
    yield from panel("confirm","Confirmation",design)
    yield from panel("repeat","Internal repeat",design)
    yield "## Retrospective whole lines"
    historical = read(DIR/"whole-lines/summary.json")
    history = []
    for k, label in (("all","All"),("row","Rows"),("column","Columns"),
                     ("blocked_agreement","Always blocked and agreeing"),
                     ("blocked_agreement_mapper_win","Of those, mapper won")):
        x = historical["slices"][k]
        y = x["contrasts"]["C0"]
        history.append([label,x["n"],*[x["details"][a]["counts"]["won"] for a in ARMS],
                        y["rescues"],y["ties"],y["losses"]])
    yield table(["Slice","n",*ARMS,"C1 rescue","Tie","C1 loss"],history)
    yield ("These are old public PARALLAX confirmation missions with their original archived donors. "
           "The last three columns compare C1 to C0. There are no fresh gates here. "
           "[Retrospective summary](whole-lines/summary.json) · [original receipts](history.json)")
    yield "## Development selection"
    grid = read(DIR/"development.json")["grid"]
    yield table(["Arm","Gapped / 576","Healthy / 256","Retained / 256","Random / 256",
                 "Opening / 256","Turns"],[[k,*[r[v]["wins"] for v in
                     ("structured","healthy","persistent","random","scene")],
                     sum(x["fired"] for name,x in r.items() if name!="missing")] for k,r in grid.items()])
    yield ("C1 at two, four and six frames tied on primary wins. The four-frame option won 818 control "
           "missions against 816 for either tie. No erasure outcomes entered the choice. "
           "[Threshold grid](development.json) · [selection plan](../DEVELOPMENT.md)")
    selector = read(ROOT/"configs/selector.json")
    yield table(["Selector","Gapped / 576","Turns","Shadow rule","Left","Healthy","Retained","Random","Opening"],
        [[k,r["structured"]["wins"],r["structured"]["fired"],r["structured"]["fallback"],r["structured"]["left"],
          *[r[v]["wins"] for v in ("healthy","persistent","random","scene")]]
         for k,r in selector["validation"].items()])
    yield ("Numerical labels are single training seeds. C3 is the five-fit ensemble. Shuffled combines "
           "five fits to permuted labels, and zero scores abstain. Shadow rule includes a left turn when "
           "proposals coincide. C3 tied C1 and shuffled at 452/576. It was excluded before both locked studies. "
           "[Fit, coefficients and eligibility](../configs/selector.json)")
    yield "## Engineering cost"
    t = read(DIR/"timing.json")
    yield table(["Path","Frames","Median µs","p90","p95","p99","Maximum"],[
        [k,a["n"],*[f'{a[f"p{q}_us"]:.2f}' for q in (50,90,95,99,100)]] for k,a in t["ticks"].items()])
    yield ("Five historical fixtures, one warm and four measured passes. The measurement includes "
           "policy validation and decision, excludes rendering, simulation and I/O, and times the guard "
           "separately. CPU contention and power modes can affect these observations. The logical 10 bytes "
           f"occupy {t['extra_python_state_bytes']} bytes as a Python bytes object. "
           "[Timing](timing.json) · [runtime memory boundaries](../MODEL_CARD.md)")


def render():
    return ("\n\n".join(report())+"\n").encode("utf-8")


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out",type=Path,default=ROOT/".work/RESULTS.md")
    a = p.parse_args()
    print(save(a.out,render()))
