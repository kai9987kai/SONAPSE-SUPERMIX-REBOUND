import unittest
from io import BytesIO
from zipfile import ZipFile

from bench.files import ROOT
from cycle.package import member
from cycle.verify import h, index, normal, PARENT, guard_inventory, GUARD, GUARD_SHA


class Release(unittest.TestCase):
    def test_parent_unchanged(self):
        raw=(ROOT/"SHA256SUMS").read_bytes()
        self.assertEqual(h(raw),PARENT)
        self.assertEqual(len(index(raw,False)),1163)

    def test_paths(self):
        for path in ("..","a/../b","a/./b","/root","C:/base","app:fork","bad\\name",
                     "cycle//a","cycle/a. ","","./bad","name\nother"):
            with self.assertRaises(ValueError,msg=path):
                normal(path)
        self.assertEqual(normal("cycle/X"),"cycle/x")

    def test_checksums(self):
        def make(name):
            return ("0"*64+"  "+name+"\n").encode()
        one=make("cycle/info")
        self.assertEqual(index(one,True),{"cycle/info":"0"*64})
        for bad in (b"",one+one,one+make("cycle/INFO"),make("../info"),make("cycle/SHA256SUMS"),
                    make("release/manifest.json"),one[1:]):
            with self.assertRaises(ValueError):
                index(bad,True)

    def test_only_named_standalone_wasm_allowed(self):
        guard_inventory({GUARD:h((ROOT/GUARD).read_bytes())})
        for bad in ({},{GUARD:"0"*64},{GUARD:GUARD_SHA,"cycle/second.WASM":GUARD_SHA}):
            with self.assertRaises(ValueError):
                guard_inventory(bad)

    def test_identical_zip(self):
        def build():
            f=BytesIO()
            with ZipFile(f,"w") as z:
                member(z,"cycle/note.md",b"one")
            return f.getvalue()
        buf=build()
        self.assertEqual(build(),buf)
        with ZipFile(BytesIO(buf)) as z:
            self.assertEqual(z.read("cycle/note.md"),b"one")
