"""Prospective source, design, inventory and analysis lock for the ABAB comparison."""
import io
import subprocess
from zipfile import ZipFile
from bench.files import ROOT, read, save, sha, canonical, digest, utc
from bench.freeze import verify as original
from .common import CONFIG, HERE, LOCKED, REPORT, STUDY

LOCK=CONFIG/"freeze.json"
RUN_FILES=("common.py","boards.py","policy.py","guard.py","trial.py","runner.py","lock.py","design.json")
ANALYSIS=("population.py","audit.py","devices.py","independent.py","score.py","PROTOCOL.md",
          "tests/test_guard.py","tests/test_study.py","precision.py","timing.py","__init__.py")


def hashes(paths):
    return {p.relative_to(ROOT).as_posix():sha(p) for p in sorted(paths)}


def implementations():
    return hashes([HERE/name for name in RUN_FILES]+
                  [ROOT/p for p in ("src/controller.py","src/guard.py","src/vendor.py",
                    "bench/shards.py","bench/agent_run.py","bench/layout.py","bench/files.py")])


def dependencies():
    v=original()
    if v["commitment"]!=STUDY["parent_lock"]:
        raise ValueError("unexpected RC1 design")
    return v


def files():
    paths=[HERE/p for p in RUN_FILES+ANALYSIS]
    paths.extend(CONFIG/p for p in ("devices.json","splits.json","smoke.jsonl.gz",
                                     "confirm.jsonl.gz","repeat.jsonl.gz"))
    paths.extend(REPORT/p for p in ("devices.json","layouts.json","precision.json","smoke-independent.json",
                                      "smoke-replay.json","timing.json",
                                      "runs/smoke/seal.json","runs/smoke/plan.json","runs/smoke/00000.ok",
                                      "runs/smoke/00000.jsonl.gz"))
    paths.extend(ROOT/p for p in ("bench/device_review.py","configs/freeze.json","SHA256SUMS"))
    return hashes(paths)


def verify():
    v=read(LOCK)
    base=dependencies()
    if v["files"]!=files() or v["design"]!=STUDY or v["upstream"]!=base["upstream"]:
        raise ValueError("cycle lock mismatch")
    if v["commitment"]!=digest(canonical({k:x for k,x in v.items() if k!="commitment"})):
        raise ValueError("invalid cycle commitment")
    return v


def main():
    if LOCK.exists():
        print("Verified cycle lock",verify()["commitment"])
        return
    if any((REPORT/"runs"/p).exists() for p in LOCKED):
        raise ValueError("outcome directory predates the lock")
    base=dependencies()
    contents=files()
    from .runner import plan
    cfg,_=plan("smoke")
    if read(REPORT/"runs/smoke/plan.json")!=cfg:
        raise ValueError("smoke must exercise the final runner")
    smoke=read(REPORT/"smoke-independent.json")
    replay=read(REPORT/"smoke-replay.json")
    if not (smoke["seal"]==replay["seal"]==sha(REPORT/"runs/smoke/seal.json")
            and replay["complete"] and replay["episodes"]==smoke["episodes"]==441
            and replay["ticks"]==smoke["ticks"]):
        raise ValueError("smoke verification missing")
    if (read(REPORT/"layouts.json")["rosters"]!=sha(CONFIG/"splits.json") or
            read(REPORT/"devices.json")["device_list"]!=sha(CONFIG/"devices.json")):
        raise ValueError("unverified cohorts")
    timing=read(REPORT/"timing.json")
    if (timing["state_bytes"]!=STUDY["guard_bytes"] or
            any(timing["ticks"][k]["p95_us"]>=STUDY["analysis"]["p95_us"] for k in STUDY["arms"])):
        raise ValueError("timing or memory gate failed")
    def git(*args):
        return subprocess.check_output(["git",*args],cwd=ROOT)
    commit=git("rev-parse","HEAD").decode().strip()
    git("merge-base","--is-ancestor",STUDY["parent"],commit)
    with ZipFile(io.BytesIO(git("archive","--format=zip",commit,"--",*contents))) as z:
        for name,key in contents.items():
            if digest(z.read(name))!=key:
                raise ValueError("commit all prospective files before locking: "+name)
    data=dict(version="cycle-lock-1",source=commit,parent=STUDY["parent"],files=contents,
              upstream=base["upstream"],design=STUDY,utc=utc())
    data["commitment"]=digest(canonical(data))
    save(LOCK,data)
    print("Frozen at",commit,verify()["commitment"])


if __name__=="__main__":
    main()
