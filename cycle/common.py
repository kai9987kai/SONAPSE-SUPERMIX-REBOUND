"""Identifiers and data access. No model, policy or simulator imports."""
import gzip
import json
from pathlib import Path
from bench.files import ROOT, read, digest

HERE = Path(__file__).resolve().parent
STUDY = read(HERE/"design.json")
SPECS = STUDY["panels"]
LOCKED = tuple(STUDY["analysis"]["panels"])
CONFIG = HERE/"configs"
REPORT = HERE/"reports"
CACHE = ROOT/".work/cycle"


def load(panel, folder=CONFIG):
    raw = gzip.decompress((folder/f"{panel}.jsonl.gz").read_bytes())
    ident = read(folder/"splits.json")["panels"][panel]
    if digest(raw) != ident["logical"]:
        raise ValueError("changed cohort")
    return list(map(json.loads,raw.splitlines()))
