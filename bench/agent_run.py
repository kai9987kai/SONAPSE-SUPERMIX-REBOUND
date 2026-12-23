"""Evaluator boundary. Controllers see only bytes passed to reset and step."""
from src.controller import Navigator
from src.guard import FRAME
from parallax.runner import Guard, NAMES
from parallax.worlds import fault
import hashlib


def run(tl, donor, arm, threshold=3, *, trace=False, factory=Navigator):
    agent = factory(arm, threshold)
    packet = bytes.fromhex(donor["packet"]) if arm[0] == "C" else bytes(4)
    agent.reset(packet)
    meter = Guard()
    w, prev = tl.reset(), None
    path, legal, truth = [], [], []
    checksum = hashlib.sha256()
    fires = hits = agree = unknown = longest = solved = correct = 0
    first = found = rejected = -1
    exposed = None
    trigger_agree = False
    before_trigger = None
    cause = "none"
    while not w.done:
        t = w.t
        obs, prev = tl.view(w, prev)
        before = agent.base.calls
        choice = agent.step(obs)
        p = agent.base
        info = p.log
        issued, proposal = choice.action, info["cmd"]
        # Apply the exact upstream proposal meter before the separately
        # charged intervention, including a probe even if superseded.
        meter.step(t, proposal, info, p.calls-before)
        if type(issued) is not int or issued not in range(4) or p.last != issued:
            raise ValueError("illegal or uncommitted command")
        patch = obs[:200]+obs[216:]
        if t == first+1 and first >= 0:
            exposed = patch != before_trigger
        pair = bool(info["active"] and info["local"] == info["donor"])
        if issued != proposal:
            if fires or not choice.state[9]:
                raise ValueError("override budget")
            fires, first, cause = 1, t, choice.reason
            trigger_agree, before_trigger = pair, patch
        agree += int(pair)
        unknown += int(info["raw"] is None)
        longest = max(longest, choice.state[8])
        if info["mask"] is not None:
            found = t if found < 0 else found
            solved += 1
            correct += int(info["mask"] == fault(tl.g, tl.regime, t))
        if info["reject"] and rejected < 0:
            rejected = t
        checksum.update(obs)
        checksum.update(bytes((issued,)))
        path.append(NAMES[issued])
        pos = w.pos
        w.step(issued)
        hits += int(pos == w.pos)
        if trace:
            legal.append(dict(obs=obs.hex(), proposal=proposal, action=issued, local=info["local"],
                              donor=info["donor"], shadow=info.get("fallback", proposal),
                              active=bool(info["active"]), revoked=bool(info["revoked"]),
                              mask=info["mask"], axes=info["axes"], probe=bool(info["probe"]),
                              state=choice.state.hex(), reason=choice.reason, calls=p.calls-before,
                              why=info["why"], pickup=int(FRAME.unpack(obs)[54])))
            visible = tl.door is not None and t == tl.door[0] and max(
                abs(pos[i] - tl.door[i+1]) for i in (0,1)) <= 2
            truth.append(dict(pos=list(map(int,pos)), next=list(map(int,w.pos)), blocked=pos==w.pos,
                              door_visible=bool(visible),
                              picked=int(w.got), collected=int(w.collected)))
    if meter.calls != p.calls or meter.probes != p.probes or not 1 <= w.t <= 60:
        raise ValueError("metering error")
    row = dict(win=int(w.success), steps=w.t, path="".join(path), pickups=w.collected,
               hits=hits, packet=packet.hex(), calls=meter.calls, peak_calls=meter.peak,
               probes=meter.probes, probe_ticks=meter.mask, agree=agree, unknown=unknown,
               longest=longest, first=first, cost=fires, reason=cause, consensus=trigger_agree,
               exposed=exposed, found=found, identified=solved, correct=correct,
               reject=rejected, trace=checksum.hexdigest(), status=p.status)
    return (row, legal, truth) if trace else row
