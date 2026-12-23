"""Change only the receiver's initial layout. Use the pinned world dynamics."""
import random
import numpy as np
from src import vendor  # noqa: F401
from parallax.worlds import GridWorld, stream, valid_layout, target_hash


def board(seed, family):
    w = GridWorld(seed)
    rng = random.Random(stream(seed, "late/boards/v1/"+family))
    for _ in range(256):
        z = np.ones((13,13),dtype=bool)
        z[1:12,1:12] = np.array([rng.random()<.12 for _ in range(121)]).reshape(11,11)
        if family=="zigzag":
            # Two offset switchbacks.
            for r,c in ((2,2),(7,6)):
                z[r:r+4,c]=z[r:r+4,c+3]=True
                z[r+2,c:c+4]=True
                z[r+1,c]=z[r+3,c+3]=False
        elif family=="stairs":
            for r,c in ((2,4),(6,2),(6,7)):
                for i in range(3):
                    z[r+i,c+i:c+i+2]=True
        elif family=="fins":
            for r in (2,4,6,8,10):
                side=1 if r%4 else 7
                z[r,side:side+5]=True
                z[r,side+rng.randrange(1,4)]=False
        elif family=="terraces":
            # Three staggered rectangular dividers with a short return.
            for r,c in ((3,1),(6,5),(9,1)):
                z[r,c:c+7]=True
                z[r,c+rng.randrange(1,6)]=False
                j=c+6 if c==1 else c
                z[r-1:r+2,j]=True
                z[r-1:r+2,j+(1 if c==1 else -1)]=False
        elif family=="arcades":
            # Four three-sided alcoves facing the central aisles.
            for r,c in ((2,2),(2,8),(8,2),(8,8)):
                wall=r if r==2 else r+2
                z[wall,c:c+3]=True
                z[r+1,c]=z[r+1,c+2]=True
                z[r+1,c+1]=z[2*r+2-wall,c+1]=False
            z[6,2:11]=z[2:11,6]=False
        elif family=="galleries":
            # Symmetric flanking corridors and cross-links.
            z[2:11,3]=z[2:11,5]=True
            z[rng.sample(range(2,11),2),3]=False
            z[rng.sample(range(2,11),2),5]=False
            z[1:12,2]=z[1:12,4]=False
            z[:,7:12]=z[:,1:6][:,::-1]
            z[1:12,6]=False
        elif family=="spokes":
            for _ in range(4):
                z[1:5,6]=True
                z[4,5:8]=True
                z[rng.randrange(1,4),6]=False
                z=np.rot90(z)
            z[5:8,5:8]=False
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
