"""Change only the receiver's initial layout. Use the pinned world dynamics."""
import random
import numpy as np
from src import vendor  # noqa: F401
from parallax.worlds import GridWorld, stream, valid_layout, target_hash


def board(seed, family):
    w = GridWorld(seed)
    rng = random.Random(stream(seed, "cycle/boards/v1/"+family))
    for _ in range(256):
        z = np.ones((13,13),dtype=bool)
        z[1:12,1:12] = np.array([rng.random()<.12 for _ in range(121)]).reshape(11,11)
        if family=="elbows":
            for r,c in ((3,3),(7,7)):
                z[r:r+3,c] = z[r,c:c+3] = True
        elif family=="pinwheel":
            for _ in range(4):
                z[1:6,4]=True
                z[rng.randrange(1,5),4]=False
                z=np.rot90(z)
            z[5:8,5:8]=False
            if rng.getrandbits(1):
                z=z[:,::-1]
        elif family=="courtyard":
            for _ in range(4):
                z[3,3:10]=True
                z[3,rng.randrange(4,9)]=False
                z=np.rot90(z)
            z[6,6]=False
        elif family=="parallel_halls":
            # Long symmetric passages, noisy entrances and two interior links.
            for col in (3,5,7,9):
                z[2:11,col]=True
                z[rng.sample(range(2,11),2),col]=False
            z[2:11,2:11:2]=False
        elif family=="diagonals":
            for shift in (-5,0,5):
                for r in range(1,12):
                    if 1<=r+shift<=11:
                        z[r,r+shift]=rng.random()<.76
        else:
            raise ValueError(family)
        w.walls = np.ascontiguousarray(np.rot90(z,rng.randrange(4)))
        picks = rng.sample([tuple(map(int,p)) for p in np.argwhere(~w.walls)],6)
        w.start = w.pos = picks[0]
        w.res0 = frozenset(picks[1:])
        w.res = set(w.res0)
        if valid_layout(w):
            return w
    raise RuntimeError("receiver layout exhausted")


def restore(g):
    w=board(g["target"],g["topology"])
    if target_hash(w,g["topology"])!=g["target_hash"] or w.fingerprint()!=g["native_target"]:
        raise ValueError("changed receiver layout")
    return w
