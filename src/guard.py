"""REBOUND r1. Pure observation-only transition, also specified in runtime/c99.

State bytes 0..6 hold the exact 51 binary features. Byte 7 holds the
proposal, byte 8 the matching frame count, byte 9 the spent flag.
"""
from struct import Struct
from typing import NamedTuple

FRAME = Struct("<55f")
EMPTY = bytes(10)
LEFT = (2, 3, 1, 0)  # NSWE


class Decision(NamedTuple):
    state: bytes
    action: int
    reason: str


def decode(obs):
    if type(obs) is not bytes or len(obs) != 220:
        raise ValueError("expected serialized little-endian 55 f32")
    x = FRAME.unpack(obs)
    value = 0
    missing = False
    for i, y in enumerate(x):
        if y == -1 and i < 25:
            missing = True
        elif y == 1:
            value |= 1 << i
        elif y != 0:
            raise ValueError("noncanonical sample")
    if sum(x[50:54]) > 1:
        raise ValueError("invalid previous command")
    bits = (value & ((1 << 50) - 1)) | ((value >> 54) << 50)
    return None if missing else bits.to_bytes(7, "little")


def validate(state):
    if (type(state) is not bytes or len(state) != 10 or state[6] > 7 or state[7] > 3
            or state[8] > 60 or state[9] > 1 or (not state[8] and any(state[:8]))):
        raise ValueError("invalid r1 snapshot")
    return state


def advance(state, obs, proposal, shadow, threshold, alternate=False):
    """One call per proposal. A count of two means one identical transition."""
    validate(state)
    if (type(proposal) is not int or proposal not in range(4) or type(shadow) is not int
            or shadow not in range(4) or type(threshold) is not int or not 2 <= threshold <= 60):
        raise ValueError("invalid configuration or command")
    bits = decode(obs)
    spent = state[9]
    if bits is None:
        return Decision(EMPTY[:9]+state[9:], proposal, "unknown")
    same = bits == state[:7] and proposal == state[7]
    run = min(60, state[8]+1) if same else 1
    fire = not spent and run >= threshold
    state = bits + bytes((proposal, run, int(spent or fire)))
    if not fire:
        return Decision(state, proposal, "spent" if spent else "wait")
    if alternate or shadow == proposal:
        return Decision(state, LEFT[proposal], "left")
    return Decision(state, shadow, "mapper")
