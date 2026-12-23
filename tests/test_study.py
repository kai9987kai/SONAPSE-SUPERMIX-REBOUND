import copy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from bench import independent
from bench.agent_run import run
from bench.cohort import NAMES, load, Devices, Layouts, orbit
from bench.development import select
from bench.files import ROOT, read, save, sha, canonical, digest
from bench.layout import restore
from bench.shards import plan, records, worker, seal
from bench.stats import interval, endpoint
from bench.score import pair, metrics
from src.controller import Navigator
from src.optional.confidence import Selector, DIM, choose
from parallax.worlds import Timeline, GridWorld
from parallax.packet import encode


class Worlds(unittest.TestCase):
    def test_real_closed_loop_alias(self):
        # Both worlds have five reachable resources outside both sensor windows.
        # The masked wall cancels exactly in the stationary world.
        deltas = ((-1,0),(1,0),(0,-1),(0,1))
        for arm in ("C0","M0","M1","C1","C2"):
            def world():
                w = GridWorld(77)
                w.walls[1:-1,1:-1] = False
                w.pos = w.start = (6,6)
                w.res0 = frozenset(((1,1),(11,11),(1,11),(11,1),(1,2)))
                w.res = set(w.res0)
                return w
            first = Navigator(arm,2)
            first.reset(encode(0))
            a = first.step(world().obs().astype("<f4").tobytes()).action
            dy,dx = deltas[a]
            traces = []
            for hidden in (False,True):
                w = world()
                w.walls[6+dy,6+dx] = hidden
                g = dict(mask=int(hidden)<<(12+5*dy+dx),other=0)
                tl = Timeline(g,"persistent",w)
                agent = Navigator(arm,2)
                agent.reset(encode(0))
                history = []
                for tick in range(2):
                    obs,_ = tl.view(w)
                    decision = agent.step(obs)
                    history.append((obs,decision))
                    if tick==0:
                        self.assertEqual(a,decision.action)
                        w.step(a)
                        self.assertEqual(w.pos==w.start,hidden)
                traces.append(history)
            self.assertEqual(*traces)

    def test_split_properties(self):
        masks,layouts,topologies,seen = set(),set(),set(),set()
        for name in NAMES:
            gs = load(name)
            self.assertFalse(topologies.intersection(g["topology"] for g in gs))
            topologies.update(g["topology"] for g in gs)
            devices = {}
            for i,g in enumerate(gs):
                self.assertEqual((g["id"],g["split"]),(i,name))
                for key in ("source_hash","target_hash"):
                    self.assertNotIn(g[key], layouts)
                    layouts.add(g[key])
                m,b = g["mask"],g["other"]
                if g["family"]=="healthy":
                    self.assertEqual((m,b),(0,0))
                    continue
                self.assertEqual((m.bit_count(),b.bit_count(),(m^b)&4096),(5,5,0))
                cluster = g["cluster"]
                if cluster in devices:
                    self.assertEqual(devices[cluster],(m,b))
                    self.assertIn(g["family"],("row","column"))
                else:
                    self.assertNotIn(m,masks)
                    self.assertNotIn(b,masks)
                    masks.update((m,b))
                    devices[cluster]=(m,b)
                    key = min(tuple(sorted((u,v))) for u,v in zip(orbit(m),orbit(b)))
                    self.assertNotIn(key,seen)
                    seen.add(key)
            self.assertEqual(digest(b"".join(canonical(g)+b"\n" for g in gs)),
                             read(ROOT/"configs/splits.json")["panels"][name]["logical_sha256"])

    def test_near_and_reverse(self):
        z = np.random.default_rng(88).integers(2,size=(8,10))
        layouts = Layouts()
        layouts.add(z)
        z[1,1] ^= 1
        z[2,2] ^= 1
        self.assertTrue(layouts.collision(np.rot90(z)[:,::-1]))
        z[3,3] ^= 1
        self.assertFalse(layouts.collision(z))
        d = Devices()
        self.assertEqual(d.inventory["remaining"],{"row":12,"column":53})
        m,b = next((g["mask"],g["other"]) for g in load("smoke") if g["mask"])
        self.assertFalse(d.near(m,b))
        d.add(m,b)
        self.assertTrue(d.near(b,m))
        self.assertTrue(d.near(orbit(b)[2],orbit(m)[2]))

    def test_missing(self):
        g = next(g for g in load("smoke") if g["stress"])
        tl = Timeline(g,"missing",restore(g))
        row,events,_ = run(tl,dict(packet=encode(g["mask"]).hex()),"C1",4,trace=True)
        self.assertGreater(row["unknown"],0)
        self.assertEqual(row["unknown"],sum(x["reason"]=="unknown" for x in events))

    def test_optional_zero(self):
        zero = bytes(DIM*10)
        self.assertEqual(choose([1]*DIM,zero),0)
        self.assertEqual(choose([1]*DIM,bytes([1]*DIM+[2]*DIM)),2)
        for g in load("smoke")[:2]:
            d = dict(packet=encode(g["mask"]).hex())
            tl = Timeline(g,"healthy" if not g["mask"] else "structured",restore(g))
            a = run(tl,d,"C3",2,factory=lambda name,h:Selector(h,zero))
            self.assertEqual(a["trace"],run(tl,d,"C0")["trace"])


class Statistics(unittest.TestCase):
    def test_bounded_tails(self):
        self.assertAlmostEqual(endpoint(0,256,.05,True),1-.05**(1/256))
        self.assertAlmostEqual(endpoint(1,256,.05,False),.05**(1/256))
        obj = interval({"column":{i:[0]*6 for i in range(256)}},12,.003,1000)
        self.assertEqual(obj["ci95_pp"],[0,0])
        self.assertLess(obj["adjusted_lower_pp"],0)
        self.assertTrue(obj["sparse"])

    def test_cluster_resampling(self):
        devices = {"row":{i:[1 if i<32 else -1] for i in range(64)}}
        a = interval(devices,68,.005,4000)
        b = interval({"row":{k:v*6 for k,v in devices["row"].items()}},68,.005,4000)
        self.assertEqual(a,b)
        self.assertEqual(a["clusters"],64)
        self.assertFalse(a["sparse"])
        self.assertLess(a["adjusted_lower_pp"],a["ci95_pp"][0])

    def test_selection(self):
        report = select(ROOT/"reports/runs/development")
        self.assertEqual(canonical(report),canonical(read(ROOT/"reports/development.json")))
        self.assertEqual(report["threshold"],4)


class Sharding(unittest.TestCase):
    def test_restart_damage_independent(self):
        with TemporaryDirectory() as d:
            path = Path(d)
            cfg,gs = plan("smoke",path)
            item = (path,cfg,0,gs)
            with self.assertRaises(ValueError):
                seal(path,cfg)
            self.assertEqual(worker(item),"completed")
            marker = sha(path/"00000.ok")
            self.assertEqual(worker(item),"verified")
            self.assertEqual(sha(path/"00000.ok"),marker)
            seal(path,cfg)
            raw = independent.recount(path)
            self.assertEqual(raw["episodes"],125)
            cases = []
            for g,record in zip(gs,records(path),strict=True):
                if "structured" in record["results"]:
                    cases.append((g,record["results"]["structured"]))
            for m in cfg["arms"]:
                if m!="C1":
                    self.assertEqual(pair(cases,"C1",m)[0],raw["paired"]["structured"]["C1-"+m])
            self.assertEqual(metrics(cases,"C1")["counts"]["n"],8)
            sample = next(records(path))
            r = next(iter(sample["results"]))
            row = copy.deepcopy(sample["results"][r]["C0"])
            row["trace"]="f"*64
            with self.assertRaises(ValueError):
                independent.physics(independent.observe(gs[0],r,sample),sample,row,"C0")
            with self.assertRaises(ValueError):
                save(path/"plan.json",dict(cfg,name="train"))
            f = path/"00000.jsonl.gz"
            tail = f.read_bytes()
            f.write_bytes(tail[:-3])
            for fn in (lambda:worker(item),lambda:independent.recount(path),lambda:seal(path,cfg)):
                with self.assertRaises(ValueError):
                    fn()
            self.assertEqual(f.read_bytes(),tail[:-3])
