"""Internal pre-outcome commitment covering the rule, tests, cohorts and analysis."""
import io
import subprocess
from zipfile import ZipFile
from bench.files import ROOT, read, save, sha, canonical, digest, utc
from bench.shards import seal
from .common import HERE, REPORT, CONFIG, STUDY, LOCKED, CACHE, SPECS
from .basis import implementations, choice, dependencies

LOCK=CONFIG/"freeze.json"


def inputs():
    result=implementations()
    extra=["audit.py","devices.py","population.py","window.py","independent.py","score.py","lock.py",
           "directions.py","diagnostic.py",
           "timing.py","precision.py","PROTOCOL.md","tests/test_guard.py","tests/test_window.py","tests/test_study.py",
           "configs/devices.json","configs/splits.json","reports/history.json","reports/devices.json",
           "reports/layouts.json","reports/precision.json","reports/smoke-independent.json",
           "reports/smoke-replay.json","reports/development-independent.json","reports/development.json",
           "reports/timing.json"]
    extra.extend("configs/"+name+".jsonl.gz" for name in SPECS)
    paths=[HERE/k for k in extra]
    paths.extend(ROOT/p for p in ("configs/freeze.json","SHA256SUMS","cycle/SHA256SUMS","cycle/configs/freeze.json",
        "cycle/common.py","cycle/population.py","cycle/boards.py","cycle/devices.py","cycle/audit.py","cycle/independent.py",
        "cycle/last_item.py","cycle/review.py","release/review.py",
        "bench/device_review.py","bench/independent.py","bench/score.py","bench/stats.py","bench/cohort.py",
        "bench/timing.py","bench/freeze.py","bench/history.py","requirements.txt"))
    for name in ("smoke","development"):
        folder=REPORT/"runs"/name
        paths.extend([folder/"plan.json",folder/"seal.json"])
        for i in range(read(folder/"plan.json")["shards"]):
            paths.extend([folder/f"{i:05d}.ok",folder/f"{i:05d}.jsonl.gz"])
    result.update({p.relative_to(ROOT).as_posix():sha(p) for p in paths})
    return result


def verify():
    v=read(LOCK)
    base=dependencies()
    if (v["parent"]!=STUDY["parent"] or v["files"]!=inputs() or v["design"]!=STUDY or
            v["choice"]!=choice() or v["upstream"]!=base["upstream"]):
        raise ValueError("late search lock mismatch")
    if v["commitment"]!=digest(canonical({k:x for k,x in v.items() if k!="commitment"})):
        raise ValueError("invalid study commitment")
    return v


def checks():
    from .runner import plan
    from .selection import select
    for name,n in (("smoke",1127),("development",83168)):
        folder=REPORT/"runs"/name
        cfg,_=plan(name)
        seal(folder,cfg)
        sheet=read(REPORT/f"{name}-independent.json")
        if (sheet["episodes"]!=n or sheet["groups"]!=cfg["groups"] or
                sheet["seal"]!=sha(folder/"seal.json") or sheet["panel"]!=name):
            raise ValueError("unverified exploratory cohort")
        if name=="smoke":
            replay=read(REPORT/"smoke-replay.json")
            if (not replay["complete"] or any(sheet[k]!=replay[k] for k in
                    ("seal","ticks","new_ticks","new_turns","new_episodes","episodes","groups"))):
                raise ValueError("smoke replay missing")
        elif select(folder)!=read(REPORT/"development.json"):
            raise ValueError("development selection mismatch")
    if (read(REPORT/"layouts.json")["rosters"]!=sha(CONFIG/"splits.json") or
            read(REPORT/"devices.json")["device_list"]!=sha(CONFIG/"devices.json")):
        raise ValueError("roster audits missing")
    timing=read(REPORT/"timing.json")
    if (timing["choice"]!=choice() or timing["state_bytes"]!=STUDY["guard_bytes"] or
            any(timing["ticks"][k]["p95_us"]>=STUDY["analysis"]["p95_us"] for k in STUDY["arms"])):
        raise ValueError("timing or state limit")


def main():
    if LOCK.exists():
        print("Verified late-search lock",verify()["commitment"])
        return
    if any((root/name).exists() for root in (CACHE/"runs",REPORT/"runs") for name in LOCKED):
        raise ValueError("outcome directory predates commitment")
    base=dependencies()
    checks()
    contents=inputs()
    def git(*args):
        return subprocess.check_output(["git",*args],cwd=ROOT)
    commit=git("rev-parse","HEAD").decode().strip()
    git("merge-base","--is-ancestor",STUDY["parent"],commit)
    with ZipFile(io.BytesIO(git("archive","--format=zip",commit,"--",*contents))) as z:
        for name,key in contents.items():
            if digest(z.read(name))!=key:
                raise ValueError("uncommitted input "+name)
    data=dict(version="late-search-1",source=commit,parent=STUDY["parent"],files=contents,
              upstream=base["upstream"],choice=choice(),design=STUDY,utc=utc())
    data["commitment"]=digest(canonical(data))
    save(LOCK,data)
    print("Frozen at",commit,verify()["commitment"])


if __name__=="__main__":
    main()
