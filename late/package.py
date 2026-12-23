"""Construct a deterministic local supplement without modifying the earlier archives."""
import argparse
from io import BytesIO
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from bench.files import ROOT, read, save, sha
from .verify import (INDEX, MANIFEST, VERSION, PARENT, STUDY, GUARD, check, h, index,
                     payload, verify, guard_inventory, ORIGINAL_ZIP)

DEST = ROOT/"dist/SONAPSE-SUPERMIX-REBOUND-LATE.zip"
BASE = ROOT/"dist/SONAPSE-SUPERMIX-REBOUND-CYCLES.zip"
TYPES = {".md",".py",".json",".gz",".ok",".html",".css",".js",".cjs",".h",".c",".svg",".png",".csv"}


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT).decode().strip()


def inventory():
    source = read(ROOT/"late/configs/freeze.json")
    check(source["commitment"]==STUDY,"wrong experiment")
    check(not git("status","--porcelain","--untracked-files=normal"),"need a clean project")
    check(not git("diff","--name-only",source["parent"],"HEAD","--",".",":(exclude)late"),
          "base must be unchanged")
    files = {}
    for name in sorted(git("ls-files","--","late").splitlines()):
        if name in (INDEX, MANIFEST):
            continue
        path = ROOT/name
        check(name.startswith("late/") and (path.suffix in TYPES or name in
              ("late/.gitignore",GUARD,"late/native/portable.mjs","late/native/test_portable.mjs"))
              and not path.is_symlink(),
              "unplanned payload "+name)
        check(path.resolve().is_relative_to((ROOT/"late").resolve()),"outside extension")
        check(path.suffix!=".html" or name in ("late/studio/index.html","late/studio/template.html"),
              "only the recorded studio is distributable")
        files[name] = sha(path)
    guard_inventory(files)
    return files


def manifest(write=True):
    files = inventory()
    review = read(ROOT/"late/reports/review.json")
    required = {"late/"+name for name in ("VERDICT.md","README.md","REPRODUCE.md","reports/RESULTS.md",
               "DATA.md","ENGINEERING.md","DISTRIBUTION.md","HF_CARD.md","native/README.md","reports/units.csv.gz",
               "reports/late-turns.csv","reports/matched-turns.csv","reports/comparisons.csv","reports/timing-limit.svg",
               "reports/review.json","reports/recorded-cases.json","reports/standalone.json","reports/browser.json","reports/conformance.json","studio/index.html")}
    check(files.keys()>=required,"incomplete release")
    meta = dict(schema=VERSION,parent_index=PARENT,parent_zip=ORIGINAL_ZIP,commitment=STUDY,
                source_commit=git("rev-parse","HEAD"),engineering_pass=review["engineering_pass"],
                statistical_pass=review["statistical_pass"],published=False,includes_model=False,
                files=files)
    doc = (json.dumps(meta,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
    lines = {**files,MANIFEST:h(doc)}
    checksums = "".join(f"{v}  {k}\n" for k,v in sorted(lines.items())).encode()
    added = {MANIFEST:doc,INDEX:checksums}
    def candidate(name):
        return added[name] if name in added else (ROOT/name).read_bytes()
    verified = payload(candidate)
    if write:
        for name,value in added.items():
            save(ROOT/name,value)
        check(verify()==verified,"different written manifest")
    print(verified)


def member(z,name,data):
    info=ZipInfo(name,(2026,12,23,0,0,0))
    info.create_system=3
    info.external_attr=0o100644<<16
    z.writestr(info,data,compress_type=ZIP_DEFLATED,compresslevel=7)


def build(dest):
    files = inventory()
    check(files==read(ROOT/MANIFEST)["files"],"changed extension")
    check(sha(BASE)==ORIGINAL_ZIP,"wrong parent zip")
    verify()
    ext = index((ROOT/INDEX).read_bytes(),True)
    output=BytesIO()
    with ZipFile(BASE) as base, ZipFile(output,"w") as z:
        for name in sorted(base.namelist()):
            member(z,name,base.read(name))
        for name in sorted(set(ext)|{INDEX}):
            member(z,name,(ROOT/name).read_bytes())
    result = output.getvalue()
    save(dest,result)
    save(str(dest)+".sha256",f"{h(result)}  {dest.name}\n".encode("ascii"))
    print(verify(archive=dest))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--manifest",action="store_true")
    group.add_argument("--check",action="store_true",help="validate the proposed manifest without writing")
    group.add_argument("--zip",type=Path,nargs="?",const=DEST)
    args=parser.parse_args()
    if args.manifest or args.check:
        manifest(args.manifest)
    else:
        build(args.zip)
