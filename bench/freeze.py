"""Create the internal prospective lock once, before any test deployment."""
from pathlib import Path
import subprocess
from .files import ROOT, read, save, sha, digest, canonical, utc
from .setup import check, REF
from .shards import COMMON, LOCKED, sources
from .development import select

LOCK = ROOT/"configs/freeze.json"


def files():
    paths = set(sources()) | {"PROTOCOL.md","configs/selector.json","configs/splits.json",
                    "reports/development.json","reports/runs/train/seal.json",
                    "reports/runs/development/seal.json","configs/decisions.json",
                    "configs/labels.jsonl.gz","configs/choices.jsonl.gz",
                    "runtime/c99/rebound.c","runtime/c99/rebound.h",
                    "runtime/c99/adapter.c","runtime/c99/adapter.h"}
    paths.update(f"configs/{n}.jsonl.gz" for n in ("smoke","train","development",*LOCKED))
    paths.update("bench/"+p+".py" for p in ("development","learn","freeze","stats","independent","score","timing","replay"))
    paths.update(p.relative_to(ROOT).as_posix() for p in (ROOT/"src").rglob("*.py"))
    return {k:sha(ROOT/k) for k in sorted(paths)}


def verify():
    lock = read(LOCK)
    if (lock["files"]!=files() or lock["upstream"]!=check() or lock["ref"]!=REF or
            lock["decisions"]!=read(ROOT/"configs/decisions.json")):
        raise ValueError("sealed code, sources or design changed")
    if digest(canonical({k:v for k,v in lock.items() if k!="commitment"}))!=lock["commitment"]:
        raise ValueError("invalid commitment")
    return lock


def main():
    if LOCK.exists():
        print("verified",verify()["commitment"])
        return
    if any((ROOT/"reports/runs"/n).exists() for n in LOCKED):
        raise ValueError("pre-existing outcome folder")
    cfg = read(ROOT/"configs/selector.json")
    fixed = select(ROOT/"reports/runs/development")
    if canonical(fixed)!=canonical(read(ROOT/"reports/development.json")) or fixed["threshold"]!=cfg["threshold"]:
        raise ValueError("selection mismatch")
    if cfg["train_seal"]!=sha(ROOT/"reports/runs/train/seal.json") or cfg["validation_seal"]!=fixed["parent"]:
        raise ValueError("misaligned selector")
    tracked = files()
    for k,expected in tracked.items():
        if digest(subprocess.check_output(["git","show","HEAD:"+k],cwd=ROOT))!=expected:
            raise ValueError("commit all freeze inputs first: "+k)
    arms = list(COMMON)+(["C3"] if cfg["eligible"] else [])
    data = dict(schema="rebound-internal-1",frozen=utc(),ref=REF,upstream=check(),
                arms=arms,chosen="C3" if cfg["eligible"] else "C1",threshold=cfg["threshold"],
                files=tracked,decisions=read(ROOT/"configs/decisions.json"),
                source_commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT).decode().strip())
    data["commitment"] = digest(canonical(data))
    save(LOCK,data)
    print(verify()["commitment"])


if __name__=="__main__":
    main()
