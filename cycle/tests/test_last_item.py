import unittest
from cycle.last_item import distances, final_target, visible_window


class FinalItem(unittest.TestCase):
    def classify(self,path):
        assert len(path)==60
        walls=["#"*13]+["#"+"."*11+"#"]*11+["#"*13]
        points,fourth,last=final_target(walls,(1,1),[(1,x) for x in (2,3,4,5,10)],path)
        self.assertEqual(last,(1,10))
        return visible_window(points,fourth,last,distances(walls,last))

    def test_never_visible(self):
        x=self.classify("EEEEWWWW"+"N"*52)
        self.assertFalse(x["ever_seen"])
        self.assertEqual(x["slack"],51)
        self.assertEqual(x["label"],"never_visible_after_fourth")

    def test_too_late_at_pickup(self):
        x=self.classify("N"*54+"E"*6)
        self.assertEqual(x["label"],"too_late_at_fourth")
        self.assertEqual(x["slack"],-3)

    def test_first_view_before_cutoff(self):
        self.assertEqual(self.classify("E"*7+"N"*53)["label"],"visible_in_time")

    def test_late_view(self):
        x=self.classify("E"*4+"N"*52+"E"*4)
        self.assertEqual(x["label"],"visible_only_too_late")
        self.assertTrue(x["after"])
        self.assertTrue(x["still_feasible"])

    def test_final_observation_excluded(self):
        x=self.classify("E"*4+"N"*53+"E"*3)
        self.assertFalse(x["ever_seen"])
        self.assertEqual(x["label"],"never_visible_after_fourth")
