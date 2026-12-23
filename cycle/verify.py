"""Verify the two checksum indexes in an extracted kit or a ZIP plus sidecar.

Only the Python standard library is used. No data regeneration and no model.
"""
import argparse
from hashlib import file_digest, sha256
import json
from pathlib import Path, PurePosixPath
import re
import stat
from zipfile import ZipFile

BASE = Path(__file__).resolve().parents[1]
PARENT = "62c2ed0fb5ffe8a0353843f86d88cbd58adb956afca130a463321b60d1f4164b"
STUDY = "e128dfc01a3267968d86bcbef6ef0f38c22e8d60c7adba16cf2c99b0ff63da70"
INDEX = "cycle/SHA256SUMS"
MANIFEST = "cycle/manifest.json"
VERSION = "rebound-cycles-1"
GUARD = "cycle/native/guard.wasm"
GUARD_SHA = "3b4e50ce93155931864d071684e6a2340ffafa8400224dca39e3884959a3f31a"


def check(ok, label):
    if not ok:
        raise ValueError(label)


def h(data):
    return sha256(data).hexdigest()


def normal(name):
    path = PurePosixPath(name)
    check(name and path.parts and not path.is_absolute() and path.as_posix()==name
          and not any(part.endswith((".", " ")) for part in path.parts)
          and "\\" not in name and ":" not in name and name.isprintable(),"invalid path "+name)
    return name.casefold()


def index(raw, extension):
    entries = {}
    seen = set()
    for line in raw.decode("utf-8").splitlines():
        value,name = line.split("  ",1)
        key = normal(name)
        check(key not in seen and re.fullmatch("[0-9a-f]{64}",value),"duplicate or malformed row")
        check(name.startswith("cycle/")==extension and name not in ("SHA256SUMS",INDEX),"index scope")
        seen.add(key)
        entries[name] = value
    check(entries,"empty index")
    return entries


def guard_inventory(files):
    check({k:v for k,v in files.items() if k.lower().endswith(".wasm")}=={GUARD:GUARD_SHA},
          "only the pinned model-free guard may be included")


def payload(read, names=None):
    parent = read("SHA256SUMS")
    check(h(parent)==PARENT,"different RC1")
    original = index(parent,False)
    current = index(read(INDEX),True)
    guard_inventory(current)
    expected = set(original) | set(current) | {INDEX, "SHA256SUMS"}
    if names is not None:
        check(len(names)==len(expected) and set(names)==expected,"missing or unexpected ZIP entry")
    check(len({normal(x) for x in expected})==len(expected),"name collision")
    for name,digest in {**original,**current}.items():
        check(h(read(name))==digest,"file mismatch "+name)
    meta = json.loads(read(MANIFEST))
    check(meta["schema"]==VERSION and meta["parent_index"]==PARENT,"wrong edition")
    check(meta["includes_model"] is False and meta["published"] is False,"review inventory")
    check({k:v for k,v in current.items() if k!=MANIFEST}==meta["files"],"disagreeing inventories")
    source = json.loads(read("cycle/configs/freeze.json"))
    recorded = source.pop("commitment")
    check(h(json.dumps(source,sort_keys=True,separators=(",",":"),allow_nan=False).encode())
          ==recorded==meta["commitment"]==STUDY,"wrong prospective lock")
    for name,digest in source["files"].items():
        check(name in expected and h(read(name))==digest,"pre-study file changed "+name)
    summary = json.loads(read("cycle/reports/review.json"))
    check(summary["commitment"]==STUDY,"analysis lock")
    for key in ("statistical_pass","engineering_pass"):
        check(summary[key]==meta[key],"decision "+key)
    browser = json.loads(read("cycle/reports/browser.json"))
    standalone = json.loads(read("cycle/reports/standalone.json"))
    smoke = json.loads(read("cycle/reports/conformance-smoke.json"))
    check(standalone["sha256"]==GUARD_SHA and standalone["size"]==len(read(GUARD)) and
          standalone["imports"]==0 and standalone["state_bytes"]==19 and
          standalone["vector_sha256"]==smoke["vector_sha256"] and
          standalone["vectors"]==smoke["vectors"]["records"],"standalone guard parity")
    check(all(p in expected and h(read(p))==v for p,v in standalone["source"].items()),
          "standalone sources")
    web = json.loads(read("cycle/reports/browser-portable.json"))
    check(web["offline"] and not web["errors"] and web["count"]==standalone["vectors"] and
          web["invalid"]==smoke["vectors"]["invalid"] and
          web["files"]=={Path(k).name:current[k] for k in (GUARD,"cycle/native/guard-vectors.gz",
                        "cycle/native/portable.mjs","cycle/reports/timing-limit.svg")},"browser guard")
    check(set(summary["panels"])==set(standalone["panels"])=={"confirm","repeat"},"panel list")
    recording = read("cycle/studio/index.html")
    records = [entry for entry in browser["checks"] if not entry["live"]]
    check(len(records)==1 and h(recording)==records[0]["sha256"] and b'"runtime":{' not in recording,
          "unexpected browser build")
    cases = json.loads(read("cycle/reports/recorded-cases.json"))
    check(cases["html"]==h(recording) and cases["decisions"]==records[0]["checks"] and
          sum(p["events"] for p in cases["panels"].values())==records[0]["alternating_turns"],
          "recorded lab coverage")
    for name,checklist in summary["panels"].items():
        path = "cycle/reports/runs/"+name+"/seal.json"
        check(path in current and checklist["seal"]==current[path],"seal mismatch")
        check(cases["panels"][name]["seal"]==checklist["seal"] and
              cases["panels"][name]["events"]==checklist["opportunities"],"turn catalog")
        proof = standalone["panels"][name]
        replay = json.loads(read("cycle/reports/"+name+"-replay.json"))
        check(proof["seal"]==replay["seal"]==checklist["seal"] and proof["stream"]==replay["stream"]
              and all(proof[k]==checklist["new_"+k]==replay["new_"+k] for k in ("episodes","turns","ticks")),
              "standalone coverage")
    early = json.loads(read("cycle/reports/resume-prefix.json"))
    final = json.loads(read("cycle/reports/runs/repeat/seal.json"))
    check(early["panel"]=="repeat" and early["plan"]==final["plan"] and
          early["range"]==[0,early["count"]]==[0,441],"resumption plan")
    stamps = json.dumps(final["markers"][:early["count"]],separators=(",",":")).encode()
    check(early["markers"]==h(stamps),"a completed batch changed after resumption")
    collected = json.loads(read("cycle/reports/collection.json"))
    check(collected["seal"]==summary["panels"]["confirm"]["seal"],"reassembled confirmation")
    return dict(edition=VERSION,base=len(original)+1,extension=len(current)+1,
                files=len(expected),commitment=recorded)


def verify(folder=BASE, archive=None):
    if archive is None:
        base = Path(folder).resolve()
        def local(name):
            path = (base/name).resolve()
            check(path.is_relative_to(base),"outside kit")
            return path.read_bytes()
        return payload(local)
    archive = Path(archive)
    with archive.open("rb") as stream:
        value = file_digest(stream,"sha256").hexdigest()
    expected = Path(str(archive)+".sha256").read_text("ascii").strip()
    check(expected==value+"  "+archive.name,"archive sidecar")
    with ZipFile(archive) as z:
        for item in z.infolist():
            normal(item.filename)
            check(not item.is_dir() and not stat.S_ISLNK(item.external_attr>>16),"non-file in kit")
        result = payload(z.read,z.namelist())
    return dict(**result,sha256=value)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--zip",type=Path)
    parser.add_argument("--folder",type=Path,default=BASE)
    args=parser.parse_args()
    print(json.dumps(verify(args.folder,args.zip),sort_keys=True))
