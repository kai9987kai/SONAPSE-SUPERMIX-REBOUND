"""Post-lock descriptive reach and headroom. Never called by policy or scorer."""
from collections import Counter, defaultdict
import argparse
from pathlib import Path
from .files import ROOT, read, save, sha
from .shards import records
from .cohort import load
from .layout import stratum


def coverage(name):
    folder = ROOT/"reports/runs"/name
    result = read(ROOT/f"reports/{name}.json")
    if sha(folder/"seal.json")!=result["seal"]:
        raise ValueError("unexpected parent")
    interventions = {(x["group"],x["regime"]):x for x in result["interventions"] if x["arm"]=="C1"}
    counts = defaultdict(Counter)
    for g,item in zip(load(name),records(folder),strict=True):
        for regime,arms in item["results"].items():
            key = stratum(g,regime)
            c,b,m,a = (arms[v] for v in ("C1","C0","M0","C2"))
            t = c["first"]
            if t!=a["first"] or (t==-1 and (c["trace"]!=b["trace"] or a["trace"]!=b["trace"])):
                raise ValueError("not a common opportunity set")
            keys = [key]
            if key=="structured":
                keys.append(key+"_"+g["family"])
            for k in keys:
                d = counts[k]
                d.update(n=1,original_wins=b["win"],base_misses=1-b["win"],
                         achieved=c["win"]-b["win"],reachable=int(t>=0 and not b["win"]),
                         no_trigger_misses=int(t<0 and not b["win"]),
                         mapper_losses=int(m["win"] and not b["win"]),
                         mapper_losses_in_reach=int(t>=0 and m["win"] and not b["win"]),
                         best_observed=int(not b["win"] and (a["win"] or c["win"])),
                         agreement_misses=int(c["consensus"] and not b["win"]),
                         agreement_rescued=int(c["consensus"] and c["win"]>b["win"]),
                         agreement_lost=int(c["consensus"] and c["win"]<b["win"]))
                if t>=0:
                    e = interventions[g["id"],key]
                    d.update(fired=1,unneeded=int(b["win"]),false_obstruction=int(not e["original_blocked"]),
                             changed=int(c["exposed"] is True),novel=int(e["new_patch"] is True),
                             no_followup=int(e["new_patch"] is None),override_blocked=int(e["override_blocked"]),
                             agreement=int(c["consensus"]),c1_c2_different=int(c["path"][t]!=a["path"][t]),
                             early=int(t<8),early_success=int(t<8 and c["win"]),late=int(t>=8),
                             late_success=int(t>=8 and c["win"]),trigger_index_sum=t)
    output = {}
    for key,d in counts.items():
        if d["achieved"]>d["best_observed"] or d["best_observed"]>d["reachable"]:
            raise ValueError("inconsistent upper bound")
        output[key] = dict(d)
        output[key].update({k+"_pp":d[k]*100/d["n"] for k in
                            ("achieved","reachable","best_observed","agreement_misses")})
    return dict(panel=name,post_lock=True,parent=sha(ROOT/f"reports/{name}.json"),slices=output)


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("name",choices=("confirm","repeat"))
    p.add_argument("--out",type=Path)
    a = p.parse_args()
    data = coverage(a.name)
    print(data["slices"]["structured"])
    if a.out:
        save(a.out,data)
