import tempfile
import unittest
from pathlib import Path

from bench.files import sha
from cycle.common import REPORT
from cycle.recheck import check


class Recount(unittest.TestCase):
    def test_cold_parallel_and_warm_single(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            check("smoke",root,2)
            name="smoke-independent.json"
            self.assertEqual(sha(root/name),sha(REPORT/name))
            batches=list((root/"physics").rglob("*.json.gz"))
            self.assertEqual(len(batches),1)
            check("smoke",root,1)
            batches[0].write_bytes(b"damaged cache")
            with self.assertRaises(OSError):
                check("smoke",root,2)

    def test_wrong_receipt_or_output_directory(self):
        with self.assertRaises(ValueError):
            check("smoke",REPORT,2)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            old=root/"smoke-independent.json"
            old.write_text("unrelated")
            with self.assertRaises(ValueError):
                check("smoke",root)
            self.assertEqual(old.read_text(),"unrelated")
