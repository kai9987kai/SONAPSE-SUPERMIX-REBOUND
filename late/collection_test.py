"""Exercise reassembly on two local copies of disjoint development intervals."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil

from bench.files import save, sha, on_power
from bench.independent import require
from .collect import merge
from .common import REPORT, CACHE
from .runner import plan


def exercise():
    require(on_power(),"AC required")
    cfg,_=plan("development")
    src=REPORT/"runs/development"
    ref=sha(src/"seal.json")
    limit=cfg["shards"]
    cut=limit//2
    with TemporaryDirectory(dir=CACHE) as d:
        parent=Path(d)
        parts=[parent/"first",parent/"last"]
        for folder,(a,b) in zip(parts,[(0,cut),(cut,limit)],strict=True):
            folder.mkdir()
            shutil.copyfile(src/"plan.json",folder/"plan.json")
            for i in range(a,b):
                for ext in ("ok","jsonl.gz"):
                    name=f"{i:05d}.{ext}"
                    shutil.copyfile(src/name,folder/name)
        for label,subset,expected in (("short",parts[:1],"missing batch"),
                                      ("overlap",parts+parts[:1],"duplicate or extra batch")):
            try:
                merge(cfg,subset,parent/label)
            except ValueError as exc:
                require(expected in str(exc),"unexpected collection error")
            else:
                raise AssertionError("accepted "+label)
        reverse=merge(cfg,parts[::-1],parent/"combined")
        forward=merge(cfg,parts,parent/"combined")
        require(reverse==forward==ref,"different merged seal")
    return dict(panel="development",local_simulation=True,same_seal_both_orders=True,
                seal=ref,intervals=[[0,cut],[cut,limit]],rejected_missing=True,rejected_duplicate=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,default=CACHE/"assembly.json")
    args=p.parse_args()
    CACHE.mkdir(exist_ok=True,parents=True)
    data=exercise()
    save(args.out,data)
    print(data)
