"""32-byte observation-only late search guard with one shared override.

0..18    Unchanged cycle machine, including the spent flag at byte 9.
19       Saturating pickup count (0..5), rule tag and fixed-turn flag.
20..31   Three 32-bit full or six 16-bit core junction records, newest first.
         Low 25/9 bits hold raw walls. The top seven bits encode one of
         64 nonempty partial permutations of issued commands, oldest first.
"""
from itertools import permutations
from struct import Struct
from cycle.guard import advance as early, validate as validate_early
from src.guard import Decision, LEFT

EMPTY = bytes(32)
RULES = ("full-return", "core-return", "full-any", "core-any")
ORDERS = ((),) + tuple(p for n in range(1,5) for p in permutations(range(4),n))
CODES = {order:i for i,order in enumerate(ORDERS)}
FULL = Struct("<3I")
CORE = Struct("<6H")
WALLS = (1<<25)-1
NEIGHBORS = (7,17,11,13)
JUNCTION = sum(1<<i for i in NEIGHBORS)


def template(walls, width):
    if width==25:
        return walls
    return ((walls>>6)&7) | (((walls>>11)&7)<<3) | (((walls>>16)&7)<<6)


def unpack(state, rule, fixed):
    if type(state) is not bytes or len(state)!=32 or rule not in RULES or type(fixed) is not bool:
        raise ValueError("invalid checkpoint or rule")
    index=RULES.index(rule)
    tag=((index+1)<<3) | (int(fixed)<<6)
    if state!=EMPTY and (state[19]&248!=tag or state[19]&7>5):
        raise ValueError("inconsistent guard tag or count")
    width,codec=(9,CORE) if index&1 else (25,FULL)
    words=codec.unpack_from(state,20)
    if not state[8] and any(words):
        raise ValueError("memory after a missing patch")
    keys=set()
    for i,word in enumerate(words):
        if not word:
            if any(words[i:]):
                raise ValueError("noncontiguous memory")
            break
        key=word&((1<<width)-1)
        if (not 1<=word>>width<=64 or key in keys or
                (key&template(JUNCTION,width)).bit_count()>1):
            raise ValueError("invalid junction record")
        keys.add(key)
    return tag,width,codec,words


def validate(state, rule, fixed=False):
    unpack(state,rule,fixed)
    validate_early(state[:19])
    return state


def exit_choice(walls, order, proposal, previous):
    """Prefer untried exits, then least recent. A command never proves motion."""
    left=LEFT[proposal]
    options=(left,left^1,proposal^1)
    fresh=[a for a in options if not (walls>>NEIGHBORS[a])&1 and a not in order]
    if fresh:
        # Avoid immediately reversing the previous command only as a tie-break.
        return next((a for a in fresh if previous is None or a!=(previous^1)),fresh[0])
    return next(a for a in order if a!=proposal and not (walls>>NEIGHBORS[a])&1)


def advance(state, obs, proposal, rule, fixed=False):
    tag,width,codec,words=unpack(state,rule,fixed)
    first=early(state[:19],obs,proposal)
    # The inherited decoder has now validated all 55 floats, including pickup.
    count=min(5,(state[19]&7)+int(obs[219]==63))
    head=first.state+bytes((tag|count,))
    if first.reason=="unknown":
        return Decision(head+bytes(12),proposal,"unknown")
    raw=int.from_bytes(head[:7],"little")
    walls=raw&WALLS
    if (walls&JUNCTION).bit_count()>1:
        return Decision(head+state[20:],first.action,first.reason)
    key=template(walls,width)
    mask=(1<<width)-1
    slot=next((i for i,x in enumerate(words) if x and x&mask==key),len(words))
    order=ORDERS[words[slot]>>width] if slot<len(words) else ()
    action,reason=first.action,first.reason
    if (reason=="wait" and count==4 and (raw>>25)&WALLS==0 and order and
            key!=template(int.from_bytes(state[:4],"little")&WALLS,width) and
            (rule.endswith("-any") or proposal in order)):
        previous=next((a for a in range(4) if obs[203+4*a]==63),None)
        action=LEFT[proposal] if fixed else exit_choice(walls,order,proposal,previous)
        reason="late"
        head=head[:9]+b"\x01"+head[10:]
    updated=tuple(a for a in order if a!=action)+(action,)
    item=key|(CODES[updated]<<width)
    bank=(item,)+words[:slot]+words[slot+1:]
    return Decision(head+codec.pack(*bank[:len(words)]),action,reason)
