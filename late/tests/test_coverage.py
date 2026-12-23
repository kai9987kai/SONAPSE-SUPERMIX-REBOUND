import struct
import unittest
from late.coverage import first_hits, STAGES


def hits(keys, path, fourth=4, parent=-1, visible=()):
    patches = [struct.pack("<51f", *((k>>i)&1 for i in range(25)), t in visible,
                           *([0]*24), t in (1, 2, 3, fourth)) for t,k in enumerate(keys)]
    return first_hits(path, patches, fourth, parent)


class Coverage(unittest.TestCase):
    def test_tie_and_last_pickup(self):
        keys = [1,2,3,2,3]
        self.assertEqual(tuple(hits(keys, "NENEN")), STAGES)
        self.assertEqual(tuple(hits(keys, "NENEN", parent=4)), STAGES[:2])
        self.assertEqual(tuple(hits(keys, "NENEN", fourth=5)), STAGES[:1])
        self.assertEqual(tuple(hits(keys, "NENEN", parent=1)), STAGES[:2])

    def test_nested_conditions(self):
        self.assertEqual(tuple(hits([1,2,3,2,3], "NENEN", visible=(4,))), STAGES[:3])
        self.assertEqual(tuple(hits([1,2,3,2,(1<<7)|(1<<13)], "NENEN")), STAGES[:4])
        self.assertEqual(tuple(hits([1,2,3,2,2], "NENEN")), STAGES[:5])
        self.assertEqual(tuple(hits([1,2,3,2,4], "NENEN")), STAGES[:6])
        self.assertEqual(tuple(hits([1,2,3,4,1], "NENEN")), STAGES[:7])
        self.assertEqual(tuple(hits([1,2,3,2,3], "NENEE")), STAGES[:8])

    def test_eviction_discards_old_attempts(self):
        record = hits([1,2,3,4,1,4,1,4,1], "NENESENES", fourth=6, visible=(7,))
        self.assertEqual(record["retained"], 6)
        self.assertEqual(record["tried"], 8)
