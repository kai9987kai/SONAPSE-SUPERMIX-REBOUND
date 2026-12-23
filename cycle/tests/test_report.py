import unittest
from xml.etree import ElementTree as ET

from cycle.figure import draw, limits
from cycle.report import overlap_row, overlap_summary


class MatchedTurns(unittest.TestCase):
    group=dict(id=17,cluster="board",family="row")

    @staticmethod
    def fixture():
        def before():
            return dict(trace="before",path="NSNS",win=0,reason="none",first=-1)
        def changed():
            return dict(trace="after",path="NSNE",win=1,reason="cycle",first=3,status="valid")
        return dict(C2=before(),M1=before(),CX=changed(),MX=changed())

    def test_call_is_distinct_from_trajectory_match(self):
        arms=self.fixture()
        score=dict(contrasts=dict(structured={k:dict(rescues=1,losses=0) for k in ("CX-C2","MX-M1")}))
        for expected in (1,0):
            row=overlap_row("confirm",self.group,arms)
            result=overlap_summary([row],score)
            self.assertEqual(row["candidate_turn"],4)
            self.assertEqual(result["shared"],1)
            self.assertEqual(result["matched"],expected)
            arms["MX"]["trace"]="later split"

    def test_new_failure_and_defer(self):
        arms=self.fixture()
        arms["CX"]["win"]=0
        arms["C2"]["win"]=1
        arms["MX"]=arms["M1"]
        row=overlap_row("repeat",self.group,arms)
        self.assertEqual(row["candidate_net"],-1)
        self.assertEqual(row["mapper_net"],0)
        self.assertIsNone(row["mapper_turn"])
        arms["CX"]=arms["C2"]
        self.assertIsNone(overlap_row("repeat",self.group,arms))

    def test_no_unexplained_split(self):
        for key,value in (("first",2),("path","NSNS"),("path","SSNE"),("reason","none")):
            arms=self.fixture()
            arms["CX"][key]=value
            with self.assertRaises(ValueError):
                overlap_row("repeat",self.group,arms)

    def test_cross_check_each_signed_count(self):
        arms=self.fixture()
        row=overlap_row("confirm",self.group,arms)
        score=dict(contrasts=dict(structured={k:dict(rescues=1,losses=0) for k in ("CX-C2","MX-M1")}))
        row["mapper_net"]=-1
        with self.assertRaises(ValueError):
            overlap_summary([row],score)


class OpportunityChart(unittest.TestCase):
    def test_counts_and_descriptions(self):
        data={k:limits(k) for k in ("confirm","repeat")}
        self.assertEqual(data,{"confirm":(13,17,22,82),"repeat":(3,3,6,82)})
        root=ET.fromstring(draw(data))
        marks=[e for e in root.findall(".//{*}rect") if e.get("width")=="8"]
        self.assertEqual(len(marks),164)
        palette=[e.get("fill") for e in root.findall(".//{*}rect") if e.get("width")=="12"]
        self.assertEqual(len(set(palette)),4)
        for batch,expected in ((marks[:82],[13,4,5,60]),(marks[82:],[3,0,3,76])):
            self.assertEqual([sum(e.get("fill")==p for e in batch) for p in palette],expected)
        self.assertIn("rescued 13",root.findtext("{*}desc"))

    def test_impossible_chain(self):
        with self.assertRaises(ValueError):
            draw({"confirm":(13,11,22,82),"repeat":(3,3,6,82)})
