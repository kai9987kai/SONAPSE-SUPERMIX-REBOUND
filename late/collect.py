"""Collect disjoint assignment intervals without replacing a single outcome.

Copy both laptops' panel directories to local storage before use. This utility
does not perform network transfers or touch the archived evidence directory.
"""
import argparse
import gzip
from pathlib import Path

from bench.files import digest, on_power, read, save, sha
from bench.independent import require
from bench.shards import seal, validate
from .common import REPORT, SPECS
from .runner import plan


def merge(cfg, parts, out):
    out=Path(out).resolve()
    require(not any(out.is_relative_to(p.resolve()) for p in (REPORT, REPORT.parents[1]/'cycle/reports', REPORT.parents[1]/'reports')),"keep the archived evidence separate")
    require(parts,"no local parts")
    paths=[Path(p).resolve() for p in parts]
    require(all(not out.is_relative_to(x) and not x.is_relative_to(out) for x in paths),
            "use distinct input and output directories")
    expected=sha(paths[0]/"plan.json")
    source={}
    for root in paths:
        if not on_power():
            raise RuntimeError('AC required to collect batches')
        require(sha(root/"plan.json")==expected and read(root/"plan.json")==cfg,"incompatible plan")
        require(not list(root.glob("invalid-*.json")),"invalid group in part")
        ok={f.name[:-3] for f in root.glob("*.ok")}
        data={f.name[:-9] for f in root.glob("*.jsonl.gz")}
        require(ok and ok==data,"unpaired or empty part")
        for tag in sorted(ok):
            require(len(tag)==5 and tag.isascii() and tag.isdecimal(),"unrecognized batch name")
            i=int(tag)
            require(i not in source and i<cfg["shards"],"duplicate or extra batch")
            marker=validate(root,cfg,i)
            file=root/(tag+".jsonl.gz")
            require(digest(gzip.decompress(file.read_bytes()))==marker["logical"],"uncompressed digest")
            source[i]=(file,root/(tag+".ok"),marker["sha256"],sha(root/(tag+".ok")))
    require(set(source)==set(range(cfg["shards"])),"missing batch")
    require(not list(out.glob("invalid-*.json")),"invalid outcome in destination")
    planned={"plan.json","seal.json"}|{f.name for row in source.values() for f in row[:2]}
    require(all(f.name in planned for f in out.glob("*")),"different destination material")
    save(out/"plan.json",cfg)
    for i,(file,marker,packed,receipt) in sorted(source.items()):
        for original,expected in ((file,packed),(marker,receipt)):
            content=original.read_bytes()
            require(digest(content)==expected,"source changed during collection")
            save(out/original.name,content)
    seal(out,cfg)
    return sha(out/"seal.json")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("panel",choices=SPECS)
    p.add_argument("parts",type=Path,nargs="+")
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    if args.panel!="smoke" and not on_power():
        raise SystemExit("connect mains power")
    spec,_=plan(args.panel)
    merge(spec,args.parts,args.out)
