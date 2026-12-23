"""Only starting layouts change. Reuse GridWorld observation, step and deadlines."""
import random
import numpy as np
from src import vendor  # noqa: F401
from parallax.worlds import GridWorld, stream, valid_layout, target_hash


def board(seed, family):
    w = GridWorld(seed)
    rng = random.Random(stream(seed, "rebound/1/"+family))
    for _ in range(256):
        z = np.ones((13,13), dtype=bool)
        z[1:12,1:12] = np.array([rng.random() < .145 for _ in range(121)]).reshape(11,11)
        if family == "mirror":
            z[:,7:12] = z[:,1:6][:,::-1]
            z[6,:][1:12] = False
        elif family == "islands":
            for i in range(2,12,2):
                for j in range(2,12,2):
                    z[i,j] = rng.random() < .58
        elif family == "slats":
            for col in (3,6,9):
                i = rng.randrange(1,9)
                z[i:i+4,col] = True
        elif family == "baffles":
            for row in (4,8):
                z[row,1:12] = True
                z[row,rng.sample(range(1,12),4)] = False
        elif family == "rooms":
            z[6,1:12] = z[1:12,6] = True
            for start in (1,7):
                z[6,rng.sample(range(start,start+5),2)] = False
                z[rng.sample(range(start,start+5),2),6] = False
        elif family == "braid":
            # Binary-tree maze with independent extra passages.
            z[:] = True
            for i in range(1,12,2):
                for j in range(1,12,2):
                    z[i,j] = False
                    if i == j == 1:
                        continue
                    if i == 1 or (j != 1 and rng.getrandbits(1)):
                        z[i,j-1] = False
                    else:
                        z[i-1,j] = False
            for i in range(1,12):
                for j in range(1,12):
                    if (i+j)%2 and rng.random() < .22:
                        z[i,j] = False
        elif family == "lattice":
            z[2:12:2,2:12:2] = True
            for i in (3,7,11):
                z[1:12,i] = False
        else:
            raise ValueError(family)
        w.walls = np.ascontiguousarray(np.rot90(z, rng.randrange(4)))
        cells = [tuple(map(int,p)) for p in np.argwhere(~w.walls)]
        picks = rng.sample(cells,6)
        w.start = w.pos = picks[0]
        w.res0 = frozenset(picks[1:])
        w.res = set(w.res0)
        if valid_layout(w):
            return w
    raise ValueError("layout exhausted")


def restore(g):
    w = board(g["target"],g["topology"])
    if target_hash(w,g["topology"]) != g["target_hash"] or w.fingerprint() != g["native_target"]:
        raise ValueError("board changed")
    return w


def regimes(g):
    if g["family"] == "healthy":
        return ["healthy"]
    if g["family"] == "ordinary":
        return ["persistent","random","scene"] + (["missing"] if g["stress"] else [])
    return ["structured"]


def stratum(g, regime):
    return "transfer" if g["transfer"] else regime
