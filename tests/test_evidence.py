"""Regression checks for the measured study, portable receipts and post-lock diagnostics."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import gzip
import json
import unittest

from bench.files import ROOT, read, digest, canonical, sha
from bench.freeze import verify as verify_lock
from bench.directions import summarize
from bench.independent import physics, observe
from bench.device_review import images, signatures, check_family
from bench.history import fixtures
from bench.agent_run import run
from parallax.worlds import Timeline
from extras.counters import CounterNavigator, value, controls, pack, symbol, accumulator, SIZE
from extras.compare import data, fit
from release.review import independent_bounds, law
from release.verify import verify
from runtime.stream import tick, SIZE as FRAME_BYTES
from src.guard import FRAME


class Evidence(unittest.TestCase):
    def test_lock_and_rule(self):
        cfg = verify_lock()
        self.assertEqual((cfg["chosen"],cfg["threshold"]),("C1",4))
        self.assertEqual(cfg["arms"],["M0","C0","C1","M1","C2"])
        self.assertFalse(read(ROOT/"configs/selector.json")["eligible"])
        for name in cfg["decisions"]["panels"]:
            score = read(ROOT/f"reports/{name}.json")
            replay = read(ROOT/f"reports/{name}-replay.json")
            self.assertEqual(sha(ROOT/f"reports/runs/{name}/seal.json"),score["seal"])
            self.assertEqual(score["seal"],replay["seal"])
            self.assertTrue(replay["complete"])
            self.assertEqual(score["episodes"],replay["episodes"])
            self.assertEqual(score["alpha_per_test"],.05/16)
            passed = {key for key,v in score["gates"].items() if v["passed"]}
            self.assertEqual(passed,{"persistent-M0","random-M0","scene-M0"})
            for r,k,m,margin in cfg["decisions"]["contrasts"]:
                x = score["contrasts"][r]["C1-"+k]
                lower = x["bootstrap_lower_pp"]
                if x["sparse"]:
                    lower = min(lower,x["finite_lower_pp"])
                self.assertEqual(x["adjusted_lower_pp"],lower)
                self.assertEqual(r+"-"+k in passed, lower>margin and (m is None or x["delta_pp"]>=m))
                self.assertEqual(x["left"]-x["right"],x["rescues"]-x["losses"])
                self.assertEqual(x["n"],x["rescues"]+x["losses"]+x["ties"])

    def test_hindsight_only(self):
        for panel,num,required in (("confirm",37,49),("repeat",76,70)):
            summary = read(ROOT/f"reports/{panel}-directions.json")
            self.assertFalse(summary["deployable"])
            path = ROOT/f"reports/{panel}-directions.jsonl.gz"
            self.assertEqual(sha(path),summary["directions"])
            with gzip.open(path) as stream:
                rows = [json.loads(v) for v in stream]
            d = summary["slices"]["structured"]
            self.assertEqual(summarize(rows,d["original"],d["n"]),d)
            self.assertEqual((d["gain_over_original"],d["required_gain"]),(num,required))
            self.assertEqual(len(rows),len({r["group"] for r in rows}))
            for r in rows:
                i = r["first"]
                self.assertEqual(set(r["paths"]),set("NSWE"))
                self.assertEqual(len({x["path"][:i] for x in r["paths"].values()}),1)
                for k,x in r["paths"].items():
                    self.assertEqual(x["path"][i],k)
                    self.assertLessEqual(x["steps"],60)
                    self.assertEqual(x["win"],int(x["pickups"]==5))
                    self.assertEqual(x["cost"],int(r["choices"]["C0"]!=k))
            if panel=="confirm":
                loss = next(x for x in rows if x["group"]==2521)
                self.assertEqual(loss["first"],8)
                self.assertEqual([loss["paths"][k]["steps"] for k in "NSWE"],[60,33,34,32])

    def test_merge_ambiguous_histories(self):
        def case(win):
            return {"public_prefix":"shared","paths":{k:{"win":int(k==win)} for k in "NSWE"},
                    "choices":{"C0":"N","C1":"S","C2":"W"}}
        d = summarize([case("S"),case("W")],0,2)
        self.assertEqual(d["gain_over_original"],2)
        self.assertEqual(d["common_history_gain_ceiling"],1)

    def test_historical_diagnostics(self):
        s = read(ROOT/"reports/whole-lines/summary.json")
        self.assertFalse(s["holdout"])
        self.assertEqual(s["records"],6144)
        self.assertEqual(s["slices"]["blocked_agreement"]["n"],94)
        self.assertEqual(s["slices"]["blocked_agreement_mapper_win"]["n"],16)
        case = read(ROOT/"fixtures/historical.json")["2851"]["arms"]
        self.assertEqual(case["C0"]["path"],"N"*60)
        self.assertEqual((case["M0"]["steps"],case["M0"]["win"]),(57,1))
        self.assertEqual((case["C1"]["steps"],case["C1"]["win"],case["C1"]["path"][:4]),(60,1,"NNNW"))

    def test_exported_viewer_is_recorded(self):
        path = ROOT/"studio/index.html"
        report = read(ROOT/"reports/browser.json")
        result = next(x for x in report["checks"] if x["mode"]=="recorded")
        self.assertEqual(result["sha256"],sha(path))
        obj = json.loads(path.read_text("utf8").split('id="data">',1)[1].split("</script>",1)[0])
        self.assertNotIn("runtime",obj)
        self.assertEqual(obj.pop("id"),digest(canonical(obj)))
        self.assertEqual(len(obj["cases"]),result["cases"])
        self.assertEqual(result["direction_continuations"],652)
        self.assertEqual(sum(len(p["hindsight"]["cases"]) for p in obj["study"].values()),163)

    def test_independent_physics_detects_mutations(self):
        with gzip.open(ROOT/"configs/smoke.jsonl.gz") as f:
            g = json.loads(next(f))
        with gzip.open(ROOT/"reports/runs/smoke/00000.jsonl.gz") as f:
            record = json.loads(next(f))
        r = next(iter(record["results"]))
        sensor = observe(g,r,record)
        row = record["results"][r]["C1"]
        physics(sensor,record,row,"C1")
        for key,bad in (("trace","0"*64),("hits",-1),("pickups",6),("probes",3),
                        ("path","X"+row["path"][1:]),("win",1-row["win"])):
            with self.assertRaises(ValueError):
                physics(sensor,record,{**row,key:bad},"C1")


class IndependentMath(unittest.TestCase):
    def test_device_geometry_and_distance(self):
        for m in (0b11111,0b11111<<20,0b101010101):
            self.assertEqual(set(images(m)),set(images(list(images(m))[3])))
            self.assertEqual(len(list(images(m))),8)
        self.assertEqual(set(images(31)),{31,31<<20,0x108421,0x108421<<4})
        a = (1<<10)-1
        b = a ^ 1 ^ (1<<12)
        c = b ^ 2 ^ (1<<13)
        d = c ^ 4 ^ (1<<15)
        self.assertTrue(set(signatures(a,1)) & set(signatures(b,1)))
        self.assertFalse(set(signatures(a,1)) & set(signatures(c,1)))
        self.assertTrue(set(signatures(a,2)) & set(signatures(c,2)))
        self.assertFalse(set(signatures(a,2)) & set(signatures(d,2)))
        with gzip.open(ROOT/"configs/smoke.jsonl.gz") as f:
            g = next(x for x in map(json.loads,f) if x["family"]=="row")
        check_family("smoke",g)
        with self.assertRaises(ValueError):
            check_family("smoke",{**g,"other":g["other"]^4096})

    def test_discrete_bootstrap_matches_enumeration(self):
        for sample in ((0,0,0),(-6,-1,3,4),(-1,1),(-1,0,1,1)):
            shift,p = law(sample)
            values = [sum(draw) for draw in product(sample,repeat=len(sample))]
            for i,v in enumerate(p):
                self.assertAlmostEqual(v,values.count(shift+i)/len(values),places=14)

    def test_all_ties_leave_unseen_risk(self):
        counts = {"row":{i:[0]*6 for i in range(32)}}
        obj = independent_bounds(counts,.01,12)
        self.assertAlmostEqual(obj["lower_pp"],100*(.005**(1/32)-1))
        self.assertEqual(obj["percentile95"],[0,0])
        counts["row"][1]=[0]
        with self.assertRaises(ValueError):
            independent_bounds(counts,.01,12)


class Confidence(unittest.TestCase):
    def test_reference_choices_and_factual_commit(self):
        report = read(ROOT/"reports/confidence-prefixes.json")
        self.assertEqual(report["splits"],["train","development"])
        self.assertFalse(report["eligible"])
        self.assertEqual(report["choices"],sha(ROOT/"reports/confidence-choices.jsonl.gz"))
        for k,v in report["source"].items():
            self.assertEqual(sha(ROOT/"extras"/k),v)
        tables = {name:bytes.fromhex(v) for name,v in report["tables"].items()}
        with gzip.open(ROOT/"reports/confidence-choices.jsonl.gz") as f:
            rows = list(map(json.loads,f))
        self.assertEqual(len(rows),71)
        for item in rows:
            self.assertEqual({k:value(t,item["prefix"]) for k,t in tables.items()},item["decisions"])
        g,d,r = next(x for x in fixtures() if x[0]["id"]==2851)
        tl = Timeline(g,r)
        for key,baseline in [("always","C1"),("never","C0"),("untrained","C0")]:
            actual = run(tl,d,"C1",4,factory=lambda *_:CounterNavigator(tables[key]))
            self.assertEqual(actual["trace"],run(tl,d,baseline,4)["trace"])

    def test_controls_and_state(self):
        rules = controls()
        self.assertEqual(SIZE,136)
        for k,t in rules.items():
            self.assertEqual(len(t),SIZE)
            for x in range(8):
                self.assertEqual(len({t[i*16+x] for i in range(8)}),1)
            self.assertLess(max(t[:128]),8)
            self.assertLess(max(t[128:]),2)
        self.assertEqual(value(rules["untrained"],[2,10,9,11]),0)
        self.assertEqual(value(rules["agreement_decay"],[6,14,12,12]),1)
        self.assertEqual(value(rules["bank"],[6,14,12,12]),0)
        self.assertEqual(value(rules["bank"],[5,13,13,13]),1)
        self.assertEqual(value(rules["bank_no_message_bit"],[5,13,13,13]),0)
        with self.assertRaises(ValueError):
            CounterNavigator(bytes(135))
        with self.assertRaises(ValueError):
            pack(lambda q,x:8,bool)
        with self.assertRaises(ValueError):
            accumulator([4]*16)

    def test_observable_inputs_and_partition_wall(self):
        self.assertEqual(symbol(2,True,1,1,1,0,1<<7),15)
        self.assertEqual(symbol(1,False,None,None,0,0,1<<7),0)
        for panel in ("confirm","repeat","other"):
            with self.assertRaises(ValueError):
                next(data(panel))
        samples = [(str(i),[6,14,14,14],int(i%3==0)) for i in range(17)]
        self.assertEqual(fit(samples,41,False),fit(samples,41,False))


class Packaging(unittest.TestCase):
    def test_lossless_conformance_input(self):
        f = dict(obs=FRAME.pack(-1,1,*([0]*53)).hex(),action=3,reason="off",proposal=3,shadow=3,
                 calls=1,probe=False,active=False,revoked=False,mask=None,state="00"*10)
        self.assertEqual(len(tick(f)),FRAME_BYTES)
        self.assertEqual(tick(f)[:3],bytes([191,63,0]))
        with self.assertRaises(ValueError):
            tick({**f,"obs":FRAME.pack(.75,*([0]*54)).hex()})

    def test_archive_membership_and_checksum(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"release").mkdir()
            (root/"paper").write_bytes(b"AB")
            manifest = canonical(dict(edition="test",files={"paper":digest(b"AB")}))
            (root/"release/manifest.json").write_bytes(manifest)
            entries = (digest(b"AB")+"  paper\n"+digest(manifest)+"  release/manifest.json\n").encode()
            index = root/"SHA256SUMS"
            index.write_bytes(entries)
            with redirect_stdout(StringIO()):
                verify(root)
            path = root/"check.zip"
            with ZipFile(path,"w") as z:
                for k in ("SHA256SUMS","paper","release/manifest.json"):
                    z.write(root/k,k)
                z.writestr("unexpected.dll",b"")
            with self.assertRaisesRegex(ValueError,"inventory"):
                verify(root,path)
            (root/"paper").write_bytes(b"AC")
            with self.assertRaisesRegex(ValueError,"checksum"):
                verify(root)
            for content in (entries*2, digest(b"")+"  ../elsewhere\n"):
                index.write_bytes(content if isinstance(content,bytes) else content.encode())
                with self.assertRaisesRegex(ValueError,"path"):
                    verify(root)


if __name__=="__main__":
    unittest.main()
