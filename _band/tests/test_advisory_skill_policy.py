import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "_band/scripts"))
import distribution


class AdvisorySkillPolicyTests(unittest.TestCase):
    def test_prepare_never_resolves_or_installs(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with patch.object(distribution, "approve_sources", side_effect=AssertionError("fetch")), \
                 patch.object(distribution, "install_skills_cli", side_effect=AssertionError("install")):
                self.assertEqual(distribution.prepare(root, root / "missing", root / "missing"), 0)
            self.assertEqual(list(root.iterdir()), [])

    def test_prepare_entry_point_does_not_fetch_or_modify(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            marker = root / "preserve"
            marker.write_text("user data")
            result = subprocess.run(
                ["bash", str(ROOT / "_band/skills/prepare-skills.sh")],
                env={"PATH": "/usr/bin:/bin", "BAND_ROOT": str(root), "BAND_RUNTIME": str(ROOT)},
                text=True, capture_output=True, check=True,
            )
            self.assertIn("user-managed", result.stdout)
            self.assertEqual(marker.read_text(), "user data")
            self.assertEqual([p.name for p in root.iterdir()], ["preserve"])

    def test_tracker_pin_validation_remains_available(self):
        pins = distribution.read_pins(ROOT / "_band/skills/dependency-pins.json")
        self.assertEqual(pins["packages"]["mcp-atlassian"]["version"], "0.24.6")

    def test_checkout_trust_compatibility_requires_no_input(self):
        result = subprocess.run(
            [str(ROOT / "karband"), "trust"], cwd=ROOT,
            text=True, capture_output=True, stdin=subprocess.DEVNULL,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("no longer required", result.stdout)

    def test_orchestrator_uses_active_model(self):
        spec = importlib.util.spec_from_file_location("orchestrator_handoff", ROOT / "_band/scripts/orchestrator-handoff.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(module.preflight("any-workstream")["source"], "active-session")


if __name__ == "__main__":
    unittest.main()
