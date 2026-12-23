"""Prospective plan inputs shared by smoke, development and both frozen panels."""
from bench.files import ROOT, sha, read
from cycle.lock import verify as prior
from .common import HERE, STUDY, LOCKED, REPORT

GRID = ("full-return","core-return","full-any","core-any")
BASE = ("M0","C0","C1","M1","C2","MX","CX")
NEW = ("MF","CF","ML","CL")


def labels(panel):
    if panel in LOCKED:
        return list(BASE+NEW)
    return list(BASE)+[arm+"."+setting for setting in GRID for arm in NEW]


def dependencies():
    checked=prior()
    if checked["commitment"]!=STUDY["parent_lock"] or list(BASE+NEW)!=STUDY["arms"]:
        raise ValueError("wrong cycle study or roster")
    return checked


def implementations():
    local=("__init__.py","common.py","boards.py","policy.py","guard.py","trial.py","runner.py",
           "design.json","basis.py","DEVELOPMENT.md","selection.py")
    shared=("cycle/policy.py","cycle/guard.py","cycle/runner.py","cycle/lock.py",
            "src/controller.py","src/guard.py","src/vendor.py","bench/setup.py",
            "bench/shards.py","bench/agent_run.py","bench/layout.py","bench/files.py")
    return {p.relative_to(ROOT).as_posix():sha(p) for p in
            sorted([HERE/name for name in local]+[ROOT/p for p in shared])}


def choice():
    value=read(REPORT/"development.json")["choice"]
    if value not in GRID:
        raise ValueError("unregistered search rule")
    return value
