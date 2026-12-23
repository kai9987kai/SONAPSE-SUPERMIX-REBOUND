"""Portable SHA-256 and ZIP membership verifier. Standard library only."""
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
import argparse

BASE = Path(__file__).resolve().parents[1]


def verify(source=BASE,archive=None):
    index = (source/"SHA256SUMS").read_bytes()
    entries = {}
    for line in index.decode().splitlines():
        h,name = line.split("  ",1)
        path = PurePosixPath(name)
        if (name in entries or ".." in path.parts or path.is_absolute() or "\\" in name
                or ":" in name or path.as_posix()!=name or not (source/name).resolve().is_relative_to(source.resolve())):
            raise ValueError("invalid or duplicate path")
        entries[name]=h
    for name,h in entries.items():
        if sha256((source/name).read_bytes()).hexdigest()!=h:
            raise ValueError("checksum mismatch "+name)
    meta = json.loads((source/"release/manifest.json").read_bytes())
    payload = {k:v for k,v in entries.items() if k!="release/manifest.json"}
    if payload!=meta["files"]:
        raise ValueError("manifest disagreement")
    if archive:
        with ZipFile(archive) as z:
            names = z.namelist()
            if len(names)!=len(entries)+1 or set(names)!=set(entries)|{"SHA256SUMS"}:
                raise ValueError("archive inventory")
            if z.read("SHA256SUMS")!=index:
                raise ValueError("inventory drift")
            for k,h in entries.items():
                if sha256(z.read(k)).hexdigest()!=h:
                    raise ValueError("wrong archived bytes "+k)
        sidecar = Path(str(archive)+".sha256")
        if sha256(archive.read_bytes()).hexdigest()!=sidecar.read_text().split()[0]:
            raise ValueError("archive checksum")
    print(meta["edition"],"verified",len(entries),"files", "and ZIP" if archive else "")


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--zip",type=Path)
    verify(archive=p.parse_args().zip)
