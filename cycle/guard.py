"""A 19-byte observation-only guard. No geography, clock or reward inputs.

Bytes 0:8 hold the last canonical patch + proposal, 8 the same-frame run,
9 the shared spent bit, 10:18 the preceding patch + proposal, and 18 the
length (saturating at four) of the pickup-free alternating suffix.
"""
from src.guard import Decision, LEFT, decode

EMPTY = bytes(19)
MODES = ("either", "cycle")


def validate(state):
    if (type(state) is not bytes or len(state)!=19 or state[6]>7 or state[7]>3 or
            state[8]>60 or state[9]>1 or state[16]>7 or state[17]>3 or state[18]>4):
        raise ValueError("invalid cycle checkpoint")
    if not state[8]:
        if any(state[:9]+state[10:]):
            raise ValueError("orphaned history")
        return state
    if bool(state[6]&4) != (state[18]==0):
        raise ValueError("pickup inconsistently encoded")
    if state[8]>1 and state[:8]!=state[10:18]:
        raise ValueError("inconsistent identical count")
    if state[18]>=2 and (state[16]&4 or state[:7]==state[10:17] or state[7]==state[17]):
        raise ValueError("inconsistent alternating suffix")
    return state


def advance(state, obs, proposal, mode="either"):
    """At ABAB, the fourth command is a proposal. All three earlier ones were issued."""
    validate(state)
    if mode not in MODES or type(proposal) is not int or proposal not in range(4):
        raise ValueError("invalid cycle configuration or action")
    patch=decode(obs)
    spent=state[9]
    if patch is None:
        return Decision(EMPTY[:9]+bytes([spent])+EMPTY[10:],proposal,"unknown")
    frame=patch+bytes([proposal])
    run=min(60,state[8]+1) if frame==state[:8] else 1
    if patch[6]&4:
        suffix=0
    elif not state[18] or state[:7]==patch or state[7]==proposal:
        suffix=1
    elif state[18]>=2 and state[10:18]==frame:
        suffix=min(4,state[18]+1)
    else:
        suffix=2
    cause="spent" if spent else "wait"
    if not spent:
        if suffix==4:
            cause="cycle"
        elif mode=="either" and run>=4:
            cause="repeat"
    fire=cause in ("cycle","repeat")
    out=frame+bytes((run,int(spent or fire)))+state[:8]+bytes([suffix])
    return Decision(out,LEFT[proposal] if fire else proposal,cause)
