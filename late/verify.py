"""Check the earlier kits, new evidence, locked identity and ZIP with the standard library."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys
from zipfile import ZipFile

BASE=Path(__file__).resolve().parents[1]
if __package__ in (None,""):
    sys.path.insert(0,str(BASE))
from cycle.verify import (h, check, payload as parent_payload, normal as parent_normal,
                          STUDY as EARLIER, PARENT as RC1)

PARENT="a986c1f4a513ff35fc27f0d97064d8263162717ff59c656e3189b43da6e9ec24"
STUDY="17ea0e7c6b930b01d6b443b7c4fd01d814f22be83807d4f6b2395ecfb3711095"
INDEX="late/SHA256SUMS"
MANIFEST="late/manifest.json"
VERSION="rebound-late-1"
GUARD="late/native/guard.wasm"
GUARD_SHA="1fea10672a524cbce170551958c3f1756727fd2ed6c5311a6fdb22e232b82773"
ORIGINAL_ZIP="358f98b2259808e1dc4a47fa0dab7be8c74280616e5cfe47c120af1b5a0b49e4"


def normal(name):
    path=PurePosixPath(name)
    check(".." not in path.parts,"traversal")
    return parent_normal(name)


def index(raw, extension):
    entries = {}
    seen = set()
    for line in raw.decode("utf-8").splitlines():
        value,name = line.split("  ",1)
        key = normal(name)
        check(key not in seen and re.fullmatch("[0-9a-f]{64}",value),"duplicate or malformed row")
        check(extension and name.startswith("late/") and name not in ("SHA256SUMS",INDEX),"index scope")
        seen.add(key)
        entries[name] = value
    check(entries,"empty index")
    return entries


def guard_inventory(files):
    check({k:v for k,v in files.items() if k.lower().endswith(".wasm")}=={GUARD:GUARD_SHA},
          "only the pinned model-free guard may be included")


def check_resume(read):
    """Check that the pre-interruption marker and stream lists are still exact prefixes."""
    pause=json.loads(read("late/reports/pause.json"))
    streams=json.loads(read("late/reports/development-streams.json"))
    replay=json.loads(read("late/reports/development-replay.json"))
    def signature(values):
        return h(json.dumps(values,separators=(",",":")).encode())
    check(len(streams)==replay["blocks"] and signature(streams)==replay["stream"],"development streams")
    check(pause["ac_connected"] is False and set(pause["completed"])=={"confirm","repeat","development"},
          "power record")
    for name,entry in pause["completed"].items():
        markers=streams if name=="development" else json.loads(
            read("late/reports/runs/"+name+"/seal.json"))["markers"]
        n=entry["count"]
        check(0<n<len(markers) and entry["evidence"]==("stream" if name=="development" else "marker")
              and signature(markers[:n])==entry["prefix_sha256"],"changed pre-pause work "+name)


def payload(read, names=None):
    check(h(read("cycle/SHA256SUMS"))==PARENT and h(read("SHA256SUMS"))==RC1,"wrong prior index")
    inherited=parent_payload(read,[k for k in names if not k.startswith("late/")] if names is not None else None)
    check(inherited["commitment"]==EARLIER and inherited["files"]==3143,"parent inventory")
    prior={"SHA256SUMS","cycle/SHA256SUMS"}
    for name in tuple(prior):
        prior.update(line.split("  ",1)[1] for line in read(name).decode().splitlines())
    current=index(read(INDEX),True)
    guard_inventory(current)
    expected=prior|set(current)|{INDEX}
    if names is not None:
        check(len(names)==len(expected) and set(names)==expected,"missing or duplicate ZIP entry")
    check(len({normal(x) for x in expected})==len(expected),"name collision")
    for name,digest in current.items():
        check(h(read(name))==digest,"file mismatch "+name)
    meta = json.loads(read(MANIFEST))
    check(meta["schema"]==VERSION and meta["parent_index"]==PARENT and meta["parent_zip"]==ORIGINAL_ZIP,"wrong edition")
    check(meta["includes_model"] is False and meta["published"] is False,"review inventory")
    check({k:v for k,v in current.items() if k!=MANIFEST}==meta["files"],"disagreeing inventories")
    source = json.loads(read("late/configs/freeze.json"))
    recorded = source.pop("commitment")
    check(h(json.dumps(source,sort_keys=True,separators=(",",":"),allow_nan=False).encode())
          ==recorded==meta["commitment"]==STUDY,"wrong prospective lock")
    for name,digest in source["files"].items():
        check(name in expected and h(read(name))==digest,"pre-study file changed "+name)
    check_resume(read)
    regenerated=json.loads(read("late/reports/regeneration.json"))
    inputs={"late/configs/"+name:value for name,value in regenerated["matched_files"].items()}
    check(len(inputs)==6 and all(source["files"].get(name)==value for name,value in inputs.items())
          and regenerated["masks"]==11296 and regenerated["layouts"]==65600,"population regeneration")
    summary = json.loads(read("late/reports/review.json"))
    check(summary["commitment"]==STUDY,"analysis lock")
    for key in ("statistical_pass","engineering_pass"):
        check(summary[key]==meta[key],"decision "+key)
    browser = json.loads(read("late/reports/browser.json"))
    standalone = json.loads(read("late/reports/standalone.json"))
    smoke = json.loads(read("late/reports/conformance-smoke.json"))
    check(standalone["sha256"]==GUARD_SHA and standalone["size"]==len(read(GUARD)) and
          standalone["imports"]==0 and standalone["state_bytes"]==32 and
          standalone["vector_sha256"]==smoke["vector_sha256"] and
          standalone["vectors"]==smoke["vectors"]["records"],"standalone guard parity")
    check(all(p in expected and h(read(p))==v for p,v in standalone["source"].items()),
          "standalone sources")
    web = json.loads(read("late/reports/browser-portable.json"))
    check(web["offline"] and not web["errors"] and web["count"]==standalone["vectors"] and
          web["invalid"]==smoke["vectors"]["invalid"] and
          web["files"]=={Path(k).name:current[k] for k in (GUARD,"late/native/guard-vectors.gz",
                        "late/native/portable.mjs","late/reports/timing-limit.svg")},"browser guard")
    check(set(summary["panels"])==set(standalone["panels"])=={"confirm","repeat"},"panel list")
    recording = read("late/studio/index.html")
    records = [entry for entry in browser["checks"] if not entry["live"]]
    check(len(records)==1 and h(recording)==records[0]["sha256"] and b'"runtime":{' not in recording,
          "unexpected browser build")
    cases = json.loads(read("late/reports/recorded-cases.json"))
    check(cases["html"]==h(recording) and cases["decisions"]==records[0]["checks"] and
          sum(p["events"] for p in cases["panels"].values())==records[0]["late_turns"],
          "recorded lab coverage")
    for name,checklist in summary["panels"].items():
        path = "late/reports/runs/"+name+"/seal.json"
        check(path in current and checklist["seal"]==current[path],"seal mismatch")
        check(cases["panels"][name]["seal"]==checklist["seal"] and
              cases["panels"][name]["events"]==checklist["opportunities"],"turn catalog")
        proof = standalone["panels"][name]
        replay = json.loads(read("late/reports/"+name+"-replay.json"))
        check(proof["seal"]==replay["seal"]==checklist["seal"] and proof["stream"]==replay["stream"]
              and all(proof[k]==checklist["new_"+k]==replay["new_"+k] for k in ("episodes","turns","ticks")),
              "standalone coverage")
    for tag in ("smoke","development"):
        root="late/reports/runs/"+tag+"/"
        seal=json.loads(read(root+"seal.json"))
        plan=json.loads(read(root+"plan.json"))
        check(seal["plan"]==current[root+"plan.json"] and len(seal["markers"])==plan["shards"],"open plan")
        for i,signature in enumerate(seal["markers"]):
            item=root+f"{i:05d}"
            check(signature==current[item+".ok"] and
                  json.loads(read(item+".ok"))["sha256"]==current[item+".jsonl.gz"],"open marker")
        evidence=json.loads(read("late/reports/"+tag+"-independent.json"))
        repeat=json.loads(read("late/reports/"+tag+"-replay.json"))
        check(evidence["seal"]==current[root+"seal.json"]==repeat["seal"] and repeat["complete"] and
              all(evidence[k]==repeat[k] for k in ("ticks","episodes","new_turns","new_ticks","new_episodes")),
              "incomplete exploratory replay")
    selection=json.loads(read("late/reports/development.json"))
    check(selection["choice"]==source["choice"]=="full-return" and selection["screen_passed"] and
          selection["seal"]==current["late/reports/runs/development/seal.json"],"selection rule")
    collected=json.loads(read("late/reports/collection.json"))
    check(collected["seal"]==selection["seal"] and collected["rejected_duplicate"] and
          collected["rejected_missing"] and collected["same_seal_both_orders"],"reassembly")
    for name,results in summary["panels"].items():
        root="late/reports/runs/"+name+"/"
        seal=json.loads(read(root+"seal.json"))
        plan=json.loads(read(root+"plan.json"))
        check(seal["plan"]==current[root+"plan.json"] and plan["choice"]==selection["choice"] and
              plan["lock"]==current["late/configs/freeze.json"] and
              len(seal["markers"])==plan["shards"]==464,"panel commitment")
        check(set(plan["arms"])==set(source["design"]["arms"]) and len(plan["arms"])==11,"arms")
        markers=[]
        for i,signature in enumerate(seal["markers"]):
            item=root+f"{i:05d}"
            marker=json.loads(read(item+".ok"))
            check(signature==current[item+".ok"] and marker["sha256"]==current[item+".jsonl.gz"] and
                  marker["index"]==i and marker["range"]==[32*i,32*i+32],"panel block")
            markers.append(marker)
        for k in ("ticks","episodes","new_ticks","new_episodes","new_turns"):
            check(results[k]==sum(x[k] for x in markers),"coverage "+k)
        check(results["episodes"]==199232 and results["tasks"]==18112 and
              len(results["gates"])==16,"study size")
        for suffix in ("","-independent","-directions","-mechanism","-coverage"):
            check(json.loads(read("late/reports/"+name+suffix+".json"))["seal"]==results["seal"],
                  "unrelated analysis")
        data=json.loads(read("late/reports/"+name+".json"))
        coverage=json.loads(read("late/reports/"+name+"-coverage.json"))
        check(coverage["registered"] is False and coverage["primary_only"] and
              coverage["rule"]==source["choice"] and data["required"]==14 and
              data["passes"]==results["required_passed"] and data["eligible"]==results["eligible"],
              "eligibility and outcomes")
        for role in ("C","M"):
            paths=coverage["parents"][role]
            actual=data["reach"]["structured"][role]
            check(paths["missions"]==actual["n"]==8192 and
                  sum(paths["reached"]["tried"].values())==actual["late_first"]["n"],
                  "late opportunities")
    check({entry["live"] for entry in browser["checks"]}=={True,False} and
          len(browser["checks"])==2 and all(x["offline"] and not x["console_errors"] and
              x["linked_examples"]==5 and x["group_filter"] and
              x["compact_tables"]==[w for w in x["widths"] if w<=980] and
              x["checks"]==cases["decisions"] and x["panels"]==2 and
              x["cases"]==cases["historical"]+cases["development"]+
                  sum(t["cases"] for t in cases["panels"].values()) for x in browser["checks"]),
          "browser coverage")
    return dict(edition=VERSION,base=len(prior),extension=len(current)+1,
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
