"""Use the original smoke receipts, never a scored mission, to test the lab."""
import json
import unittest
from copy import deepcopy

from bench.files import canonical, digest
from bench.shards import records
from cycle.boards import restore
from cycle.common import REPORT, load
from cycle.studio.audit import payload, verify_case
from cycle.studio.build import capture


class RecordedLab(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g=load("smoke")[26]
        cls.item=list(records(REPORT/"runs"/"smoke"))[26]
        cls.display=json.loads(canonical(capture(cls.g,cls.item["donor"],"structured",
                    restore(cls.g),"Smoke","First matching run","MX",cls.item["results"]["structured"])))

    def test_tapes(self):
        verify_case(self.display,self.g,self.item,{})
        self.assertEqual(len(self.display["arms"]),9)
        self.assertEqual(self.item["results"]["structured"]["MX"]["cost"],1)

    def test_changed_visible_evidence(self):
        for field in ("packet","start","walls","seed"):
            with self.assertRaises(ValueError):
                verify_case(dict(self.display,**{field:None}),self.g,self.item,{})
        for field in (0,5,6):
            altered=deepcopy(self.display)
            altered["arms"]["MX"]["tape"][0][field]^=1
            with self.assertRaises(ValueError):
                verify_case(altered,self.g,self.item,{})

    def test_edited_header_and_duplicates(self):
        def assemble(rows):
            data=canonical(dict(schema="cycle-lab-1",cases=rows,results=[{},{}]))
            return b'<script type="application/json" id="payload">'+data+b"</script>"+digest(data).encode()
        html=assemble([self.display])
        self.assertEqual(payload(html)["cases"],[self.display])
        for bad in (html.replace(b"Smoke",b"smoke"),assemble([self.display,self.display]),
                    html+b'"runtime":{"binary":"abc"}'):
            with self.assertRaises(ValueError):
                payload(bad)
