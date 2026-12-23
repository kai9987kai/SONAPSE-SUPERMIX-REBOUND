"""Optional int8 confidence rule. No field comes from simulator state."""
from ..controller import Navigator
from ..guard import LEFT, FRAME, Decision

NEAR = (7,17,11,13)
DIM = 14


def features(obs,word,t,proposal,shadow,active,local,donor,axes,probe):
    x = FRAME.unpack(obs)
    a,b = NEAR[proposal],NEAR[shadow]
    return [1,int(active),int(active and local==donor),int(axes==0),
            int(t<8),int(t>=30),int(proposal==shadow),int(probe),
            (word>>a)&1,(word>>b)&1,int(x[a]),int(x[b]),
            int(any(x[25:50])),int(any(x[25+i] for i in NEAR))]


def choose(x,packed):
    """Options are continue, fixed guard, left. Conservative ties follow order."""
    if not packed or len(packed)%(DIM*2) or len(x)!=DIM:
        raise ValueError("invalid selector")
    values = memoryview(packed).cast("b")
    scores = [0,0,0]
    for offset in range(0,len(values),DIM*2):
        for k in range(2):
            scores[k+1] += sum(x[j]*values[offset+k*DIM+j] for j in range(DIM))
    return max(range(3),key=scores.__getitem__)


class Selector(Navigator):
    def __init__(self,threshold,packed):
        super().__init__("C1",threshold)
        self.packed = packed

    def step(self,obs):
        p = self.base
        prev,n = p.last,p.repeats
        out = super().step(obs)
        if out.reason not in ("left","mapper"):
            return out
        info = p.log
        a = info["cmd"]
        x = features(obs,p.hint or 0,info["t"],a,info["fallback"],info["active"],
                     info["local"],info["donor"],info["axes"],info["probe"])
        k = choose(x,self.packed)
        cmd = (a,out.action,LEFT[a])[k]
        p.last = cmd
        p.repeats = n+1 if prev==cmd else 1
        return Decision(self.state,cmd,("abstain",out.reason,"left")[k])
