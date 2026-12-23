"""Model-free checks for the offline trace and the distribution boundaries."""
from copy import deepcopy
from struct import pack
import unittest

from bench.files import canonical, digest
from late import guard
from late.studio.audit import payload, verify_decisions
from late.verify import index, guard_inventory, GUARD, GUARD_SHA, normal


class Recording(unittest.TestCase):
    def test_guard_trace_and_rejection(self):
        state=guard.EMPTY
        tape,patches=[],[]
        previous=None
        for i,(bit,proposal) in enumerate(((1,1),(0,0),(1,3),(1,2),(0,0))):
            obs=pack("<55f",*(bit if k==6 else 0 for k in range(50)),
                     *(int(k==previous) for k in range(4)),int(i>0))
            d=guard.advance(state,obs,proposal,"full-return")
            state=d.state
            previous=d.action
            patches.append(obs[:200]+obs[216:])
            tape.append([d.action,proposal,proposal,None,None,0,0,0,0,state.hex(),d.reason])
        self.assertEqual(tape[-1][-1],"late")
        self.assertEqual(state[9],1)
        verify_decisions(tape,patches,"CL")
        for index,value in [(0,0),(1,1),(-1,"wait"),(-2,"00"*32)]:
            bad=deepcopy(tape)
            bad[-1][index]=value
            with self.assertRaises(ValueError):
                verify_decisions(bad,patches,"CL")

    def test_recording_scope(self):
        def render(data):
            raw=canonical(data)
            return (b'<script type="application/json" id="payload">'+raw+
                    b'</script>'+digest(raw).encode())
        doc=dict(schema="late-lab-1",rule="full-return",cases=[dict(id="a")],
                 start="a",results=[{},{}])
        raw=render(doc)
        self.assertEqual(payload(raw),doc)
        for bad in (raw+b'"runtime":{',raw.replace(b'full-return',b'core-return'),
                    render(dict(doc,cases=2*doc["cases"])),render(dict(doc,start="absent"))):
            with self.assertRaises(ValueError):
                payload(bad)


class Inventory(unittest.TestCase):
    def test_guard_inventory(self):
        guard_inventory({GUARD:GUARD_SHA})
        for wrong in ({},{GUARD:"0"*64},{GUARD:GUARD_SHA,"late/private.WASM":GUARD_SHA}):
            with self.assertRaises(ValueError):
                guard_inventory(wrong)

    def test_names(self):
        for name in ["late/../reports/a.json","/late/unexpected","late//bad",
                     "late/./a","C:/outside","late/name.","late/x ","late/a\\b"]:
            with self.assertRaises(ValueError):
                normal(name)
        def line(p):
            return (GUARD_SHA+"  "+p+"\n").encode()
        self.assertEqual(index(line(GUARD),True),{GUARD:GUARD_SHA})
        for wrong in (b"",line("bench/a.py"),line(GUARD)*2,line(GUARD)+line(GUARD.lower().replace("late","Late")),
                      line("late/SHA256SUMS"),line(GUARD)[1:]):
            with self.assertRaises(ValueError):
                index(wrong,True)
