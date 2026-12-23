import unittest

from cycle.automaton import classes, check, encode, literal, rename, sample
from src.guard import decode


class WindowCheck(unittest.TestCase):
    def test_representatives(self):
        for label in range(8):
            self.assertEqual(encode(((label,1),),1,0,1)[:7],decode(sample(label)))
        self.assertIsNone(decode(sample(-1)))

    def test_action_and_pickup_labels_survive(self):
        self.assertEqual(rename(((7,3),(2,3),(5,2))),((1,3),(0,3),(3,2)))
        self.assertEqual(classes(((0,1),(2,2),(4,2))),[-1,0,1,2,4,6])
        self.assertEqual(classes(((1,1),(0,2),(1,2))),[-1,0,1,2,3])
        self.assertEqual(literal(((0,1),(2,2))*2),4)
        self.assertEqual(literal(((0,1),(3,2))*2),0)
        self.assertEqual(literal(((0,1),(2,1))*2),1)

    def test_first_action(self):
        early=check("either",3)
        self.assertFalse(early["events"]["repeat"] or early["events"]["cycle"])
        valid=check("either",4)
        self.assertEqual(valid["events"]["repeat"],8)
        self.assertEqual(valid["events"]["cycle"],12)
