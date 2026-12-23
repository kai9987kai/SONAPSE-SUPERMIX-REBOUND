import copy
from pathlib import Path
import tempfile
import unittest

from bench.agent_run import run
from bench.cohort import load as previous
from bench.files import sha, save
from bench.layout import restore as old_board
from bench.shards import records, seal
from cycle.audit import Bands
from cycle.boards import restore
from cycle.common import STUDY, load
from cycle.independent import examine, windows, ARMS
from cycle.policy import factory
from cycle.precision import design
from cycle.runner import plan, worker
from cycle.score import estimate, gates, reach, TAIL
from cycle.trial import evaluate, encode_frames, compare
from parallax.runner import deploy
from parallax.worlds import Timeline


class Oscillation(unittest.TestCase):
    def test_real_win_and_blocked_turn(self):
        for p,i,r,tape,won in (("development",543,"healthy","SNSN",1),
                              ("train",558,"persistent","WEWE",0)):
            g=previous(p)[i]
            d=deploy(g)
            tl=Timeline(g,r,old_board(g))
            rows={}
            for arm in ("C0","C2","CX","CY"):
                row,events,truth=run(tl,d,arm,4,trace=True,factory=factory)
                rows[arm]=row
                if arm=="C0":
                    self.assertEqual(row["path"][3:7],tape)
                    self.assertEqual(len({tuple(s["pos"]) for s in truth[3:7]}),2)
                    self.assertEqual(row["win"],0)
                if arm in ("CX","CY"):
                    self.assertEqual((row["cost"],row["first"],row["reason"],row["win"]),(1,6,"cycle",won))
                    self.assertEqual(events[6]["proposal"],"NSWE".index(tape[-1]))
                    self.assertEqual("NSWE"[events[6]["action"]],"WESN"["NSWE".index(tape[-1])])
                    self.assertEqual(bool(truth[6]["blocked"]),not won)
                    buf=bytearray()
                    encode_frames(buf,arm,row,events)
                    self.assertEqual(len(buf),8+84*row["steps"])
                    altered=copy.deepcopy(events)
                    altered[0]["obs"]="0000003f"+altered[0]["obs"][8:]
                    with self.assertRaises(ValueError):
                        encode_frames(bytearray(),arm,row,altered)
            self.assertEqual(rows["C0"]["trace"],rows["C2"]["trace"])
            self.assertEqual(rows["CX"]["trace"],rows["CY"]["trace"])

    def test_detector_independent_direct_windows(self):
        A,B=bytes(204),b"x"+bytes(203)
        self.assertEqual(windows("NSNSWWWW",[A,B,A,B,A,A,A,A]),(7,3))
        self.assertEqual(windows("NSNS",[A]*4),(-1,-1))
        self.assertEqual(windows("NNNN",[A,B,A,B]),(-1,-1))
        self.assertEqual(windows("NSNS",[A,B[:-4]+bytes([1])*4]*2),(-1,-1))
        self.assertEqual(windows("NSNS",[A,bytes.fromhex("000080bf")+bytes(200)]*2),(-1,-1))

    def test_damage_detected_without_policy(self):
        spec,groups=plan("smoke")
        # This auto-indexed smoke group contains an original four-frame stall.
        g=groups[26]
        item=evaluate(g,spec)
        arms=item["results"]["structured"]
        self.assertEqual(len(examine(g,"structured",item,arms)),1)
        for field,corruption in (("reason","cycle"),("first",4),("cost",2),("packet","11111111"),
                                  ("trace","0"*64),("ticks",0),("win",0)):
            changed=copy.deepcopy(arms)
            changed["MX"][field if field!="ticks" else "steps"]=corruption
            with self.assertRaises(ValueError):
                examine(g,"structured",item,changed)
        wrong=copy.deepcopy(arms)
        wrong["MX"]["trace"]="x"
        with self.assertRaises(ValueError):
            compare(wrong)

    def test_geometry_screen(self):
        idx=Bands()
        z=restore(load("smoke")[0]).walls
        idx.verify_and_add(z)
        x=z[::-1,:].T.copy()
        x[4,5]=not x[4,5]
        x[2,7]=not x[2,7]
        with self.assertRaises(ValueError):
            idx.verify_and_add(x)

    def test_roster_counts(self):
        self.assertEqual(list(ARMS),STUDY["arms"])
        for name in ("confirm","repeat"):
            rows=load(name)
            self.assertEqual(len(rows),14848)
            self.assertEqual(sum(row["transfer"] for row in rows),1024)
            self.assertEqual(len({row["cluster"] for row in rows if row["family"]=="healthy"}),4096)
            self.assertEqual(sum(row["family"]=="row" and not row["transfer"] for row in rows),4096)

    def test_shard_restart_and_integrity(self):
        cfg,groups=plan("smoke")
        cfg=dict(cfg,groups=1,width=1,shards=1)
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp)
            save(folder/"plan.json",cfg)
            job=folder,cfg,0,groups[:1],None,None
            self.assertEqual(worker(job),"completed")
            seal(folder,cfg)
            stamp=sha(folder/"seal.json")
            self.assertEqual(worker(job),"verified")
            self.assertEqual(len(list(records(folder))),1)
            self.assertEqual(sha(folder/"seal.json"),stamp)
            target=folder/"00000.jsonl.gz"
            target.write_bytes(target.read_bytes()[:-1])
            with self.assertRaises(ValueError):
                worker(job)
            with self.assertRaises(ValueError):
                list(records(folder))


def miniature():
    rows=[]
    for i,d in enumerate((1,-1,1,0)):
        g=dict(cluster=str(i//2),family="row" if i<2 else "column")
        rows.append((g,{name:{"win":int(d>0) if name in ("CX","M1") else int(d<0)}
                        for name in ARMS}))
    return rows


class Analysis(unittest.TestCase):
    def test_difference_in_differences(self):
        rows=miniature()
        x=estimate(rows,"smoke","structured","CX-C2")
        y=estimate(rows,"smoke","structured","interaction")
        self.assertEqual((x["delta_pp"],x["clusters"],x["rescues"],x["losses"]),(25,2,2,1))
        self.assertEqual(y["delta_pp"],50)
        self.assertEqual(y["difference_counts"],{"2":2,"-2":1,"0":1})
        self.assertAlmostEqual(y["finite_lower_pp"],2*x["finite_lower_pp"])

    def test_sparse_ties_leave_harm(self):
        rows=miniature()
        x=estimate(rows,"smoke","structured","C0-M0")
        self.assertTrue(x["sparse"])
        self.assertLess(x["adjusted_lower_pp"],0)
        self.assertEqual(x["bootstrap_lower_pp"],0)
        self.assertEqual(TAIL,0.05/26)
        self.assertEqual(design()["lower_tail"],TAIL)

    def test_gate_edges(self):
        data={}
        for k,c,minimum,margin,label in STUDY["analysis"]["tests"]:
            data.setdefault(k,{})[c]=dict(delta_pp=minimum or 0.,adjusted_lower_pp=margin+.01)
        initial=gates(data)
        self.assertEqual(len(initial),13)
        self.assertEqual(sum(v["required"] for v in initial.values()),12)
        self.assertTrue(all(v["passed"] for v in initial.values()))
        data["structured"]["CX-C2"]["delta_pp"]=.99
        data["healthy"]["CX-C2"]["adjusted_lower_pp"]=-.5
        updated=gates(data)
        self.assertFalse(updated["timing"]["passed"])
        self.assertFalse(updated["healthy_timing"]["passed"])

    def test_ceiling_uses_original_timed_failures(self):
        rows=[]
        logs=[]
        for i,(base,prior,after) in enumerate(((0,1,0),(1,0,1),(0,0,0))):
            g=dict(cluster=str(i),family="row")
            arms={"C0":dict(win=base),"C2":dict(win=prior),"CX":dict(win=after,cost=int(i<2))}
            rows.append((g,arms))
            if i<2:
                logs.append(dict(arm="CX",reason="cycle",cluster=str(i),base_won=base,old_won=prior,
                      won=after,prior_fired=True,actual_two_positions=True,base_blocked=False,
                      new_blocked=False,consensus=False,new_patch=None,extra_ticks=0,pickup_delta=0))
        out=reach(rows,logs,"C")
        self.assertEqual((out["ceiling_wins"],out["misses_unreached"]),(1,1))
        self.assertEqual(out["displaced_later_flat"]["losses"],1)
        self.assertEqual(out["cycle_first"]["rescues"],1)
