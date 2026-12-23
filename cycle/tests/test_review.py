"""Release-level tests. Only historical fixtures and artificial effects."""
from copy import deepcopy
import unittest

from bench.agent_run import run
from bench.cohort import load as previous
from bench.layout import restore as historical
from bench.stats import interval
from cycle.directions import branch
from cycle.policy import factory
from cycle.review import bound, verify_branch, verify_inputs
from parallax.runner import deploy
from parallax.worlds import Timeline


class IndependentReview(unittest.TestCase):
    def test_inputs(self):
        design,commitment,worst=verify_inputs()
        self.assertEqual(len(commitment),64)
        self.assertLess(worst,design["analysis"]["p95_us"])

    def test_atom_and_fractional_interaction(self):
        effects={"row":{1:[1,0],2:[0,-2]},"column":{3:[2,0],4:[0,-1]}}
        v=bound(effects,.05/26,12,2)
        self.assertEqual(v["n"],8)
        self.assertEqual(v["clusters"],4)
        self.assertEqual(v["net"],0)
        self.assertEqual(v["percentile95"],[-75,75])
        scaled={k:{i:[x/2 for x in vals] for i,vals in ids.items()} for k,ids in effects.items()}
        original=interval(scaled,9018,.05/26,5000)
        self.assertAlmostEqual(v["finite"],2*original["finite_lower_pp"],places=8)
        self.assertEqual(v["support"],original["support"])
        self.assertLess(v["lower"],v["lower_bootstrap"])
        z=bound({"healthy":{i:[0] for i in range(4096)}},.05/26,12)
        self.assertEqual(z["percentile95"],[0,0])
        self.assertLess(z["lower"],0)
        self.assertGreater(z["lower"],-.5)

    def test_unequal_design_and_bad_effect(self):
        for effects in ({}, {"x":{1:[1],2:[0,1]}}, {"x":{1:[-2]}}):
            with self.assertRaises(ValueError):
                bound(effects,.05/26,12)

    def test_historical_direction_tampering(self):
        g=previous("development")[543]
        w=historical(g)
        donor=deploy(g)
        tl=Timeline(g,"healthy",w)
        rows={arm:run(tl,donor,arm,4,factory=factory) for arm in ("C0","C2","CX")}
        item=dict(id=g["id"],start=w.start,resources=sorted(w.res0),donor=donor,
                  walls=["".join("#" if b else "." for b in cells) for cells in w.walls],
                  results={"healthy":rows})
        entry=branch(g,item,"healthy","CX",w)
        def verify(record):
            return verify_branch(record,g,item,"healthy","CX")
        self.assertEqual(verify(entry)["additional_over_prior"],1)
        for field,value in (("prefix","0"*64),("first",4),("proposed","W"),("arm","MX")):
            with self.assertRaises(ValueError):
                verify(dict(entry,**{field:value}))
        for field,value in (("cost",0),("trace","0"*64),("win",0)):
            bad=deepcopy(entry)
            bad["paths"]["W"][field]=value
            with self.assertRaises(ValueError):
                verify(bad)
        del entry["paths"]["S"]
        with self.assertRaises(ValueError):
            verify(entry)


if __name__=="__main__":
    unittest.main()
