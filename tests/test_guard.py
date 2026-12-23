import inspect
import math
import unittest

from src.guard import EMPTY, FRAME, advance, decode, validate
from src.controller import Navigator
from bench.history import fixtures
from bench.agent_run import run
from parallax.worlds import Timeline
from parallax.trial import trial
from parallax.paired import controller
from parallax.reference import twins

ZERO = bytes(220)


def frame(**kwargs):
    x = [0]*55
    for key,v in kwargs.items():
        x[int(key[1:])] = v
    return FRAME.pack(*x)


class Contract(unittest.TestCase):
    def test_frame(self):
        self.assertEqual(decode(ZERO), decode(frame(x2=-0.)))
        self.assertIsNone(decode(frame(x2=-1)))
        for i in [*range(50),54]:
            self.assertNotEqual(decode(ZERO),decode(frame(**{f"x{i}":1})))
        for i in range(50,54):
            self.assertEqual(decode(ZERO),decode(frame(**{f"x{i}":1})))
        for x in (frame(x31=-1),frame(x2=0.3),frame(x3=math.inf),frame(x1=math.nan),
                  frame(x50=1,x52=1),b"",bytes(219),bytes(221)):
            with self.assertRaises(ValueError):
                decode(x)

    def test_event_and_resume(self):
        for h in (2,3,4,6):
            for a in range(4):
                for m in range(4):
                    state = EMPTY
                    for t in range(60):
                        u = advance(state,ZERO,a,m,h)
                        self.assertEqual(u,advance(validate(bytes.fromhex(state.hex())),ZERO,a,m,h))
                        state = u.state
                        self.assertEqual(len(state),10)
                        self.assertEqual(t==h-1, u.action!=a)
                        self.assertIn(u.action,range(4))
                        if t==h-1 and m!=a:
                            self.assertEqual(m,u.action)
        for invalid in [b"",bytes([255])*10,bytes(9)+b"\x02",b"\x01"+bytes(9)]:
            with self.assertRaises(ValueError):
                validate(invalid)

    def test_oscillation_and_missing(self):
        s = EMPTY
        for i in range(60):
            out = advance(s,ZERO,i%2,2,2)
            self.assertEqual(out.action,i%2)
            s = out.state
        self.assertEqual(advance(s,frame(x4=-1),1,2,2).state,EMPTY)
        self.assertEqual(advance(s,frame(x54=1),1,2,2).reason,"wait")

    def test_equal_histories(self):
        # Forced E then N are factual commands on both sides. The observation
        # pair has distinct hidden motion and exactly the same serialized input.
        left,right = twins()
        self.assertNotEqual(left["positions"],right["positions"])
        self.assertEqual(left["frames"], right["frames"])
        for arm in ("C0","M0","C1","M1","C2"):
            decisions = []
            for world in (left,right):
                p = Navigator(arm,2)
                p.reset(bytes.fromhex("00200002"))
                seen = []
                for x,cmd in zip(world["frames"],(3,0,None),strict=True):
                    old,n = p.base.last,p.base.repeats
                    seen.append(p.step(FRAME.pack(*x)))
                    if cmd is not None:
                        p.base.last = cmd
                        p.base.repeats = n+1 if old == cmd else 1
                decisions.append(seen)
            self.assertEqual(*decisions)
        self.assertEqual(list(inspect.signature(Navigator.step).parameters),["self","obs"])
        self.assertEqual(list(inspect.signature(Navigator.reset).parameters),["self","packet"])

    def test_ingress(self):
        p = Navigator("C1")
        for x in (bytes(3),bytes(5),{}):
            with self.assertRaises(ValueError):
                p.reset(x)
        p.reset(bytes(4))
        with self.assertRaises(ValueError):
            p.step(dict(position=(5,5)))
        p.step(ZERO)
        with self.assertRaises(ValueError):
            p.step(ZERO)
        p.reset(bytes(4))
        self.assertEqual(p.state,EMPTY)


class Historical(unittest.TestCase):
    def test_disabled_and_no_trigger(self):
        for g,d,r in fixtures():
            tl = Timeline(g,r)
            for arm,mode in (("C","benefit"),("M","mapper")):
                ref,x,y = trial(tl,d,mode,trace=True)
                for variant,h in ((arm+"0",3),(arm+"1",60)):
                    row,legal,audit = run(tl,d,variant,h,trace=True)
                    if row["cost"]:
                        self.assertEqual(row["first"],59)
                    k = row["first"] if row["cost"] else len(x)
                    self.assertEqual(y[:k],audit[:k])
                    self.assertEqual([v["obs"] for v in x[:k]],[v["obs"] for v in legal[:k]])
                    if not row["cost"]:
                        for name in ("win","path","steps","hits","pickups","calls","agree","probes"):
                            self.assertEqual(ref[name],row[name])
                # Check every internal base state through no-intervention prefixes.
                a,b = Navigator(arm+"1",6),controller(mode,"mapper")
                packet = bytes.fromhex(ref["packet"])
                a.reset(packet)
                b.reset(packet)
                for v in x:
                    obs = bytes.fromhex(v["obs"])
                    decision = a.step(obs)
                    want = b.step(obs)
                    if decision.action != want:
                        break
                    self.assertEqual(a.base.log,b.log)
                    self.assertEqual(a.base.repeats,b.repeats)
                    for branch in ("first","second"):
                        self.assertEqual(getattr(a.base,branch).h.tobytes(),getattr(b,branch).h.tobytes())

    def test_factual_override(self):
        for g,d,r in fixtures():
            tl = Timeline(g,r)
            for h in (2,3,4,6):
                a,x,y = run(tl,d,"C1",h,trace=True)
                b = run(tl,d,"C2",h)
                self.assertEqual(a["first"],b["first"])
                self.assertLessEqual(a["steps"],60)
                self.assertLessEqual(a["calls"],2*a["steps"])
                self.assertLessEqual(a["probes"],2)
                for old,new in zip(x,x[1:]):
                    self.assertEqual(FRAME.unpack(bytes.fromhex(new["obs"]))[50+old["action"]],1)
                if g["id"]==2851:
                    self.assertEqual(a["first"],h-1)
                    self.assertEqual(a["path"][h-1],"W")
