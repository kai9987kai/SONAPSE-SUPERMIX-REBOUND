"""Build a portable recorded viewer and optional local-only live edition."""
import argparse
import base64
import gzip
from pathlib import Path
import json
from bench.files import ROOT, canonical, read, save, sha, digest
from bench.agent_run import run, FRAME
from bench.history import fixtures
from bench.shards import records
from bench.cohort import load
from bench.layout import restore
from parallax.worlds import Timeline, fault
from src.vendor import PILOT
from bench.setup import check

HERE = ROOT/"studio"
HISTORY = {2851:"North into stone",259:"A useful detour",410:"Late correction",
           3931:"Clean sensor",43:"Joint timeout"}


def encode(path):
    return base64.b64encode(path.read_bytes()).decode()


def example(g,d,r,category,title,h,expected=None):
    w = None if category=="Historical" else restore(g)
    t = Timeline(g,r,w)
    source = t.base
    agents = {}
    for arm in ("C0","M0","C1"):
        row,legal,audit = run(t,d,arm,h,trace=True)
        if expected:
            label = f"C1.{h}" if category=="Development" and arm=="C1" else arm
            if row!=expected[label]:
                raise ValueError("studio and sealed row differ")
        frames = []
        for a,y in zip(legal,audit,strict=True):
            x = FRAME.unpack(bytes.fromhex(a["obs"]))
            frames.append(dict(obs="".join("?" if v<0 else str(int(v)) for v in x),
                a=a["action"],b=a["proposal"],s=a["shadow"],l=a["local"] if a["active"] else None,
                d=a["donor"] if a["active"] else None,active=a["active"],revoked=a["revoked"],
                known=a["mask"] is not None,probe=a["probe"],calls=a["calls"],guard=a["state"],
                reason=a["reason"],pos=y["pos"],end=y["next"],hit=y["blocked"],got=y["collected"]))
        agents[arm] = frames
    return dict(id=category+"-"+str(g["id"])+"-"+r,group=g["id"],tag=category,title=title,
                regime=r,seed=g["target"],topology=g["topology"],device=g["family"],
                start=source.start,items=sorted(source.res0),mask=fault(g,r),packet=d["packet"],
                walls=["".join("#" if x else "." for x in line) for line in source.walls],
                door=t.door,agents=agents)


def examples(h,locked):
    result = [example(g,d,r,"Historical",HISTORY[g["id"]],h) for g,d,r in fixtures()]
    for name in (["development","confirm","repeat"] if locked else ["development"]):
        groups = load(name)
        chosen = {}
        for item in records(ROOT/"reports/runs"/name):
            g = groups[item["id"]]
            if g["transfer"]:
                continue
            choices = item["results"]
            for r,arms in choices.items():
                if r not in ("structured","healthy"):
                    continue
                a = arms["C1."+str(h) if name=="development" else "C1"]
                b = arms["C0"]
                delta = a["win"]-b["win"]
                kind = ("Rescue" if delta>0 else "Lost route" if delta<0 else
                        "Needless turn" if a["cost"] and b["win"] else
                        "Mapper wins" if not a["win"] and arms["M0"]["win"] else None)
                if kind and kind not in chosen:
                    chosen[kind] = example(g,item["donor"],r,name.title(),kind,h,arms)
            if len(chosen)==4:
                break
        result.extend(chosen.values())
    return result


def hindsight(panel, report):
    """Recorded evaluator-only continuations. They never enter a live board."""
    folder = ROOT/"reports"
    summary = read(folder/f"{panel}-directions.json")
    payload = folder/f"{panel}-directions.jsonl.gz"
    if (summary["directions"]!=sha(payload) or report["seal"]!=summary["seal"] or
            summary["deployable"] or not summary["post_lock"]):
        raise ValueError("incorrect direction audit")
    with gzip.open(payload) as stream:
        rows = [json.loads(line) for line in stream]
    lookup = {x["group"]:x for x in rows}
    cases = []
    for item in records(folder/"runs"/panel):
        if item["id"] not in lookup:
            continue
        x = lookup.pop(item["id"])
        arms = item["results"]["structured"]
        if x["first"]!=arms["C1"]["first"]:
            raise ValueError("different trigger time")
        for method,letter in x["choices"].items():
            if x["paths"][letter]["trace"]!=arms[method]["trace"]:
                raise ValueError("different continuation")
        options = {k:dict(path=r["path"],got=r["pickups"],win=r["win"]) for k,r in x["paths"].items()}
        cases.append(dict(id=item["id"],walls=item["walls"],start=item["start"],items=item["resources"],
                          tick=x["first"]+1,family=x["family"],chosen=x["choices"],options=options))
    d = summary["slices"]["structured"]
    if lookup or len(cases)!=len(rows) or len(rows)!=d["triggers"]:
        raise ValueError("missing direction case")
    return dict(cases=cases,gain=d["gain_over_original"],target=d["required_gain"],
                pp=f'{d["maximum_gain_pp"]:.2f}',unreachable=d["all_four_fail"])


def studies():
    panels = {}
    for panel in ("confirm","repeat"):
        report = read(ROOT/f"reports/{panel}.json")
        if report["seal"]!=sha(ROOT/f"reports/runs/{panel}/seal.json"):
            raise ValueError("study seal mismatch")
        data = dict(passed=report["passed"],total=len(report["gates"]),slices={},
                    hindsight=hindsight(panel,report))
        for r in ("structured","structured_row","structured_column","healthy","persistent",
                  "random","scene","transfer","missing"):
            rows = []
            for arm in ("C1","C0","M0","M1","C2"):
                x = report["regimes"][r][arm]["counts"]
                comp = report["contrasts"][r].get("C1-"+arm)
                gate = report["gates"].get(r+"-"+arm)
                rows.append(dict(arm=arm,n=x["n"],wins=x["won"],fires=x["fired"],
                      pp=f'{comp["delta_pp"]:+.2f}' if comp else "",
                      lower=f'{comp["adjusted_lower_pp"]:+.2f}' if gate else "",
                      ok=gate["passed"] if gate else None,
                      gains=comp["rescues"] if comp else 0,losses=comp["losses"] if comp else 0))
            data["slices"][r] = rows
        panels[panel] = data
    return panels


def build(dest,live=False,locked=False):
    check()
    h = read(ROOT/"reports/development.json")["threshold"]
    data = dict(version="rb-studio-1",threshold=h,cases=examples(h,locked))
    if locked:
        data["study"] = studies()
    data["id"] = digest(canonical(data))
    if live:
        wasm = ROOT/".work/bridge/private.wasm"
        weights = PILOT/"ascent/core28_v1.pico"
        info = read(ROOT/"reports/bridge.json")
        if sha(weights)!=info["checkpoint"] or sha(wasm)!=info["private_wasm"]:
            raise ValueError("wrong Core28 or local runtime")
        data["runtime"] = dict(binary=encode(wasm),pico=encode(weights),
                                weights=sha(weights),wasm=sha(wasm))
    page = (HERE/"template.html").read_text("utf8")
    for key,name in (("STYLE","style.css"),("ENGINE","engine.js"),("APP","app.js"),("AUDIT","audit.js")):
        page = page.replace("<!--"+key+"-->",(HERE/name).read_text("utf8"))
    page = page.replace("<!--DATA-->",canonical(data).decode().replace("<","\\u003c"))
    save(dest,page.encode("utf8"))
    print(dest,sha(dest),len(data["cases"]),"local live" if live else "replay")


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out",type=Path,default=ROOT/".work/replay.html")
    p.add_argument("--live",action="store_true")
    p.add_argument("--locked",action="store_true")
    a = p.parse_args()
    build(a.out,a.live,a.locked)
