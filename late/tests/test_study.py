import copy
import gzip
import json
import shutil
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from bench.files import canonical, read, sha
from bench.shards import records, validate, seal
from late.common import REPORT, CONFIG, SPECS, STUDY, LOCKED, load
from late.independent import recount, examine, validate_plan
from late.basis import GRID, implementations, labels
from late.population import shapes
from late.runner import check_power, plan
from late.score import TAIL, estimate, gates, reach
from late.selection import select
from late.trial import compare, evaluate
from late.boards import restore

SMOKE=REPORT/"runs/smoke"


class Study(unittest.TestCase):
    def test_device_receipt(self):
        summary=read(REPORT/"devices.json")
        devices=read(CONFIG/"devices.json")
        self.assertEqual(summary["device_list"],sha(CONFIG/"devices.json"))
        self.assertEqual(summary["retired_masks"],32441)
        seen=set()
        for panel,rows in devices["panels"].items():
            counts=Counter()
            for family,serial,x,y in rows:
                self.assertNotIn(x,seen)
                self.assertNotIn(y,seen)
                self.assertEqual((x.bit_count(),y.bit_count()),(5,5))
                self.assertFalse((x^y)&4096)
                if family!="ordinary":
                    toggled=[divmod(i,5) for i in range(25) if (x^y)>>i&1]
                    lines=Counter(cell[int(family=="column")] for cell in toggled)
                    self.assertEqual(sorted(lines.values(),reverse=True),SPECS[panel]["stripes"])
                    self.assertNotIn(2,lines)
                    self.assertTrue(any(cell[int(family=="row")]==2 for cell in toggled))
                seen.update((x,y))
                counts[family]+=1
            self.assertEqual(dict(counts),summary["panels"][panel])
        self.assertEqual(len(seen),11296)

    def test_disjoint_and_balanced(self):
        shapes_seen=set()
        cases=set()
        layouts=set()
        for panel,spec in SPECS.items():
            self.assertTrue(shapes_seen.isdisjoint(shapes(panel)))
            shapes_seen.update(shapes(panel))
            counts=Counter()
            clusters=Counter()
            for i,g in enumerate(load(panel)):
                self.assertEqual((i,panel),(g["id"],g["split"]))
                for key in ("source_hash","target_hash"):
                    self.assertNotIn(g[key],layouts)
                    layouts.add(g[key])
                counts[g["family"],g["transfer"]]+=1
                clusters[g["cluster"]]+=1
            self.assertTrue(cases.isdisjoint(clusters))
            cases.update(clusters)
            for k in ("row","column"):
                self.assertEqual(counts[k,False],spec["structured"]//2*spec["repeats"])
                self.assertEqual(counts[k,True],spec["structured"]//2 if spec["transfer"] else 0)
            self.assertEqual(counts["healthy",False],spec["healthy"])
        self.assertEqual(len(layouts),65600)

    def test_smoke_plan_and_replay(self):
        cfg,groups=plan("smoke")
        self.assertEqual(validate_plan(SMOKE),cfg)
        self.assertEqual(cfg["sources"],implementations())
        self.assertEqual(cfg["arms"],labels("smoke"))
        sheet=read(REPORT/"smoke-independent.json")
        log=read(REPORT/"smoke-replay.json")
        self.assertTrue(log["complete"])
        self.assertEqual((sheet["groups"],sheet["episodes"]),(32,1127))
        for k in ("episodes","ticks","groups","new_ticks","new_turns","seal"):
            self.assertEqual(log[k],sheet[k])
        sample=next(records(SMOKE))
        buf=bytearray()
        self.assertEqual(canonical(evaluate(groups[0],cfg,buf)),canonical(sample))
        self.assertGreater(len(buf),8)
        for arms in sample["results"].values():
            self.assertTrue(all(x["steps"]<=60 and x["cost"]<=1 for x in arms.values()))

    def test_recount_replay_and_corruption(self):
        with TemporaryDirectory() as tmp:
            cache=Path(tmp)/"cache"
            sheet=recount(SMOKE,1,cache)
            self.assertEqual(sheet,read(REPORT/"smoke-independent.json"))
            self.assertEqual(sheet,recount(SMOKE,1,cache))
            keys=list(cache.rglob("*.json.gz"))
            self.assertEqual(len(keys),1)
            record=json.loads(gzip.decompress(keys[0].read_bytes()))
            record["data"]["counts"]["episodes"]+=1
            keys[0].write_bytes(gzip.compress(canonical(record)))
            with self.assertRaises(ValueError):
                recount(SMOKE,1,cache)

    def test_independent_examination_detects_changed_cost(self):
        cfg=validate_plan(SMOKE)
        g=load("smoke")[0]
        sample=next(records(SMOKE))
        r=next(iter(sample["results"]))
        bad=copy.deepcopy(sample["results"][r])
        bad["CL."+GRID[0]]["cost"]=2
        with self.assertRaises(ValueError):
            compare(bad,None)
        with self.assertRaises(ValueError):
            examine(g,r,sample,bad,cfg)

    def test_wrong_board_rejected(self):
        g=load("smoke")[0]
        with self.assertRaises(ValueError):
            restore(dict(g,target_hash="changed"))

    def test_seal_rejects_bad_or_surplus_file(self):
        with TemporaryDirectory() as tmp:
            dest=Path(tmp)/"copy"
            shutil.copytree(SMOKE,dest,ignore=shutil.ignore_patterns("*.lock"))
            cfg=validate_plan(dest)
            validate(dest,cfg,0)
            (dest/"00001.ok").write_text("{}")
            with self.assertRaises(ValueError):
                seal(dest,cfg)
            current=dest/"00000.jsonl.gz"
            current.write_bytes(current.read_bytes()+b"bad")
            with self.assertRaises(ValueError):
                validate(dest,cfg,0)

    def test_gate_arithmetic(self):
        self.assertEqual(TAIL,.05/32)
        contrasts=defaultdict(dict)
        for k,c,minimum,margin,label in STUDY["analysis"]["tests"]:
            contrasts[k][c]=dict(delta_pp=minimum or 0,adjusted_lower_pp=margin+1.e-9)
        decisions=gates(contrasts)
        self.assertEqual(sum(v["required"] for v in decisions.values()),14)
        self.assertTrue(all(v["passed"] for v in decisions.values()))
        contrasts["structured"]["CL-CX"]["delta_pp"]=8100/8192
        contrasts["structured"]["CL-CF"]["adjusted_lower_pp"]=0.
        self.assertFalse(gates(contrasts)["timing"]["passed"])
        self.assertFalse(gates(contrasts)["direction"]["passed"])
        contrasts["structured"]["CL-CX"]["delta_pp"]=8200/8192
        self.assertTrue(gates(contrasts)["timing"]["passed"])

    def test_cluster_unit_interaction_and_sparse_bound(self):
        cases=[]
        for i in range(8):
            g=dict(cluster=str(i//2),family="row" if i<4 else "column")
            arms={key:dict(win=int(key in ("CL","MX"))) for key in STUDY["arms"]}
            cases.append((g,arms))
        effect=estimate(cases,"smoke","structured","interaction")
        self.assertEqual(effect["delta_pp"],200)
        self.assertEqual(effect["clusters"],4)
        self.assertTrue(effect["sparse"])
        tied=estimate(cases,"smoke","structured","CL-MX")
        self.assertEqual(tied["delta_pp"],0)
        self.assertLess(tied["adjusted_lower_pp"],0)

    def test_reach_counts(self):
        cases=[]
        for g,row in zip(load("smoke"),records(SMOKE),strict=True):
            if g["family"] not in ("row","column"):
                continue
            arms=row["results"]["structured"]
            views={k.split(".")[0]:v for k,v in arms.items() if "." not in k or k.endswith(GRID[0])}
            cases.append((g,views))
        events=[dict(x,arm=x["arm"][:2]) for x in read(REPORT/"smoke-independent.json")["events"]
                if x["regime"]=="structured" and x["arm"].endswith(GRID[0])]
        for prefix in "CM":
            result=reach(cases,events,prefix)
            self.assertEqual(result["n"],16)
            self.assertEqual(result["devices"],8)
            self.assertGreaterEqual(result["ceiling_wins"],result["late_first"]["rescues"])

    def test_four_way_factual_continuations(self):
        from late.directions import branch
        from late.diagnostic import walk, visible
        from late.review import verify_branch
        checked=set()
        for g,item in zip(load("smoke"),records(SMOKE),strict=True):
            for r,arms in item["results"].items():
                for rule in GRID:
                    sample={k.split(".")[0]:v for k,v in arms.items() if "." not in k or k.endswith(rule)}
                    view=dict(item,results={r:sample})
                    for arm in ("CL","ML"):
                        if (rule,arm) in checked or sample[arm]["reason"]!="late":
                            continue
                        x=branch(g,view,r,arm)
                        self.assertEqual(verify_branch(x,g,view,r,arm)["first"],1)
                        cells,received,target=walk(view,sample[arm]["path"])
                        self.assertLessEqual(received,x["first"])
                        self.assertFalse(visible(cells[x["first"]],target))
                        with self.assertRaises(ValueError):
                            verify_branch(dict(x,prefix="bad"),g,view,r,arm)
                        checked.add((rule,arm))
        self.assertEqual({a for rule,a in checked},{"CL","ML"})

    def test_grid_boundary_and_power(self):
        with self.assertRaises(ValueError):
            select(SMOKE)
        with patch("late.runner.on_power",return_value=False):
            with self.assertRaises(RuntimeError):
                check_power("confirm",SMOKE)
        self.assertEqual(len(LOCKED),2)
        with patch("late.lock.LOCK",Path("does-not-exist.json")):
            with self.assertRaises(FileNotFoundError):
                plan("confirm")
