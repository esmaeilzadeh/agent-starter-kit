"""Safe migration of persistent legacy authority refs."""
from __future__ import annotations

from pathlib import Path
import subprocess
import tempfile
import unittest
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from ref_namespace import RefNamespaceError, migrate_refs


class RefNamespaceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.invalid"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=self.root, check=True)
        (self.root / "file").write_text("one")
        subprocess.run(["git", "add", "file"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "one"], cwd=self.root, check=True)
        self.one = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=self.root, text=True).strip()

    def tearDown(self):
        self.temp.cleanup()

    def ref(self, name):
        return subprocess.run(["git", "rev-parse", "--verify", name], cwd=self.root,
                              capture_output=True, text=True).stdout.strip() or None

    def test_migrates_and_is_idempotent(self):
        subprocess.run(["git", "update-ref", "refs/ask/references/alpha", self.one], cwd=self.root, check=True)
        self.assertEqual(migrate_refs(self.root), [("refs/ask/references/alpha", "refs/band/references/alpha")])
        self.assertEqual(self.ref("refs/band/references/alpha"), self.one)
        self.assertIsNone(self.ref("refs/ask/references/alpha"))
        self.assertEqual(migrate_refs(self.root), [])

    def test_divergent_collision_preserves_both_refs(self):
        (self.root / "file").write_text("two")
        subprocess.run(["git", "commit", "-qam", "two"], cwd=self.root, check=True)
        two = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=self.root, text=True).strip()
        subprocess.run(["git", "update-ref", "refs/ask/references/alpha", self.one], cwd=self.root, check=True)
        subprocess.run(["git", "update-ref", "refs/band/references/alpha", two], cwd=self.root, check=True)
        with self.assertRaisesRegex(RefNamespaceError, "collision"):
            migrate_refs(self.root)
        self.assertEqual(self.ref("refs/ask/references/alpha"), self.one)
        self.assertEqual(self.ref("refs/band/references/alpha"), two)

    def test_symbolic_destination_preserves_both_refs(self):
        legacy = "refs/ask/references/alpha"
        target = "refs/band/references/alpha"
        subprocess.run(["git", "update-ref", legacy, self.one], cwd=self.root, check=True)
        subprocess.run(["git", "symbolic-ref", target, legacy], cwd=self.root, check=True)
        with self.assertRaisesRegex(RefNamespaceError, "symbolic"):
            migrate_refs(self.root)
        self.assertEqual(self.ref(legacy), self.one)
        self.assertEqual(self.ref(target), self.one)
        self.assertEqual(subprocess.check_output(["git", "symbolic-ref", target],
                                                  cwd=self.root, text=True).strip(), legacy)

    def test_rejects_unknown_legacy_namespace(self):
        subprocess.run(["git", "update-ref", "refs/ask/unexpected/alpha", self.one], cwd=self.root, check=True)
        with self.assertRaisesRegex(RefNamespaceError, "unsupported"):
            migrate_refs(self.root)
        self.assertEqual(self.ref("refs/ask/unexpected/alpha"), self.one)


if __name__ == "__main__":
    unittest.main()
