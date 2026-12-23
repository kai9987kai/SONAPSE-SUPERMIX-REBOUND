import random
import unittest
from late.basis import GRID, labels
from late.guard import EMPTY, advance
from late.independent import ARMS, DEVELOPMENT
from late.window import opportunity, verify_late
from late.selection import classify
from late.tests.test_guard import A,B,C,D,E,F,G,HALL,frame


class Tape(unittest.TestCase):
    def test_oracle_on_random_paths(self):
        rng=random.Random(314011)
        counts=dict.fromkeys(GRID,0)
        for rule in GRID:
            for _ in range(240):
                state=EMPTY
                patches=[]
                path=""
                detected=None
                previous=None
                for t in range(40):
                    k=rng.choice((A,B,C,D,E,F,G,HALL,1,7,1<<7,1<<13,1<<17))
                    obs=frame(k,int(t in (1,4,6,9)),previous,rng.random()<.27,rng.random()<.055)
                    patches.append(obs[:200]+obs[216:])
                    a=rng.randrange(4)
                    path+="NSWE"[a]
                    x=advance(state,obs,a,rule)
                    if x.reason=="late":
                        detected=(t,"NSWE"[x.action])
                        counts[rule]+=1
                        break
                    if x.action!=a:
                        path=path[:-1]
                        patches.pop()
                        break
                    state=x.state
                    previous=x.action
                window=opportunity(path,patches,rule)
                self.assertEqual(detected,(window["t"],window["selected"]) if window else None)
        self.assertGreater(min(counts.values()),120)

    def test_checker_rejects_extra_or_wrong_move(self):
        base=dict(path="NNEN",first=-1,cost=0,trace="b",reason="none")
        choice=dict(path="NNEE",first=3,cost=1,trace="l",reason="late")
        window=dict(t=3,selected="E")
        self.assertTrue(verify_late("CL",choice,base,base,window))
        for wrong in (dict(path="NNEW"),dict(cost=2),dict(first=1),dict(reason="cycle")):
            with self.assertRaises(ValueError):
                verify_late("CL",dict(choice,**wrong),base,base,window)
        with self.assertRaises(ValueError):
            verify_late("CL",choice,base,base,None)

    def test_screen_and_rank(self):
        def example(loss=5,ordinary=2):
            def table(n,gains,losses,turns):
                return dict(n=n,rescues=gains,losses=losses,late=turns)
            return dict(structured={"CL-CX":table(1000,15,8,130),"CL-CF":table(1000,7,5,130)},
                        healthy={"CL-CX":table(1000,0,loss,18)},
                        **{k:{"CL-CX":table(100,0,ordinary,12)} for k in ("persistent","scene","random")})
        self.assertTrue(classify(example())["eligible"])
        self.assertEqual(classify(example())["rank"],[7,2,-8,-18])
        self.assertFalse(classify(example(6))["eligible"])
        self.assertFalse(classify(example(ordinary=3))["eligible"])

    def test_arms(self):
        for k in ("confirm","repeat"):
            self.assertEqual(labels(k),list(ARMS))
        for k in ("smoke","development"):
            self.assertEqual(labels(k),DEVELOPMENT)
        self.assertEqual((len(ARMS),len(DEVELOPMENT)),(11,23))
