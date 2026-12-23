"""Secondary confidence tables. Only the deployed observation interface is used."""
from src.controller import Navigator
from src.guard import Decision

SIZE = 8*16+8
NEIGHBOR = (7,17,11,13)


def symbol(run, active, local, donor, proposal, shadow, packet):
    touched = active and any((packet >> NEIGHBOR[k]) & 1 for k in (proposal,shadow))
    return (8*int(run>1) + 4*int(active) + 2*int(active and local==donor) + int(touched))


def concerns(x):
    return (4 if not x&4 else 0) | (x&3)


def pack(transition, decision):
    result = bytes([transition(q,x) for q in range(8) for x in range(16)] +
                   [int(decision(q)) for q in range(8)])
    if len(result)!=SIZE or max(result[:128])>7 or max(result[128:])>1:
        raise ValueError("invalid confidence table")
    return result


def accumulator(increments):
    if len(increments)!=16 or any(i not in range(-3,4) for i in increments):
        raise ValueError("invalid increments")
    def update(q,x):
        return min(7,max(0,(q if x&8 else 3)+increments[x]))
    return pack(update,lambda q:q>=4)


def controls():
    def votes(q,x,mask):
        return min(7,(q if x&8 else 0)+int(bool(concerns(x)&mask)))
    def saturate(q,x):
        return min(3,max(0,(q if x&8 else 0)+(1 if concerns(x) else -1)))
    def bank(q,x,mask):
        return (q if x&8 else mask)&concerns(x)
    return {
        "never":pack(lambda q,x:0,lambda q:False),
        "always":pack(lambda q,x:0,lambda q:True),
        "agreement_decay":pack(lambda q,x:votes(q,x,2),lambda q:q>=2),
        "last":pack(lambda q,x:concerns(x),bool),
        "count":pack(lambda q,x:votes(q,x,7),lambda q:q>=2),
        "saturating":pack(saturate,lambda q:q>=2),
        "bank":pack(lambda q,x:bank(q,x,7),bool),
        "bank_no_message_bit":pack(lambda q,x:bank(q,x,6),bool),
        "untrained":accumulator([0]*16),
    }


def value(table, prefix):
    q = 0
    for x in prefix:
        q = table[16*q+x]
    return table[128+q]


class CounterNavigator(Navigator):
    def __init__(self, table):
        super().__init__("C1",4)
        if type(table) is not bytes or len(table)!=SIZE or max(table[:128])>7 or max(table[128:])>1:
            raise ValueError("invalid state machine")
        self.table = table

    def reset(self,packet):
        super().reset(packet)
        self.q = 0

    def step(self,obs):
        p = self.base
        last,n = p.last,p.repeats
        output = super().step(obs)
        f = p.log
        k = symbol(self.state[8],f["active"],f["local"],f["donor"],f["cmd"],
                   f["fallback"],p.hint or 0)
        self.q = self.table[16*self.q+k]
        if output.reason in ("left","mapper") and not self.table[128+self.q]:
            p.last = f["cmd"]
            p.repeats = n+1 if last==p.last else 1
            return Decision(self.state,p.last,"abstain")
        return output
