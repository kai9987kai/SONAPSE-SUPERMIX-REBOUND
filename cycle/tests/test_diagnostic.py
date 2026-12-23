"""Static path lower bounds checked by exhaustive state search on tiny boards."""
import unittest
from collections import deque
from cycle.diagnostic import Shortest, suffix


BOARD=("#######",
       "#.....#",
       "#.###.#",
       "#...#.#",
       "#.#...#",
       "#...#.#",
       "#######")
TARGETS=((3,2),(2,5),(5,1),(5,5),(1,4))


def exhaustive(pos,mask):
    queue=deque([(pos,mask,0)])
    seen=set()
    while queue:
        point,subset,d=queue.popleft()
        if not subset:
            return d
        if (point,subset) in seen:
            continue
        seen.add((point,subset))
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
            q=(point[0]+dy,point[1]+dx)
            if BOARD[q[0]][q[1]]==".":
                new=subset & ~(1<<TARGETS.index(q)) if q in TARGETS else subset
                queue.append((q,new,d+1))
    raise AssertionError("disconnected fixture")


class Geometry(unittest.TestCase):
    def setUp(self):
        self.b=Shortest(BOARD,TARGETS)

    def test_all_subsets(self):
        for pos in ((1,1),(3,3),(4,1),(4,5)):
            for mask in range(32):
                self.assertEqual(self.b.minimum(pos,mask),exhaustive(pos,mask))

    def test_first_impossible(self):
        start=(1,1)
        optimum=exhaustive(start,31)
        states=self.b.states(start,"W"*60)
        self.assertEqual(self.b.boundary(states),61-optimum)
        self.assertIsNone(self.b.boundary(states[:61-optimum]))
        for path in ("ENSW"*15,"SSSSNN"*10,"E"*60,"WWSSNNEEEE"*6):
            s=self.b.states(start,path)
            flags=[t+exhaustive(*state)<=60 for t,state in enumerate(s)]
            self.assertEqual(flags,sorted(flags,reverse=True))
            self.assertEqual(flags.index(False),self.b.boundary(s))

    def test_suffix(self):
        for path,answer in (("NN","stationary"),("WNWN","stationary"),
                            ("EWEW","shuttle"),("SENS","no_match"),
                            ("EEWWEEWW","longer"),("EEEWEEEW","no_match")):
            states=self.b.states((1,1),path)
            self.assertEqual(suffix(path,states),answer,msg=path)

    def test_pickup_excludes_loop(self):
        path="EWEW"
        states=self.b.states((1,3),path)
        self.assertEqual(suffix(path,states),"no_match")
