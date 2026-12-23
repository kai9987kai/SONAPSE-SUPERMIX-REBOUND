"""No evaluator imports. Call reset once, then step once per ordinary tick."""
from . import vendor  # noqa: F401
from .guard import EMPTY, Decision, advance
from parallax.paired import controller


class Navigator:
    def __init__(self, arm="C0", threshold=3):
        if arm not in {"C0","M0","C1","M1","C2"}:
            raise ValueError("unknown arm")
        if type(threshold) is not int or not 2 <= threshold <= 60:
            raise ValueError("invalid threshold")
        self.arm, self.threshold = arm, threshold
        self.base = controller("mapper" if arm[0] == "M" else "benefit", "mapper")

    def reset(self, packet):
        if type(packet) is not bytes or len(packet) != 4:
            raise ValueError("expected one four-byte message")
        self.base.reset(packet)
        self.state = EMPTY

    def step(self, obs):
        """Return telemetry to the caller. Never use any past telemetry as memory."""
        if type(obs) is not bytes or len(obs) != 220:
            raise ValueError("obs55 bytes required")
        p = self.base
        prev, repeats = p.last, p.repeats
        a = p.step(obs)
        if self.arm in ("M0","C0"):
            return Decision(EMPTY, a, "off")
        shadow = p.log.get("fallback", a)
        out = advance(self.state, obs, a, shadow, self.threshold, self.arm in ("M1","C2"))
        self.state = out.state
        if out.action != a:
            # Only these two fields commit current output. GRUs and evidence
            # already consumed the factual observation. Probes stay debited.
            p.last = out.action
            p.repeats = repeats + 1 if prev == p.last else 1
        return out
