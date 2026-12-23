"""Export only staged public-candidate project files. No publishing or upstream bytes."""
import argparse
import io
from pathlib import Path
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from bench.files import ROOT, sha, save, read
from .verify import verify


def files():
    selected = {}
    names = subprocess.check_output(["git","ls-files","-z"],cwd=ROOT).decode().split("\0")
    dirty = set(subprocess.check_output(["git","diff","--name-only","-z"],cwd=ROOT).decode().split("\0"))
    for name in sorted(filter(None,names)):
        if name in ("release/manifest.json","SHA256SUMS","reports/upstream-tests.txt"):
            continue
        p = ROOT/name
        if (name in dirty or p.is_symlink() or not p.resolve().is_relative_to(ROOT) or
                name.startswith((".work/",".upstream/","dist/","REBOUND-Live")) or p.suffix.lower() in (
                ".pico",".apex",".exe",".dll",".lock",".part",".pem",".key",".wasm",".obj",".lib",".so")):
            raise ValueError("unexpected file "+name)
        raw = p.read_bytes()
        if b"C:\\Users\\" in raw or (p.suffix==".html" and b'"runtime":{"binary"' in raw):
            raise ValueError("local-only asset "+name)
        selected[name]=sha(p)
    return selected


def archive(out,edition):
    entries = files()
    for name in ("README.md","SOURCES.md","PROTOCOL.md","VERDICT.md","REPRODUCE.md",
                 "MODEL_CARD.md","LIMITATIONS.md","NEGATIVE_RESULTS.md","studio/index.html",
                 "reports/upstream-tests-public.txt","reports/browser.json","reports/native.json"):
        if name not in entries:
            raise ValueError("missing "+name)
    if edition=="rc1":
        for name in ("confirm","repeat"):
            seal = entries[f"reports/runs/{name}/seal.json"]
            for suffix in ("","-independent","-replay","-directions"):
                key = f"reports/{name}{suffix}.json"
                if key not in entries or read(ROOT/key)["seal"]!=seal:
                    raise ValueError("missing matched panel receipt "+key)
        for name in ("reports/RESULTS.md","reports/review.json","reports/timing.json","reports/tests.txt"):
            if name not in entries:
                raise ValueError("missing verification "+name)
    viewer = next(x for x in read(ROOT/"reports/browser.json")["checks"] if x["mode"]=="recorded")
    if viewer["sha256"]!=entries["studio/index.html"] or viewer["console_errors"] or not viewer["offline"]:
        raise ValueError("unverified viewer")
    lock = read(ROOT/"configs/freeze.json")
    if any(entries.get(k)!=v for k,v in lock["files"].items()):
        raise ValueError("unfrozen content")
    # Rehearsals get a separate inventory, leaving the final manifest untouched.
    source = ROOT if edition=="rc1" else out/"engineering"
    if source!=ROOT:
        for name in entries:
            save(source/name,(ROOT/name).read_bytes())
    meta = dict(project="SONAPSE-SUPERMIX-REBOUND",edition=edition,files=entries,
                source_ref=lock["ref"],protocol_commitment=lock["commitment"],controller=lock["chosen"],
                private_assets_excluded=True,reference="M0",license="see SOURCES.md and release/PUBLISH.md")
    manifest = save(source/"release/manifest.json",meta)
    entries["release/manifest.json"]=sha(manifest)
    lines = "".join(f"{v}  {k}\n" for k,v in sorted(entries.items()))
    save(source/"SHA256SUMS",lines.encode())
    data = io.BytesIO()
    with ZipFile(data,"w",compression=ZIP_DEFLATED) as archive:
        for name in sorted([*entries,"SHA256SUMS"]):
            info = ZipInfo(name,(2026,12,22,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info,(source/name).read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=6)
    path = save(out/("SONAPSE-SUPERMIX-REBOUND-"+edition+".zip"),data.getvalue())
    save(Path(str(path)+".sha256"),(sha(path)+"  "+path.name+"\n").encode())
    verify(source,path)
    print(path,path.stat().st_size,sha(path))


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out",type=Path,default=ROOT/"dist")
    p.add_argument("--edition",choices=["engineering","rc1"],default="rc1")
    a = p.parse_args()
    archive(a.out,a.edition)
