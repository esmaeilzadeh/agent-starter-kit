"""Public generator journeys in isolated consumers; never mutate this checkout."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "_band/scripts/sync-runtime-agents.py"


class CodexEffortTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="band-codex-effort-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / ".agents/band/bindings", self.root / ".agents/band/bindings")
        (self.root / ".agents/band/stages").mkdir()
        (self.root / "_band/bindings").mkdir(parents=True)
        (self.root / "work/example").mkdir(parents=True)

    def generate(self, **extra):
        env = {key: value for key, value in os.environ.items()
               if not key.startswith(("BAND_",))}
        env.update(BAND_ROOT=str(self.root), **extra)
        return subprocess.run(["python3", str(SCRIPT)], env=env, text=True,
                              capture_output=True, check=False)

    def agent(self, stage):
        return (self.root / f".codex/agents/band-{stage}.toml").read_text()

    def test_default_journey(self):
        result = self.generate()
        self.assertEqual(result.returncode, 0, result.stderr)
        agents = list((self.root / ".codex/agents").glob("*.toml"))
        self.assertEqual(len(agents), 11)
        expected = {
            "00-explore": ("gpt-6.1-sol", "medium"),
            "01-grill": ("gpt-6.1-sol", "medium"),
            "02-spec": ("gpt-6.1-sol", "medium"),
            "03-spec-challenge": ("gpt-6-astra", "high"),
            "04-spec-change": ("gpt-6.1-sol", "medium"),
            "05-plan": ("gpt-6-luna", "medium"),
            "06-implement": ("gpt-6-luna", "medium"),
            "07-review": ("gpt-6-luna", "medium"),
            "08-refactor": ("gpt-6-luna", "medium"),
            "09-verify": ("gpt-6-luna", "low"),
            "10-accept": ("gpt-6.1-sol", "medium"),
        }
        for stage, (model, effort) in expected.items():
            self.assertIn(f'model = "{model}"', self.agent(stage), stage)
            self.assertIn(f'model_reasoning_effort = "{effort}"', self.agent(stage), stage)
        for runtime in (".cursor", ".claude", ".opencode"):
            outputs = list((self.root / runtime / "agents").glob("*.md"))
            self.assertEqual(len(outputs), 11)
            self.assertTrue(all("reasoning_effort" not in path.read_text() for path in outputs))

    def test_high_risk_review(self):
        for risk in ("HIGH", "CRITICAL"):
            (self.root / "work/example/models.yaml").write_text(f"risk: {risk}\n")
            result = self.generate(BAND_WORK_ID="example")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('model = "gpt-6-astra"', self.agent("07-review"), risk)
            self.assertIn('model_reasoning_effort = "high"', self.agent("07-review"), risk)
            self.assertIn('model_reasoning_effort = "medium"', self.agent("06-implement"))

    def test_effort_precedence(self):
        (self.root / "_band/bindings/models.yaml").write_text(
            "reasoning_effort:\n  codex:\n    06-implement: low\n")
        work = self.root / "work/example/models.yaml"
        work.write_text("codex:\n  06-implement: gpt-6.1-sol\n"
                        "reasoning_effort:\n  codex:\n    06-implement: high\n")
        result = self.generate(BAND_WORK_ID="example", BAND_EFFORT_06_IMPLEMENT="medium",
                               BAND_EFFORT_06_IMPLEMENT_CODEX="low")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('model_reasoning_effort = "low"', self.agent("06-implement"))
        result = self.generate(BAND_WORK_ID="example", BAND_EFFORT_06_IMPLEMENT="medium")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('model_reasoning_effort = "medium"', self.agent("06-implement"))
        result = self.generate(BAND_WORK_ID="example")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('model_reasoning_effort = "high"', self.agent("06-implement"))
        self.assertIn('model = "gpt-6.1-sol"', self.agent("06-implement"))
        result = self.generate()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('model_reasoning_effort = "low"', self.agent("06-implement"))

    def test_inherit_and_unknown_model(self):
        result = self.generate()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('model_reasoning_effort = "medium"', self.agent("06-implement"))
        result = self.generate(BAND_EFFORT_06_IMPLEMENT="inherit",
                               BAND_MODEL_09_VERIFY_CODEX="future-model")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("model_reasoning_effort", self.agent("06-implement"))
        self.assertIn('model = "future-model"', self.agent("09-verify"))
        self.assertNotIn("model_reasoning_effort", self.agent("09-verify"))

    def test_invalid_effort_preserves_outputs(self):
        result = self.generate()
        self.assertEqual(result.returncode, 0, result.stderr)
        outputs = {path: path.read_bytes() for runtime in (".cursor", ".claude", ".codex", ".opencode")
                   for path in (self.root / runtime / "agents").iterdir()}
        result = self.generate(BAND_EFFORT_09_VERIFY_CODEX="unlimited",
                               BAND_MODEL_06_IMPLEMENT_CODEX="different-model")
        self.assertNotEqual(result.returncode, 0, "Invalid effort must reject generation")
        self.assertIn("invalid reasoning effort", result.stderr)
        self.assertEqual(outputs, {path: path.read_bytes() for path in outputs})


if __name__ == "__main__":
    unittest.main()
