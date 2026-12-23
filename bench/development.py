"""Predeclared fixed-rule selection. Reads only the development panel."""
from collections import Counter, defaultdict
from .shards import GRID, records
from .files import ROOT, save, sha

CONTROLS = ("healthy","persistent","random","scene")


def select(folder):
    rows = defaultdict(lambda:defaultdict(Counter))
    for item in records(folder):
        for regime,arms in item["results"].items():
            for name,a in arms.items():
                ref = arms[name[0]+"0"]
                rows[name][regime].update(n=1,wins=a["win"],fired=a["cost"],
                      rescued=int(a["win"]>ref["win"]),lost=int(a["win"]<ref["win"]),
                      agreement=int(a["consensus"]),new_view=int(a["exposed"] or 0))
    def key(h):
        x = rows[f"C1.{h}"]
        return (x["structured"]["wins"],sum(x[r]["wins"] for r in CONTROLS),
                -sum(x[r]["fired"] for r in (*CONTROLS,"structured")),h)
    h = max(GRID,key=key)
    return dict(threshold=h, selection_keys={str(i):key(i) for i in GRID},
                grid=rows, parent=sha(folder/"seal.json"))


if __name__=="__main__":
    import argparse
    args = argparse.ArgumentParser()
    args.add_argument("--out",default=".work/grid.json")
    args.add_argument("--runs",default="reports/runs")
    opt = args.parse_args()
    report = select(ROOT/opt.runs/"development")
    print(report["selection_keys"],report["threshold"])
    save(ROOT/opt.out,report)
