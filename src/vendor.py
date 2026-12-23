"""Locate the unmodified release, outside the REBOUND package."""
import os
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parents[1] / ".upstream" / "p"
V1 = BASE / "v1"
PILOT = BASE / "PARALLAX"
if not (V1 / "parallax" / "paired.py").exists():
    raise FileNotFoundError("Run python -m bench.setup --fetch first")
if Path(os.getenv("PARALLAX_PILOT", PILOT)).resolve() != PILOT.resolve():
    raise RuntimeError("unexpected PARALLAX_PILOT")
sys.path[:0] = [str(V1), str(PILOT)]
