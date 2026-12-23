"""Fetch only the pinned release. Verify data before importing upstream code."""
import argparse
import shutil
import subprocess
import sys
from .files import ROOT, sha

REF = "8fa39f85664ad89b6d35033883e03b14a6f0c362"
INDEX = "346e1954ea1e5316e55fd541808a47304a1cb1c3d7ad7b22f400df2d62e76090"
URL = "https://github.com/kai9987kai/SONAPSE-SUPERMIX-PARALLAX.git"
BASE = ROOT / ".upstream/p"


def check(full=False):
    if sha(BASE / "SHA256SUMS") != INDEX:
        raise ValueError("unrecognized inventory")
    files = {}
    for line in (BASE / "SHA256SUMS").read_text("utf8").splitlines():
        h, name = line.split("  ", 1)
        if name.startswith(("v1/parallax/", "PARALLAX/", "v1/upstream/")) or name == "v1/requirements.txt":
            if sha(BASE / name) != h:
                raise ValueError(f"upstream drift {name}")
            files[name] = h
    if full:
        if subprocess.check_output(["git","rev-parse","HEAD"], cwd=BASE).decode().strip() != REF:
            raise ValueError("wrong revision")
        subprocess.run([sys.executable, "-B", "release/verify.py"], cwd=BASE, check=True)
    return files


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--fetch", action="store_true")
    args = cli.parse_args()
    if args.fetch and not BASE.exists():
        if shutil.disk_usage(ROOT).free < 700_000_000:
            raise OSError("allow at least 700 MB free for checkout and experiments")
        BASE.mkdir(parents=True)
        for cmd in (["init"], ["config","core.autocrlf","false"],
                    ["fetch","--depth=1",URL,REF], ["checkout","--detach",REF]):
            subprocess.run(["git",*cmd], cwd=BASE, check=True)
    print("Imported files", len(check(True)))
    from .files import system
    print(system())


if __name__ == "__main__":
    main()
