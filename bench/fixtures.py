"""Compact, replayable decision and ambiguity receipts. No hidden-state policy inputs."""
from pathlib import Path
import argparse
import gzip
from .files import ROOT, canonical, save, digest
from .agent_run import run
from .history import fixtures, worlds
from src.guard import FRAME
from parallax.reference import twins


def make(path):
    pair = twins()
    if pair[0]["frames"]!=pair[1]["frames"] or pair[0]["positions"]==pair[1]["positions"]:
        raise ValueError("invalid blind pair")
    save(path/"twins.json",dict(commands="EN",frames=[FRAME.pack(*v).hex() for v in pair[0]["frames"]],
        audit_only=[dict(positions=v["positions"],mask=v["mask"]) for v in pair]))
    results = {}
    for g,d,r in fixtures():
        tl = worlds.Timeline(g,r)
        arms = {}
        for a in ("M0","C0","M1","C1","C2"):
            row,frames,truth = run(tl,d,a,4,trace=True)
            arms[a] = row
            if a=="C1":
                for role,data in (("agent",dict(packet=d["packet"],ticks=frames)),("audit",dict(
                        start=tl.base.start,items=sorted(tl.base.res0),walls=tl.base.walls.astype(int).tolist(),
                        ticks=truth,device=worlds.fault(g,r)))):
                    save(path/f"{g['id']}-{role}.json.gz",gzip.compress(canonical(data),mtime=0))
        results[g["id"]] = dict(regime=r,arms=arms)
    save(path/"historical.json",results)
    print("matched inputs with distinct motion, historical hash",digest(canonical(results)))


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,default=ROOT/".work/fixtures")
    make(parser.parse_args().out)
