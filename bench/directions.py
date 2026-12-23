"""Post-lock evaluator-only bound at the frozen C1 trigger. No fitted policy.

Enumerate each legal command once, then return control to the unchanged base.
The maximum uses completed trajectories. It cannot be computed by a navigator.
"""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import gzip

from .agent_run import run, NAMES
from .files import ROOT, canonical, digest, on_power, read, save, sha
from .independent import observe, physics
from .layout import restore
from .shards import plan, records
from src.controller import Navigator
from src.guard import Decision
from parallax.worlds import Timeline


class OneDirection(Navigator):
    """Select a constant command only when the real C1 transition fires."""
    def __init__(self, arm, h, direction):
        super().__init__(arm, h)
        self.direction = direction
        self.used_at = -1
        self.t = 0

    def step(self, obs):
        last, count = self.base.last, self.base.repeats
        choice = super().step(obs)
        self.t += 1
        if choice.reason not in ("left", "mapper"):
            return choice
        if self.used_at >= 0:
            raise ValueError("second intervention")
        self.used_at = self.t - 1
        a = self.direction
        self.base.last = a
        self.base.repeats = count + 1 if last == a else 1
        return Decision(choice.state, a, "forced")


def branch(g, item, arms, h):
    t = arms["C1"]["first"]
    if t < 0 or arms["C2"]["first"] != t:
        raise ValueError("missing or mismatched opportunity")
    tl = Timeline(g, "structured", restore(g))
    observation = observe(g, "structured", item)
    paths = {}
    prefixes = set()
    for code, letter in enumerate(NAMES):
        policy = OneDirection("C1", h, code)
        row, frames, _ = run(tl, item["donor"], "C1", h, trace=True, factory=lambda *_: policy)
        if (policy.used_at != t or row["path"][t] != letter or
                row["path"][:t] != arms["C0"]["path"][:t]):
            raise ValueError("different opportunity")
        prefix = bytes.fromhex(row["packet"]) + b"".join(bytes.fromhex(f["obs"]) for f in frames[:t+1])
        prefixes.add(prefix)
        physics(observation, item, row, "C1")
        paths[letter] = row
    if len(prefixes) != 1:
        raise ValueError("unequal observations before intervention")
    choices = {}
    for arm in ("C0", "C1", "C2"):
        expected = arms[arm]
        choices[arm] = a = expected["path"][t]
        for k, v in expected.items():
            if k == "reason" or (k == "longest" and arm == "C0"):
                continue
            if paths[a][k] != v:
                raise ValueError((g["id"], arm, k, v, paths[a][k]))
    return dict(group=g["id"], family=g["family"], first=t, choices=choices,
                public_prefix=digest(prefixes.pop()), paths=paths)


def summarize(rows, original, n):
    totals = Counter()
    histories = defaultdict(Counter)
    for case in rows:
        paths = case["paths"]
        choices = case["choices"]
        baseline = paths[choices["C0"]]["win"]
        scores = {a: paths[a]["win"] for a in NAMES}
        histories[case["public_prefix"]].update(scores)
        possible = max(scores.values())
        recorded = max(scores[a] for a in choices.values())
        totals.update(triggers=1, original_trigger_wins=baseline, successes_with_hindsight=possible,
                      all_four_fail=1-possible, extra_over_three=possible-recorded,
                      gain_over_original=possible-baseline)
    gain = totals["gain_over_original"]
    best_history = sum(max(v.values()) for v in histories.values()) - totals["original_trigger_wins"]
    return dict(**totals, n=n, original=original, maximum=original+gain,
                maximum_gain_pp=100*gain/n, required_gain=(3*n+99)//100,
                distinct_prefixes=len(histories), common_history_gain_ceiling=best_history,
                reaches_three_pp=(100*gain>=3*n))


def calculate(name, out):
    cfg, groups = plan(name)
    folder = ROOT/"reports/runs"/name
    report = read(ROOT/f"reports/{name}.json")
    if read(folder/"plan.json") != cfg or report["seal"] != sha(folder/"seal.json"):
        raise ValueError("wrong study")
    rows = []
    for g, item in zip(groups, records(folder), strict=True):
        if g["transfer"] or "structured" not in item["results"]:
            continue
        arms = item["results"]["structured"]
        if arms["C1"]["first"] >= 0:
            if not on_power():
                raise RuntimeError("AC required")
            rows.append(branch(g, item, arms, cfg["threshold"]))
    slices = {}
    for family in ("row", "column", "all"):
        key = "structured" if family == "all" else "structured_" + family
        s = [r for r in rows if family == "all" or r["family"] == family]
        scores = report["regimes"][key]
        base = scores["C0"]["counts"]
        if len(s) != scores["C1"]["counts"]["fired"]:
            raise ValueError("incomplete trigger list")
        slices[key] = summarize(s, base["won"], base["n"])
    payload = save(out/f"{name}-directions.jsonl.gz", gzip.compress(
        b"".join(canonical(x)+b"\n" for x in rows), mtime=0))
    summary = dict(panel=name, post_lock=True, deployable=False, seal=report["seal"],
                   directions=sha(payload), source=sha(Path(__file__)), slices=slices)
    save(out/f"{name}-directions.json", summary)
    print(name, slices["structured"])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=ROOT/".work/directions")
    a = p.parse_args()
    for panel in ("confirm", "repeat"):
        calculate(panel, a.out)
