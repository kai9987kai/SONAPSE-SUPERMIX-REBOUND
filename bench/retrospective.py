"""Post-lock, explicitly retrospective whole-line transfer to 6,144 public cases."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict
import gzip
import json
from pathlib import Path
from .files import ROOT, sha, save, read, canonical, digest, on_power, system
from .freeze import verify
from .shards import COMMON, lease
from .agent_run import run
from .history import RUNS, worlds, jobs
from .score import pair, metrics


def work(args):
    folder,i,key,cases,h = args
    payload = folder/f"{i:03d}.jsonl.gz"
    marker = folder/f"{i:03d}.ok"
    if marker.exists():
        rec = read(marker)
        if rec["key"]!=key or sha(payload)!=rec["sha256"] or rec["i"]!=i:
            raise ValueError("changed retro shard")
        return
    if not on_power():
        raise RuntimeError("AC required")
    with lease(folder/f"{i:03d}.lock"):
        output = []
        for g,d,expected in cases:
            tl = worlds.Timeline(g,"structured")
            result = {a:run(tl,d,a,h) for a in COMMON}
            for a in ("C0","M0"):
                truth = expected[a]
                for k in ("path","steps","win","hits","pickups","agree","calls","probes","packet","reject","found"):
                    if result[a][k]!=truth[k]:
                        raise ValueError(f"retrospective drift {g['id']} {a} {k}")
            if result["C1"]["first"]!=result["C2"]["first"]:
                raise ValueError("mismatched timing")
            output.append(dict(id=g["id"],arms=result,all_agree_blocked=expected["C0"]["agree_blocked"]==60))
        save(payload,gzip.compress(b"".join(canonical(x)+b"\n" for x in output),mtime=0))
        save(marker,dict(i=i,key=key,sha256=sha(payload),system=system()))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out",type=Path,default=ROOT/".work/whole-lines")
    p.add_argument("--workers",type=int,choices=range(1,5),default=1)
    args = p.parse_args()
    cfg = verify()
    if not on_power():
        raise SystemExit("AC required")
    folder = RUNS/"confirm"
    gs = read(folder/"groups.json")["groups"]
    ds = read(folder/"donors.json")
    wanted = defaultdict(dict)
    for r in jobs.verified(folder/"locked"):
        if r["r"]=="structured" and r["m"] in ("benefit","mapper"):
            wanted[r["g"]]["C0" if r["m"]=="benefit" else "M0"] = r
    if len(wanted)!=6144:
        raise ValueError("unexpected historical count")
    batch = [(gs[i],ds[i],wanted[i]) for i in sorted(wanted)]
    key = digest(canonical([cfg["commitment"],sha(Path(__file__)),sha(folder/"locked/complete.json"),
                             sha(folder/"donors.json"),sha(folder/"groups.json")]))
    out = args.out
    out.mkdir(parents=True,exist_ok=True)
    tasks = [(out,i//64,key,batch[i:i+64],cfg["threshold"]) for i in range(0,len(batch),64)]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for i,_ in enumerate(pool.map(work,tasks),1):
            if i%8==0:
                print("retrospective",i,len(tasks),flush=True)
    cases = []
    extreme = []
    markers = []
    for _,i,_,subset,_ in tasks:
        marker = out/f"{i:03d}.ok"
        path = out/f"{i:03d}.jsonl.gz"
        m = read(marker)
        if m["key"]!=key or m["i"]!=i or sha(path)!=m["sha256"]:
            raise ValueError("damaged shard")
        markers.append(sha(marker))
        with gzip.open(path) as stream:
            for (g,d,exp),line in zip(subset,stream,strict=True):
                a = json.loads(line)
                if a["id"]!=g["id"]:
                    raise ValueError("identity mismatch")
                cases.append((g,a["arms"]))
                if a["all_agree_blocked"]:
                    extreme.append(cases[-1])
    seal = save(out/"seal.json",dict(key=key,markers=markers,threshold=cfg["threshold"]))
    report = dict(holdout=False,seal=sha(seal),records=len(cases),arms=list(COMMON),slices={})
    for title,sample in [("all",cases),("row",[x for x in cases if x[0]["family"]=="row"]),
                         ("column",[x for x in cases if x[0]["family"]=="column"]),
                         ("blocked_agreement",extreme),
                         ("blocked_agreement_mapper_win",[x for x in extreme if x[1]["M0"]["win"]])]:
        report["slices"][title]=dict(n=len(sample),details={a:metrics(sample,a) for a in COMMON},
            contrasts={r:pair(sample,"C1",r)[0] for r in COMMON if r!="C1"})
        print(title,report["slices"][title]["contrasts"]["C0"])
    save(out/"summary.json",report)


if __name__=="__main__":
    main()
