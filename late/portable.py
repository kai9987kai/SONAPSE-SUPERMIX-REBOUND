"""Rebuild the model-free WebAssembly guard and compare it to sealed decision streams."""
import argparse
from collections import Counter
import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from bench.files import ROOT, canonical, digest, on_power, read, save, sha
from bench.independent import require
from .common import HERE, LOCKED, CACHE, REPORT

BASE=ROOT/"runtime/c99"
NATIVE=HERE/"native"
GUARD=NATIVE/"guard.wasm"
PARENT=ROOT/"cycle/native"
SOURCES=(BASE/"rebound.c",PARENT/"cycle.c",NATIVE/"late.c")
TEST=NATIVE/"test_portable.mjs"
FLAGS=("--target=wasm32","-std=c99","-Oz","-Wall","-Wextra","-Werror","-Wconversion","-Wshadow",
       "-ffreestanding","-fno-builtin","-nostdlib")
LINK=("-Wl,--no-entry,--strip-all,--export-memory,--export=__heap_base,"
      "--export=rb_late_reset,--export=rb_late_restore,--export=rb_late_step,"
      "-z,stack-size=4096,--initial-memory=65536,--max-memory=65536")


def build(out):
    """Single 64 KiB page, no network, libraries, model, or controller symbols."""
    names=(*SOURCES,BASE/"rebound.h",PARENT/"cycle.h",NATIVE/"late.h",NATIVE/"portable.mjs",TEST,
           NATIVE/"guard-vectors.gz",Path(__file__))
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/"standalone.wasm"
        check_output(["clang",*FLAGS,"-I",BASE,"-I",PARENT,*SOURCES,LINK,"-o",path])
        result=json.loads(check_output(["node",TEST,path]))
        require(sha(path)==result["sha256"] and result["imports"]==0 and result["memory"]==65536,
                "standalone module")
        save(out,path.read_bytes())
    return dict(**result,source={p.relative_to(ROOT).as_posix():sha(p) for p in names},
                compiler=check_output(["clang","--version"],text=True).splitlines()[0],
                node=check_output(["node","-v"],text=True).strip(),
                architecture=check_output(["node","-p","process.arch"],text=True).strip(),
                state_bytes=32,flags=[*FLAGS,LINK])


def compare(panel,module):
    replay=read(REPORT/f"{panel}-replay.json")
    seal=sha(REPORT/"runs"/panel/"seal.json")
    require(panel in LOCKED and replay["seal"]==seal and replay["complete"],"exact replay required")
    directory=CACHE/"replay"/panel/seal
    hashes=[]
    observed=Counter()
    for start in range(0,replay["blocks"],16):
        if not on_power():
            raise RuntimeError("resume the full check on AC")
        end=min(start+16,replay["blocks"])
        batch=json.loads(check_output(["node",TEST,module,directory,str(start),str(end)]))
        stream=batch.pop("streams")
        require(len(stream)==end-start,"batch size")
        hashes.extend(stream)
        observed.update(batch)
        if end%128==0 or end==replay["blocks"]:
            print(panel,end,"batches",observed["ticks"],"commands",flush=True)
    require(digest(canonical(hashes))==replay["stream"],"different decision stream")
    require(dict(observed)=={k:replay["new_"+k] for k in ("episodes","ticks","turns")},
            "incomplete standalone replay")
    return dict(seal=seal,stream=replay["stream"],**observed)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,default=CACHE/"portable/guard.wasm")
    p.add_argument("--full",action="store_true",help="also verify original replay caches on AC")
    p.add_argument("--report",type=Path)
    args=p.parse_args()
    result=build(args.out)
    if args.full:
        result["panels"]={k:compare(k,args.out) for k in LOCKED}
    if args.report:
        save(args.report,result)
    print("Built",args.out,result["size"],"bytes",result["sha256"])
    print("Matches packaged bytes",GUARD.exists() and sha(GUARD)==result["sha256"])


if __name__=="__main__":
    main()
