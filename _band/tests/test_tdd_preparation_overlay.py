"""Community skill preparation never changes user-managed TDD files."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class PreparationTests(unittest.TestCase):
    def test_preparation_preserves_existing_tdd_views(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            views = [root / ".agents/skills/tdd/SKILL.md", root / ".cursor/skills/tdd/SKILL.md"]
            for view in views:
                view.parent.mkdir(parents=True)
                view.write_text("user-managed TDD guidance\n")
            for skip in ("0", "1"):
                result = subprocess.run(
                    ["bash", str(ROOT / "_band/skills/prepare-skills.sh")],
                    env={**os.environ, "BAND_RUNTIME": str(ROOT), "BAND_ROOT": str(root), "SKIP_INSTALL": skip},
                    text=True, capture_output=True,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("user-managed", result.stdout)
                for view in views:
                    self.assertEqual(view.read_text(), "user-managed TDD guidance\n")


if __name__ == "__main__":
    unittest.main()
