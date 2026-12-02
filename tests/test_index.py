import copy
import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_index as c

class IndexTests(unittest.TestCase):
    def setUp(self):
        self.index = c.parse(c.load(c.ROOT / "index/sources.json"))
        self.snapshots = {k: json.dumps({"schemaVersion":1,"candidates":[{"id":"fixture","version":"1.0.0","status":"candidate"}]}).encode() for k in ("themes","plugins")}
        for source in self.index["sources"]:
            source["gitBlob"] = c.git_blob(self.snapshots[source["kind"]])
    def test_published_index_structure(self):
        self.assertEqual(len(c.lint(c.parse(c.load(c.ROOT / "index/sources.json")))),2)
    def test_candidates_never_installable(self):
        r=c.summarize(self.index,self.snapshots)
        self.assertEqual(r["candidateCounts"],{"themes":1,"plugins":1})
        self.assertEqual(r["installable"],0)
        self.assertEqual(r["approved"],0)
    def test_changed_bytes(self):
        self.snapshots["themes"]+=b" "
        with self.assertRaisesRegex(ValueError,"identity mismatch"): c.summarize(self.index,self.snapshots)
    def test_untrusted_location(self):
        self.index["sources"][0]["repository"]="other/themes"
        with self.assertRaises(ValueError): c.lint(self.index)
    def test_mutable_revision(self):
        self.index["sources"][0]["revision"]="main"
        with self.assertRaises(ValueError): c.lint(self.index)
    def test_duplicate_source(self):
        self.index["sources"][1]=copy.deepcopy(self.index["sources"][0])
        with self.assertRaises(ValueError): c.lint(self.index)
    def test_no_publication_mode(self):
        self.index["mode"]="published"
        with self.assertRaises(ValueError): c.lint(self.index)
    def test_reject_promoted_candidate(self):
        raw=b'{"schemaVersion":1,"candidates":[{"id":"fixture","version":"1.0.0","status":"approved"}]}'
        self.snapshots["themes"]=raw
        self.index["sources"][0]["gitBlob"]=c.git_blob(raw)
        with self.assertRaisesRegex(ValueError,"unapproved"): c.summarize(self.index,self.snapshots)
    def test_duplicate_json(self):
        with self.assertRaises(ValueError): c.parse(b'{"mode":1,"mode":2}')

if __name__ == "__main__": unittest.main()
