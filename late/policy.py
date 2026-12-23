"""Adapter for a frozen policy and an opt-in observation-only decision."""
from cycle.policy import factory as earlier
from src.controller import Navigator
from .guard import advance, EMPTY, RULES

NEW=("CL","ML","CF","MF")


class LateNavigator(Navigator):
    def __init__(self,arm,threshold,rule):
        if arm not in NEW or type(threshold) is not int or threshold!=4 or rule not in RULES:
            raise ValueError("unknown late-search configuration")
        super().__init__(arm[0]+"0",threshold)
        self.arm,self.rule,self.fixed=arm,rule,arm[1]=="F"

    def reset(self,packet):
        super().reset(packet)
        self.state=EMPTY

    def step(self,obs):
        if type(obs) is not bytes or len(obs)!=220:
            raise ValueError("one observation required")
        p=self.base
        previous,count=p.last,p.repeats
        proposed=p.step(obs)
        choice=advance(self.state,obs,proposed,self.rule,self.fixed)
        self.state=choice.state
        if choice.action!=proposed:
            # Only commit the issued command. All probes and GRU calls stand.
            p.last=choice.action
            p.repeats=count+1 if previous==p.last else 1
        return choice


def factory(arm,threshold,*,rule):
    if arm in NEW:
        return LateNavigator(arm,threshold,rule)
    return earlier(arm,threshold)
