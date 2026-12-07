import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


class StarterTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "fiction"
        self.root.mkdir()
        (self.root / "card.txt").write_bytes(b"proof A")
        self.manifest = self.root.parent / "manifest.json"
        result = self.call("make", self.root)
        self.assertEqual(result.returncode, 0)
        self.manifest.write_text(result.stdout, encoding="utf-8")

    def call(self, *args):
        return subprocess.run([sys.executable, str(HERE / "handoff_check.py"), *map(str, args)],
                              text=True, capture_output=True)

    def check(self):
        return self.call("check", self.root, self.manifest)

    def test_pass(self):
        self.assertEqual(self.check().returncode, 0)

    def test_same_size_change(self):
        (self.root / "card.txt").write_bytes(b"proof B")
        result = self.check()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["changed"], ["card.txt"])

    def test_missing_and_added(self):
        (self.root / "card.txt").rename(self.root / "slip.txt")
        report = json.loads(self.check().stdout)
        self.assertEqual(report["missing"], ["card.txt"])
        self.assertEqual(report["added"], ["slip.txt"])

    def test_bad_manifest(self):
        self.manifest.write_text("[]", encoding="utf-8")
        self.assertEqual(self.check().returncode, 2)

    def test_link(self):
        (self.root / "alias.txt").symlink_to(self.root / "card.txt")
        self.assertEqual(self.check().returncode, 2)

    def test_shipped_example(self):
        result = self.call("check", HERE / "example", HERE / "example-manifest.json")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["checked"], 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
