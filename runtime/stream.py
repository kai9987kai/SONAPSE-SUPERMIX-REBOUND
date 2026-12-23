"""Local conformance inputs from frozen Python traces. No binaries in the release."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import gzip
from pathlib import Path
import shutil
from bench.files import ROOT, canonical, digest, on_power, read, save, sha
from bench.shards import records, plan, LOCKED
from bench.agent_run import run
from bench.layout import restore, regimes
from parallax.worlds import Timeline
from .check import EVENTS

CACHE = ROOT/".work/conformance"
# Each observed value is canonical float32 +0, +1 or -1. Store only its
# high byte after checking that all original 220 bytes round-trip exactly.
RESTORE = {0:bytes(4), 63:bytes.fromhex("0000803f"), 191:bytes.fromhex("000080bf")}
SIZE = 75


def tick(f):
    obs = bytes.fromhex(f["obs"])
    tags = obs[3::4]
    if b"".join(map(RESTORE.__getitem__, tags)) != obs:
        raise ValueError("unexpected binary32 representation")
    code = f["action"] + (0 if f["reason"]=="off" else 4*EVENTS.index(f["reason"]))
    expected = bytes((code, f["proposal"], f["shadow"], f["calls"], f["probe"],
                      f["active"], f["local"] if f["active"] else 255,
                      f["donor"] if f["active"] else 255, f["revoked"], f["mask"] is not None))
    record = tags + expected + bytes.fromhex(f["state"])
    if len(record) != SIZE:
        raise ValueError("record size")
    return record


def block(args):
    path, key, groups, h = args
    path.parent.mkdir(exist_ok=True,parents=True)
    meta = path.with_suffix(".json")
    if meta.exists():
        record = read(meta)
        if record["key"] != key or record["packed"] != sha(path):
            raise ValueError("stale conformance input")
        return record
    if not on_power():
        raise RuntimeError("AC required")
    data = bytearray()
    episodes = frames = interventions = 0
    for g, item in groups:
        if g["id"] != item["id"]:
            raise ValueError("mistaken identity")
        world = restore(g)
        for r in regimes(g):
            tl = Timeline(g, r, world)
            for arm, expected in sorted(item["results"][r].items()):
                row, events, _ = run(tl, item["donor"], arm, h, trace=True)
                if row != expected:
                    raise ValueError((g["split"],g["id"],r,arm,"replay mismatch"))
                mode = 1 if arm[0] == "M" else 2
                guard = 0 if arm.endswith("0") else (1 if arm=="C1" else 2)
                data.extend(bytes.fromhex(row["packet"]) + bytes((mode,guard,h,len(events))))
                for f in events:
                    data.extend(tick(f))
                episodes += 1
                frames += len(events)
                interventions += row["cost"]
    if len(data) != 8*episodes+SIZE*frames:
        raise ValueError("misaligned stream")
    save(path, gzip.compress(bytes(data),compresslevel=1,mtime=0))
    record = dict(key=key, packed=sha(path), logical=digest(data), episodes=episodes,
                  frames=frames, interventions=interventions)
    save(meta, record)
    return record


def tasks(name, folder, limit=None):
    cfg, groups = plan(name)
    root = ROOT/"reports/runs"/name
    if read(root/"plan.json") != cfg:
        raise ValueError("different plan")
    source, seal = sha(Path(__file__)), sha(root/"seal.json")
    chunk = []
    i = 0
    for pair in zip(groups, records(root), strict=True):
        chunk.append(pair)
        if len(chunk) == cfg["width"] or pair[0]["id"]+1 == len(groups):
            path = folder/name/f"{i:05d}.gz"
            yield path, digest(canonical([source,seal,i])), chunk, cfg["threshold"]
            chunk = []
            i += 1
            if i == limit:
                return


def prepare(name, folder, workers, limit=None):
    if not on_power() or shutil.disk_usage(ROOT).free < 800_000_000:
        raise RuntimeError("AC and 800 MB free required")
    with ProcessPoolExecutor(max_workers=workers) as pool:
        review = []
        for i, part in enumerate(pool.map(block, tasks(name,folder,limit)),1):
            review.append(part)
            if i%20==0:
                print(name, i, "conformance inputs checked", flush=True)
    summary = {k:sum(r[k] for r in review) for k in ("episodes","frames","interventions")}
    print(name, summary, flush=True)
    if not limit:
        report = read(ROOT/f"reports/{name}.json")
        if (summary["episodes"],summary["frames"],summary["interventions"]) != (
                report["episodes"],report["ticks"],len(report["interventions"])):
            raise ValueError("unexpected counts")
        save(folder/name/"inventory.json",dict(**summary,parts=review,seal=report["seal"]))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--folder",type=Path,default=CACHE)
    p.add_argument("--workers",type=int,choices=range(1,5),default=2)
    scope = p.add_mutually_exclusive_group(required=True)
    scope.add_argument("--first",type=int,choices=range(1,11))
    scope.add_argument("--full",action="store_true")
    args = p.parse_args()
    for panel in LOCKED:
        prepare(panel, args.folder, args.workers, args.first)
