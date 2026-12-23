"""Read-only verification against the pinned records, never a new holdout."""
import argparse
from collections import defaultdict
import gzip
import json
import time
from .files import ROOT, read, save, canonical, digest, system
from .setup import REF, check
from src.vendor import V1
from parallax import runner, traces, jobs, worlds, trial
from parallax.io import verify
from parallax.partition import records, SEEDS

RUNS = V1 / "runs"
CASES = {2851:"structured", 259:"structured", 410:"structured", 3931:"healthy", 43:"healthy"}


def match(a, b, what):
    if canonical(a) != canonical(b):
        raise ValueError(f"{what} differs")


def smoke():
    """Call the original screening API, including the original ES fallback."""
    gs = records("smoke")
    ds = [runner.deploy(g) for g in gs]
    runner.assign(gs, ds, SEEDS["smoke"])
    match(ds, read(RUNS/"smoke/donors.json"), "smoke donors")
    folder = RUNS/"smoke/screen"
    cfg = read(folder/"config.json")
    expected = list(jobs.verified(folder))
    out = []
    for g,d in zip(gs, ds, strict=True):
        for regime in worlds.conditions(g, cfg["extra"]):
            tl = worlds.Timeline(g, regime)
            arms = {m:runner.episode(tl, d, m, cfg["fallback"]) for m in cfg["methods"]}
            for m, row in arms.items():
                partner = arms.get({"I2":"I1","D2":"D1"}.get(m))
                runner.compare(row, arms[cfg["fallback"]], partner)
                match(row, expected[len(out)], f"smoke {g['id']} {regime} {m}")
                out.append(row)
    match(out, expected, "full smoke")
    return dict(rows=len(out), donors=len(ds), methods=len(arms),
                sha256=digest(b"".join(canonical(r)+b"\n" for r in out)))


def fixtures():
    gs = records("confirm")
    ds = read(RUNS/"confirm/donors.json")
    for i,r in CASES.items():
        g = gs[i]
        d = runner.deploy(g)
        match(d, {k:ds[i][k] for k in d}, f"donor {i}")
        yield g,d,r


def replay():
    result = {}
    for g,d,r in fixtures():
        i = g["id"]
        tl = worlds.Timeline(g,r)
        expected = traces.read_case("confirm", i, r, "mapper")
        result[i] = {}
        for m in ("mapper","benefit"):
            row,legal,audit = trial.trial(tl, d, m, trace=True)
            runner.compare(row, expected["mapper"])
            match(row, expected[m], f"row {i} {m}")
            name = f"{i:05d}-{r}-{m}."
            for suffix, ticks in (("agent",legal), ("audit",audit)):
                with gzip.open(RUNS/"traces/confirm"/(name+suffix+".json.gz")) as f:
                    saved = json.load(f)
                match(ticks, saved["ticks"], name+suffix)
            result[i][m] = {k:row[k] for k in ("path","win","steps","pickups","hits","agree_blocked",
                                               "reject","found","packet","calls","probes")}
            result[i][m]["trace_sha256"] = digest(canonical([legal,audit]))
    return result


def recount(profile):
    """Independently tabulate the published paired records, including both directions."""
    report = read(V1/f"reports/{profile}-results.json")
    case = defaultdict(dict)
    count = 0
    for row in jobs.verified(RUNS/profile/"locked"):
        count += 1
        if row["m"] in ("mapper","benefit"):
            k = (row["r"],row["g"])
            if row["m"] in case[k]:
                raise ValueError("duplicate")
            case[k][row["m"]] = row["win"], row["agree_blocked"] == 60, row["hits"] == 60
    match(count, report["episodes"], "locked coverage")
    out = {}
    for regime in ("structured","healthy","persistent","random","scene"):
        rows = [v for (r,_),v in case.items() if r == regime]
        a = [v["benefit"][0] for v in rows]
        b = [v["mapper"][0] for v in rows]
        x = dict(n=len(rows), left=sum(a), right=sum(b), wins=sum(i>j for i,j in zip(a,b)),
                 losses=sum(j>i for i,j in zip(a,b)), ties=sum(i==j for i,j in zip(a,b)))
        ref = report["comparisons"]["mapper"][regime]
        match(x, {k:ref[k] for k in x}, profile+" "+regime)
        x["pp"] = (sum(a)-sum(b))*100/len(a)
        if regime == "structured":
            for j,label in ((1,"agreement_blocked"),(2,"blocked")):
                x[label] = sum(v["benefit"][j] for v in rows)
                x[label+"_mapper_won"] = sum(v["mapper"][0] and v["benefit"][j] for v in rows)
        out[regime] = x
    out.update(episodes=count, gates_from_report={k:v["passed"] for k,v in report["tests"].items()})
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--all", action="store_true")
    p.add_argument("--out")
    args = p.parse_args()
    start = time.monotonic()
    check()
    verify()
    result = dict(release=REF, fixtures=replay())
    if args.all:
        result["smoke"] = smoke()
        for profile in ("confirm","replication"):
            result[profile] = recount(profile)
    result.update(seconds=time.monotonic()-start, system=system())
    if args.out:
        save(ROOT/args.out,result)
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()
