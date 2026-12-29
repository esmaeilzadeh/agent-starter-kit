import importlib.util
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

    def test_tracker_pin_validation_remains_available(self):
        pins = distribution.read_pins(ROOT / "_band/skills/dependency-pins.json")
        self.assertEqual(pins["packages"]["mcp-atlassian"]["version"], "0.24.6")

    def test_orchestrator_uses_active_model(self):
        spec = importlib.util.spec_from_file_location("orchestrator_handoff", ROOT / "_band/scripts/orchestrator-handoff.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(module.preflight("any-workstream")["source"], "active-session")


if __name__ == "__main__":
    unittest.main()
