"""Adapter around the original mapper and candidate. No evaluator imports."""
from src.controller import Navigator
from .guard import advance, EMPTY


class CycleNavigator(Navigator):
    def __init__(self,arm,threshold=4):
        if arm not in ("MX","CX","MY","CY") or threshold!=4:
            raise ValueError("cycle arm or detector window")
        super().__init__(arm[0]+"0",4)
        self.arm=arm
        self.mode="either" if arm[1]=="X" else "cycle"

    def reset(self,packet):
        super().reset(packet)
        self.state=EMPTY

    def step(self,obs):
        if type(obs) is not bytes or len(obs)!=220:
            raise ValueError("expected one obs55 frame")
        p=self.base
        previous,count=p.last,p.repeats
        proposed=p.step(obs)
        choice=advance(self.state,obs,proposed,self.mode)
        self.state=choice.state
        if choice.action!=proposed:
            # The original evidence/GRU and diagnostic charge have already advanced.
            p.last=choice.action
            p.repeats=count+1 if previous==p.last else 1
        return choice


def factory(arm,threshold):
    if arm in ("MX","CX","MY","CY"):
        return CycleNavigator(arm,threshold)
    return Navigator(arm,threshold)
