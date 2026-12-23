import inspect
import itertools
import math
import random
import unittest
from cycle.guard import EMPTY, advance, validate
from cycle.policy import factory, CycleNavigator
from src.guard import FRAME, LEFT
from bench.history import fixtures
from bench.agent_run import run
from parallax.worlds import Timeline
from parallax.reference import twins


def wire(symbol,previous=None):
    x=[0.]*55
    if symbol=="?":
        x[1]=-1
    elif symbol=="+":
        x[54]=1.
    elif symbol!="A":
        x[{"B":4,"C":25,"D":49}[symbol]]=1.
    if previous is not None:
        x[50+previous]=1
    return FRAME.pack(*x)


def simulate(symbols,cmds,mode="either"):
    s=EMPTY
    outcomes=[]
    last=None
    for sym,cmd in zip(symbols,cmds,strict=True):
        obs=wire(sym,last)
        out=advance(s,obs,cmd,mode)
        if advance(validate(bytes.fromhex(s.hex())),obs,cmd,mode)!=out:
            raise AssertionError("snapshot drift")
        s=validate(out.state)
        last=out.action
        outcomes.append(out)
    return outcomes


class Guard(unittest.TestCase):
    def test_first_eligible_fourth_proposal(self):
        for a,b in itertools.permutations(range(4),2):
            rows=simulate("ABAB",[a,b,a,b])
            self.assertEqual([r.state[18] for r in rows],[1,2,3,4])
            self.assertEqual([r.action for r in rows],[a,b,a,LEFT[b]])
            self.assertEqual([r.reason for r in rows],["wait"]*3+["cycle"])
            self.assertEqual(rows[-1].state[9],1)

    def test_requires_both_distinctions(self):
        for s,x in [("AAAA",[1,0]*2),("ABAB",[0]*4),("ABAB",[0,1,0,3]),
                    ("ABAC",[0,1]*2),("ABCB",[0,1]*2),("ABAD",[0,1]*2)]:
            self.assertFalse(any(u.state[9] for u in simulate(s,x)))
        self.assertEqual(simulate("ADAD",[2,0]*2)[-1].reason,"cycle")

    def test_reset_partial_overlap_and_missing(self):
        rows=simulate("ABCB CBC".replace(" ",""),[0,1,2,1,2,1,2])
        self.assertEqual([r.state[18] for r in rows],[1,2,2,3,4,4,4])
        for br in ("+","?"):
            rows=simulate("AB"+br+"ABAB",[1,0,1,2,3,2,3])
            self.assertEqual([r.state[18] for r in rows],[1,2,0,1,2,3,4])
            self.assertEqual(rows[-1].reason,"cycle")
            for i in range(4):
                q=list("ABAB")
                q[i]=br
                self.assertFalse(simulate(q,[0,1]*2)[-1].state[9])

    def test_one_shared_budget(self):
        for s,x,cause in [("ABAB?CCCC",[0,1,0,1,3]+[2]*4,"cycle"),
                          ("AAAA?BCBC",[2]*4+[3]+[0,1]*2,"repeat")]:
            rows=simulate(s,x)
            self.assertEqual(rows[3].reason,cause)
            self.assertEqual(sum(u.action!=i for u,i in zip(rows,x)),1)
            self.assertTrue(all(u.state[9] for u in rows[3:]))
        self.assertFalse(simulate("AAAA",[3]*4,"cycle")[-1].state[9])
        self.assertEqual(simulate("AAAA?BCBC",[2]*4+[3]+[0,1]*2,"cycle")[-1].reason,"cycle")

    def test_suffix_against_window_oracle(self):
        alphabet=list(itertools.product("AB",[0,1]))+[("?",2),("+",3)]
        for seq in itertools.product(alphabet,repeat=4):
            patches,acts=zip(*seq)
            pickup_free="+" not in patches and "?" not in patches
            cycle=(pickup_free and seq[:2]==seq[2:] and patches[0]!=patches[1] and acts[0]!=acts[1])
            repeat=len(set(seq))==1 and "?" not in patches
            cause="repeat" if repeat else ("cycle" if cycle else "wait")
            out=simulate(patches,acts)
            self.assertEqual(out[-1].action,LEFT[acts[-1]] if cycle or repeat else acts[-1])
            if cycle or repeat:
                self.assertEqual(out[-1].reason,cause)
        rng=random.Random(985622)
        for _ in range(100):
            seq=rng.choices(alphabet,k=60)
            symbols,acts=zip(*seq)
            rows=simulate(symbols,acts)
            expected=next((j for j in range(3,60) if
                ("?" not in symbols[j-3:j+1] and len(set(seq[j-3:j+1]))==1) or
                (not set(symbols[j-3:j+1])&set("?+") and seq[j-3:j-1]==seq[j-1:j+1]
                 and symbols[j]!=symbols[j-1] and acts[j]!=acts[j-1])),None)
            self.assertEqual([k for k,r in enumerate(rows) if r.action!=acts[k]],[] if expected is None else [expected])

    def test_reject_invalid(self):
        self.assertEqual(len(EMPTY),19)
        for s in [b"",bytes(18),bytes(20),bytes([255])*19,bytes(9)+b"\x02"+bytes(9),
                  bytes(18)+b"\x02",bytes(8)+b"\x01"+bytes(9)+b"\x04"]:
            with self.assertRaises(ValueError):
                validate(s)
        for v in [math.nan,math.inf,0.5,-2]:
            with self.assertRaises(ValueError):
                advance(EMPTY,FRAME.pack(v,*([0]*54)),0)
        for a in (4,-1,1.0,True):
            with self.assertRaises(ValueError):
                advance(EMPTY,wire("A"),a)
        with self.assertRaises(ValueError):
            advance(EMPTY,wire("A"),0,"custom")
        self.assertEqual(advance(EMPTY,FRAME.pack(-0.,*([0]*54)),0),advance(EMPTY,wire("A"),0))


class Controller(unittest.TestCase):
    def test_contract_and_reset(self):
        self.assertEqual(list(inspect.signature(CycleNavigator.step).parameters),["self","obs"])
        self.assertEqual(list(inspect.signature(CycleNavigator.reset).parameters),["self","packet"])
        for arm in ("CX","MX","CY","MY"):
            p=factory(arm,4)
            with self.assertRaises(ValueError):
                p.reset(b"x")
            p.reset(bytes(4))
            with self.assertRaises(ValueError):
                p.step({"wall":1})
            p.step(wire("A"))
            with self.assertRaises(ValueError):
                p.step(wire("B"))
            p.reset(bytes(4))
            self.assertEqual(p.state,EMPTY)

    def test_hidden_motion_is_unavailable(self):
        a,b=twins()
        self.assertEqual(a["frames"],b["frames"])
        self.assertNotEqual(a["positions"],b["positions"])
        for arm in ("CX","MX","CY","MY"):
            results=[]
            for world in (a,b):
                p=factory(arm,4)
                p.reset(bytes.fromhex("00200002"))
                seen=[]
                for frame,cmd in zip(world["frames"],(3,0,None),strict=True):
                    prev,n=p.base.last,p.base.repeats
                    seen.append(p.step(FRAME.pack(*frame)))
                    if cmd is not None:
                        p.base.last=cmd
                        p.base.repeats=n+1 if prev==cmd else 1
                results.append(seen)
            self.assertEqual(*results)

    def test_unchanged_prefix_and_factual_next_command(self):
        for g,d,r in fixtures():
            tl=Timeline(g,r)
            for arm in ("CX","MX","CY","MY"):
                base=arm[0]+"0"
                original,frames,_=run(tl,d,base,4,trace=True)
                other,actual,_=run(tl,d,arm,4,trace=True,factory=factory)
                self.assertLessEqual(other["cost"],1)
                if not other["cost"]:
                    self.assertEqual(original["trace"],other["trace"])
                a,b=factory(arm,4),factory(base,4)
                for p in (a,b):
                    p.reset(bytes.fromhex(original["packet"]))
                for source,event in zip(frames,actual):
                    self.assertEqual(source["obs"],event["obs"])
                    obs=bytes.fromhex(source["obs"])
                    x,y=a.step(obs),b.step(obs)
                    self.assertEqual(x.action,event["action"])
                    self.assertEqual(a.base.log,b.base.log)
                    for branch in ("first","second"):
                        self.assertEqual(getattr(a.base,branch).h.tobytes(),getattr(b.base,branch).h.tobytes())
                    if x.action!=y.action:
                        break
                    self.assertEqual(a.base.repeats,b.base.repeats)
                for x,y in zip(actual,actual[1:]):
                    self.assertEqual(FRAME.unpack(bytes.fromhex(y["obs"]))[50+x["action"]],1)
                if arm=="CX" and g["id"]==2851:
                    self.assertEqual((other["first"],other["reason"],other["path"][3]),(3,"repeat","W"))


if __name__=="__main__":
    unittest.main()
