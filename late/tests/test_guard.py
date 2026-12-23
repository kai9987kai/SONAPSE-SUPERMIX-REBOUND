import inspect
import itertools
import random
import unittest
from functools import partial
from bench.agent_run import run
from bench.history import fixtures
from late.guard import (advance, EMPTY, RULES, ORDERS, NEIGHBORS, FULL, CORE,
                        validate, exit_choice, template)
from late.policy import factory, LateNavigator
from late.basis import GRID
from src.guard import FRAME, LEFT
from parallax.worlds import Timeline


def frame(key=0, pickup=0, prev=None, resource=False, missing=False):
    values=[float((key>>i)&1) for i in range(25)]+[0.]*30
    values[25]=int(resource)
    values[-1]=pickup
    if prev is not None:
        values[50+prev]=1
    if missing:
        values[1]=-1
    return FRAME.pack(*values)


A,B,C,D,E,F,G=(0,1<<6,1<<8,1<<16,1<<18,1<<12,1<<11)
HALL=(1<<7)|(1<<17)
PREFIX=[(HALL,0,1),(A,0,1),(B,1,1)]


def play(rows,rule=RULES[0],fixed=False):
    state=EMPTY
    out=[]
    previous=None
    for row in rows:
        key,cmd,pick,*flags=row
        obs=frame(key,pick,previous,*flags)
        step=advance(state,obs,cmd,rule,fixed)
        if step!=advance(bytes.fromhex(state.hex()),obs,cmd,rule,fixed):
            raise AssertionError("checkpoint round trip")
        state=validate(step.state,rule,fixed)
        previous=step.action
        out.append(step)
    return out


class Guard(unittest.TestCase):
    def test_first_legal_decision(self):
        for rule in RULES:
            x=play(PREFIX+[(A,0,1)],rule)
            self.assertEqual([u.state[19]&7 for u in x],[1,2,3,4])
            self.assertEqual([u.reason for u in x],["wait"]*3+["late"])
            self.assertEqual(x[-1].action,2)
            self.assertTrue(x[-1].state[9])
            self.assertEqual(len(x[-1].state),32)

    def test_does_not_treat_blocked_as_executed(self):
        for rule in RULES:
            x=play(PREFIX+[(B,1,1),(B,1,0),(B,1,0)],rule)
            self.assertEqual(x[-1].reason,"wait")
            self.assertFalse(any(s.state[9] for s in x))

    def test_visible_or_no_fourth_or_unfamiliar_or_fifth(self):
        for rule in RULES:
            for end in [[(A,0,1,True)],[(A,0,0)],[(C,0,1)],[(HALL,0,1)],
                        [(A,0,1,True),(B,1,1)]]:
                self.assertFalse(play(PREFIX+end,rule)[-1].state[9])

    def test_unknown_keeps_count_even_on_fourth(self):
        for rule in RULES:
            x=play(PREFIX+[(A,0,1,False,True),(A,0,0),(B,1,0),(A,0,0)],rule)
            self.assertEqual(x[3].reason,"unknown")
            self.assertEqual(x[3].state[19]&7,4)
            self.assertEqual(x[3].state[20:],bytes(12))
            self.assertEqual([u.reason for u in x[-3:]],["wait","wait","late"])

    def test_earlier_or_simultaneous_wins(self):
        for rule in RULES:
            for before,why in [([(HALL,3,0)]*4,"repeat"),
                               ([(A,2,0),(B,0,0)]*2,"cycle")]:
                xs=play(before+[(D,1,1,False,True)]+PREFIX+[(A,0,0)],rule)
                self.assertEqual(xs[3].reason,why)
                self.assertEqual(sum(u.action!=r[1] for u,r in zip(xs,before+[(D,1,1)]+PREFIX+[(A,0,0)])),1)
                self.assertTrue(all(u.state[9] for u in xs[3:]))
            # Only B has no visible resource, so ABAB and its revisit coincide.
            ys=play([(HALL,0,1)]*3+[(D,1,1)]+[(A,2,0,True),(B,0,0)]*2,rule)
            self.assertEqual(ys[-1].reason,"cycle")

    def test_no_second_intervention(self):
        for rule in RULES:
            xs=play(PREFIX+[(A,0,1),(C,3,0,False,True)]+[(B,3,0)]*4+[(A,1,0),(B,2,0)]*2,rule)
            self.assertEqual(xs[3].reason,"late")
            self.assertTrue(all(u.state[9] for u in xs[3:]))
            self.assertEqual(xs[4].reason,"unknown")
            self.assertEqual([u.reason for u in xs[5:]],["spent"]*8)

    def test_tie_break_left_control_and_issued_order(self):
        for rule in RULES:
            rows=PREFIX[:-1]+[(B,3,1),(A,0,1)]
            chosen=play(rows,rule)[-1]
            ctrl=play(rows,rule,True)[-1]
            self.assertEqual(chosen.action,3)
            self.assertEqual(ctrl.action,2)
            self.assertEqual(chosen.reason,ctrl.reason)
            first=(CORE if rule.startswith("core") else FULL).unpack_from(chosen.state,20)[0]
            self.assertEqual(ORDERS[first>>(9 if rule.startswith("core") else 25)],(0,3))

    def test_window_and_proposal_requirements(self):
        for rule in RULES:
            self.assertEqual(play(PREFIX+[(A,3,1)],rule)[-1].reason=="late",rule.endswith("any"))
            self.assertEqual(play(PREFIX+[(1,0,1)],rule)[-1].reason=="late",rule.startswith("core"))
            xs=play(PREFIX+[(C,0,0),(D,0,0),(A,0,1)],rule)
            self.assertEqual(xs[-1].reason=="late",rule.startswith("core"))
            self.assertEqual(play(PREFIX+[(i,0,0) for i in (C,D,E,F,G)]+[(A,0,1)],rule)[-1].reason,"wait")

    def test_permutations_and_all_open_alternatives(self):
        self.assertEqual(len(set(ORDERS)),65)
        for order,cmd,prev,block in itertools.product(ORDERS,range(4),[None,0,1,2,3],[None,0,1,2,3]):
            walls=0 if block is None else 1<<NEIGHBORS[block]
            a=exit_choice(walls,order,cmd,prev)
            poss=set(range(4))-{cmd,block}
            self.assertIn(a,poss)
            if poss-set(order):
                self.assertNotIn(a,order)
                if prev is not None and len(poss-set(order))>=2:
                    self.assertNotEqual(a,prev^1)
            else:
                self.assertEqual(a,min(poss,key=order.index))

    def test_full_vs_core(self):
        for i in range(25):
            self.assertEqual(template(1<<i,25),1<<i)
            self.assertEqual(bool(template(1<<i,9)),1<=i//5<=3 and 1<=i%5<=3)

    def test_validation(self):
        self.assertEqual(GRID,RULES)
        self.assertEqual(tuple(inspect.signature(advance).parameters),("state","obs","proposal","rule","fixed"))
        rule=GRID[0]
        for state in (bytearray(32),bytes(31),bytes(33),bytes([255])*32):
            with self.assertRaises(ValueError):
                validate(state,rule)
        for bad in (True,4,-1,1.0,None):
            with self.assertRaises(ValueError):
                advance(EMPTY,frame(),bad,rule)
        for x in (b"",bytearray(frame()),frame()+b"x",FRAME.pack(*([0]*54+[-1])),
                  FRAME.pack(*([0]*50+[1,1,0,0,0])),FRAME.pack(*([float("nan")]+[0]*54))):
            with self.assertRaises(ValueError):
                advance(EMPTY,x,1,rule)
        s=play(PREFIX)[-1].state
        for other,fixed in [(GRID[1],False),(rule,True),("bad",False)]:
            with self.assertRaises(ValueError):
                validate(s,other,fixed)
        for x in (s[:19]+b"\x0e"+s[20:],s[:20]+bytes(4)+s[24:],
                  s[:24]+s[20:24]+s[28:],s[:23]+b"\xff"+s[24:]):
            with self.assertRaises(ValueError):
                validate(x,rule)

    def test_random_stream_checkpoint_and_budget(self):
        rng=random.Random(209813)
        for rule,fixed in itertools.product(RULES,(False,True)):
            for _ in range(10):
                rows=[(rng.choice((A,B,C,D,HALL,G)),rng.randrange(4),int(i in (4,7,10,13)),
                       rng.random()<.2,rng.random()<.04) for i in range(60)]
                xs=play(rows,rule,fixed)
                self.assertLessEqual(sum(u.action!=r[1] for u,r in zip(xs,rows)),1)
                self.assertEqual(xs[-1].state[19]&7,4)

    def test_historical_base_and_no_change_parity(self):
        for g,d,r in fixtures():
            tl=Timeline(g,r)
            for prefix in "CM":
                baseline=run(tl,d,prefix+"0",4)
                for rule in RULES:
                    f=partial(factory,rule=rule)
                    self.assertEqual(baseline,run(tl,d,prefix+"0",4,factory=f))
                    late=run(tl,d,prefix+"L",4,factory=f)
                    fixed=run(tl,d,prefix+"F",4,factory=f)
                    self.assertEqual((late["first"],late["reason"]),(fixed["first"],fixed["reason"]))
                    if not late["cost"]:
                        self.assertEqual(baseline["trace"],late["trace"])
                    if late["reason"]!="late":
                        self.assertEqual(late["trace"],run(tl,d,prefix+"X",4,factory=f)["trace"])

    def test_reset_does_not_leak(self):
        for arm in ("MF","CF","ML","CL"):
            agent=LateNavigator(arm,4,RULES[0])
            agent.reset(bytes(4))
            first=agent.step(frame())
            agent.reset(bytes(4))
            self.assertEqual(agent.state,EMPTY)
            self.assertEqual(agent.step(frame()),first)
            with self.assertRaises(ValueError):
                agent.reset(bytes(5))
            with self.assertRaises(ValueError):
                agent.step(bytes(216))
