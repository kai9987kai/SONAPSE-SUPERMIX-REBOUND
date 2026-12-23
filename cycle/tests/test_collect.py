from contextlib import redirect_stdout
import gzip
from io import StringIO
from pathlib import Path
import tempfile
import unittest

from bench.files import canonical, digest, read, save, sha
from cycle.collect import merge


class Collection(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.a,self.b,self.out=[Path(self.temp.name)/k for k in ("a","b","out")]
        self.cfg=dict(name="test",groups=4,shards=2,width=2)
        for i,part in enumerate((self.a,self.b)):
            save(part/"plan.json",self.cfg)
            raw=b"".join(canonical(dict(id=j))+b"\n" for j in range(2*i,2*i+2))
            data=save(part/f"{i:05d}.jsonl.gz",gzip.compress(raw,mtime=0))
            save(part/f"{i:05d}.ok",dict(index=i,plan=digest(canonical(self.cfg)),
                 range=[i*2,i*2+2],logical=digest(raw),sha256=sha(data)))

    def test_resume_and_seal(self):
        save(self.out/"plan.json",self.cfg)
        save(self.out/"00000.jsonl.gz",(self.a/"00000.jsonl.gz").read_bytes())
        with redirect_stdout(StringIO()):
            first=merge(self.cfg,[self.b,self.a],self.out)
            self.assertEqual(first,merge(self.cfg,[self.a,self.b],self.out))
        self.assertEqual(read(self.out/"seal.json")["markers"],
                         [sha(self.a/"00000.ok"),sha(self.b/"00001.ok")])

    def test_no_partial_or_duplicates(self):
        for parts in ([self.a],[self.a,self.a,self.b],[self.b,self.b]):
            with self.assertRaises(ValueError):
                merge(self.cfg,parts,self.out)
        self.assertFalse(self.out.exists())

    def test_corruption(self):
        save(self.a/"invalid-1.json",dict(error=True))
        with self.assertRaises(ValueError):
            merge(self.cfg,[self.a,self.b],self.out)
        self.assertFalse(self.out.exists())

    def test_do_not_repair_altered_destination(self):
        damaged=save(self.out/"00001.ok",b"damaged")
        with self.assertRaises(ValueError):
            merge(self.cfg,[self.a,self.b],self.out)
        self.assertFalse((self.out/"seal.json").exists())
        self.assertEqual(damaged.read_bytes(),b"damaged")
