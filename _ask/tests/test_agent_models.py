"""Project-scoped model consent, isolation, and generated decision contracts."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[2]
STAGES = (
    "00-explore", "01-grill", "02-spec", "03-spec-challenge", "04-spec-change",
    "05-plan", "06-implement", "07-review", "08-refactor", "09-verify", "10-accept",
)
MODELS = {
    "00-explore": "gpt-6-luna",
    "01-grill": "gpt-6.1-sol",
    "02-spec": "gpt-6.1-sol",
    "03-spec-challenge": "gpt-6.1-sol",
    "04-spec-change": "gpt-6-luna",
    "05-plan": "gpt-6.1-sol",
    "06-implement": "gpt-6-luna",
    "07-review": "gpt-6.1-sol",
    "08-refactor": "gpt-6-luna",
    "09-verify": "gpt-6-luna",
    "10-accept": "gpt-6.1-sol",
}


class AgentModelTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="ask-agent-models-")
        self.addCleanup(self.temp.cleanup)
        self.temp_root = Path(self.temp.name)
        self.root = self.temp_root / "project-a"
        self._seed_project(self.root)
        self.adapter = self.temp_root / "native-capability-adapter.py"
        self.write_adapter()

    def _seed_project(self, root: Path):
        root.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / "ask", root / "ask")
        for source, target in (
            (ROOT / "_ask/scripts", root / "_ask/scripts"),
            (ROOT / "_ask/bindings", root / "_ask/bindings"),
            (ROOT / ".agents/ask", root / ".agents/ask"),
        ):
            shutil.copytree(source, target, ignore=shutil.ignore_patterns("__pycache__"))
        local_models = root / ".agents/ask.local/bindings/models.yaml"
        local_models.parent.mkdir(parents=True)
        local_models.write_text("risk: HIGH\nclient_setting: preserve-this\n", encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(root)], check=True)

    def write_adapter(self, *, catalog=None, identity=None):
        if catalog is None:
            catalog = {
                "authenticated": True,
                "access_verified": True,
                "session_id": "fixture-current-session",
                "source": "native-tool-metadata",
                "models": ["gpt-6.1-sol", "gpt-6-luna", "gpt-6-astra"],
                "efforts": {
                    "gpt-6.1-sol": ["high"],
                    "gpt-6-luna": ["high"],
                    "gpt-6-astra": ["medium", "high"],
                },
                "order": ["gpt-6-luna", "gpt-6.1-sol", "gpt-6-astra"],
            }
        if identity is None:
            identity = {"supported": False, "switch_supported": False,
                        "session_id": "fixture-current-session", "source": "native-tool-metadata"}
        payload = json.dumps({"catalog": catalog, "identity": identity})
        self.adapter.write_text(
            "import json, sys\n"
            f"records = json.loads({payload!r})\n"
            "request = json.load(sys.stdin)\n"
            "print(json.dumps(records[request['action']]))\n",
            encoding="utf-8",
        )

    def env(self, root=None, **extra):
        env = {key: value for key, value in os.environ.items()
               if not key.startswith(("ASK_MODEL_", "ASK_EFFORT_"))
               and key not in {"ASK_ROOT", "ASK_RUNTIME", "ASKIT_TRANSACTION_ACTIVE"}}
        active_root = root or self.root
        env.update(ASK_ROOT=str(active_root), ASK_MODEL_RUNTIME_ADAPTER=f"{sys.executable} {self.adapter}",
                   PYTHONDONTWRITEBYTECODE="1")
        env.update(extra)
        return env

    def ask(self, *args, root=None, input=None, env=None):
        active_root = root or self.root
        return subprocess.run([str(active_root / "ask"), *args], cwd=active_root,
                              env=self.env(active_root, **(env or {})), input=input,
                              text=True, capture_output=True)

    def project_show(self, runtime="codex", root=None):
        return self.ask("model", "decision", "show", "--project", "--runtime", runtime, root=root)

    def selection_payload(self, *, submission="confirm", overrides=None):
        if overrides is None:
            overrides = {
                stage: {"model": model, "reasoning_effort": "high"}
                for stage, model in MODELS.items()
            }
        return {
            "runtime": "codex",
            "submission": submission,
            "implementation_policy": "exact",
            "overrides": overrides,
        }

    def project_submit(self, payload=None, *, root=None, runtime="codex", env=None):
        return self.ask("model", "decision", "submit", "--project", "--runtime", runtime,
                        root=root, input=json.dumps(payload or self.selection_payload()), env=env)

    def parse_plan(self, result):
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
        return json.loads(result.stdout)

    def assert_proposal(self, plan):
        self.assertEqual(plan["runtime"], "codex")
        self.assertFalse(plan["confirmed"])
        self.assertFalse(plan["policy_confirmed"])
        self.assertEqual(plan["implementation_policy"], "exact")
        self.assertEqual({stage: plan["selections"][stage]["model"] for stage in STAGES}, MODELS)
        self.assertEqual({plan["selections"][stage]["reasoning_effort"] for stage in STAGES}, {"high"})

    def project_models_path(self, root=None):
        return (root or self.root) / ".agents/ask.local/bindings/models.yaml"

    def test_unconfirmed_codex_proposal_has_exact_high_matrix(self):
        path = self.project_models_path()
        before = path.read_bytes()
        shown = self.project_show()
        self.assertEqual(shown.returncode, 0, shown.stderr or shown.stdout)
        plan = json.loads(shown.stdout)
        self.assert_proposal(plan)
        self.assertEqual(path.read_bytes(), before)
        record = yaml.safe_load(path.read_text(encoding="utf-8"))
        self.assertNotIn("model_plans", record)
        self.assertEqual(record["client_setting"], "preserve-this")

    def test_project_submission_reused_only_in_own_repository_and_runtime(self):
        proposed = self.project_show()
        self.assertEqual(proposed.returncode, 0, proposed.stderr or proposed.stdout)
        self.assert_proposal(json.loads(proposed.stdout))
        saved = self.project_submit()
        self.assertEqual(saved.returncode, 0, saved.stderr or saved.stdout)
        record = yaml.safe_load(self.project_models_path().read_text(encoding="utf-8"))
        plan_record = record["model_plans"]["codex"]
        self.assertEqual(plan_record["status"], "confirmed")
        self.assertEqual(plan_record["implementation_policy"], "exact")
        self.assertEqual(record["client_setting"], "preserve-this")

        work_id = "future-work"
        (self.root / "work" / work_id).mkdir(parents=True)
        work_plan = self.ask("model", "decision", "show", "--work-id", work_id,
                             "--runtime", "codex")
        self.assertEqual(work_plan.returncode, 0, work_plan.stderr or work_plan.stdout)
        inherited = json.loads(work_plan.stdout)
        self.assertTrue(inherited["confirmed"])
        self.assertEqual(inherited["implementation_policy"], "exact")
        self.assertEqual({stage: inherited["selections"][stage]["model"] for stage in STAGES}, MODELS)
        for stage, model in (("01-grill", "gpt-6.1-sol"), ("06-implement", "gpt-6-luna"),
                             ("07-review", "gpt-6.1-sol")):
            resolved = self.ask("model", "decision", "resolve", "--work-id", work_id,
                                "--runtime", "codex", "--stage", stage)
            self.assertEqual(resolved.returncode, 0, resolved.stderr or resolved.stdout)
            self.assertEqual(resolved.stdout.strip(), model)
        implementor = self.ask("model", "decision", "resolve-implementor", "--work-id", work_id,
                               "--runtime", "codex")
        self.assertEqual(implementor.returncode, 0, implementor.stderr or implementor.stdout)
        self.assertEqual(implementor.stdout.strip(), "gpt-6-luna")

        other_runtime = self.project_show("cursor")
        self.assertEqual(other_runtime.returncode, 0, other_runtime.stderr or other_runtime.stdout)
        self.assertFalse(json.loads(other_runtime.stdout)["confirmed"])
        project_b = self.temp_root / "project-b"
        self._seed_project(project_b)
        unconfirmed_b = self.project_show(root=project_b)
        self.assertEqual(unconfirmed_b.returncode, 0, unconfirmed_b.stderr or unconfirmed_b.stdout)
        self.assertFalse(json.loads(unconfirmed_b.stdout)["confirmed"])

        fresh = self.temp_root / "fresh-install"
        self._seed_project(fresh)
        copied = subprocess.run(
            ["bash", str(fresh / "_ask/scripts/copy-project-config.sh"), str(fresh),
             str(self.root / "_ask/skills/manifest.yaml"), str(self.root)],
            cwd=fresh, env=self.env(fresh), text=True, capture_output=True,
        )
        self.assertEqual(copied.returncode, 0, copied.stderr or copied.stdout)
        fresh_record = yaml.safe_load(self.project_models_path(fresh).read_text(encoding="utf-8"))
        self.assertNotIn("model_plans", fresh_record)

    def test_workstream_and_legacy_exact_choices_override_project_inheritance(self):
        submitted = self.project_submit()
        self.assertEqual(submitted.returncode, 0, submitted.stderr or submitted.stdout)
        work = self.root / "work/existing"
        work.mkdir(parents=True)
        work_path = work / "models.yaml"
        work_path.write_text(
            "runtime: codex\nrisk: HIGH\nmodel_plan:\n  status: confirmed\n  runtime: codex\n"
            "  implementation_policy: exact\n  selections:\n    06-implement:\n"
            "      model: gpt-6-astra\n      reasoning_effort: medium\n"
            "codex:\n  06-implement: gpt-6-astra\n",
            encoding="utf-8",
        )
        before_confirmed = work_path.read_bytes()
        changed = self.project_submit(self.selection_payload(
            submission="change",
            overrides={**{stage: {"model": model, "reasoning_effort": "high"}
                       for stage, model in MODELS.items()},
                       "07-review": {"model": "gpt-6-astra", "reasoning_effort": "medium"}},
        ))
        self.assertEqual(changed.returncode, 0, changed.stderr or changed.stdout)
        resolved = self.ask("model", "decision", "resolve-implementor", "--work-id", "existing",
                            "--runtime", "codex")
        self.assertEqual(resolved.returncode, 0, resolved.stderr or resolved.stdout)
        self.assertEqual(resolved.stdout.strip(), "gpt-6-astra")
        self.assertEqual(work_path.read_bytes(), before_confirmed)

        legacy = self.root / "work/legacy"
        legacy.mkdir()
        legacy_path = legacy / "models.yaml"
        legacy_bytes = b"runtime: codex\nrisk: HIGH\ncodex:\n  06-implement: legacy-exact-model\n"
        legacy_path.write_bytes(legacy_bytes)
        legacy_result = self.ask("model", "decision", "resolve-implementor", "--work-id", "legacy",
                                 "--runtime", "codex")
        self.assertEqual(legacy_result.returncode, 0, legacy_result.stderr or legacy_result.stdout)
        self.assertEqual(legacy_result.stdout.strip(), "legacy-exact-model")
        self.assertEqual(legacy_path.read_bytes(), legacy_bytes)

        native = self.root / "work/native-runtime"
        native.mkdir()
        native_path = native / "models.yaml"
        native_bytes = b"runtime: cursor\nrisk: LOW\ncursor:\n  06-implement: cursor-native-agent\n"
        native_path.write_bytes(native_bytes)
        native_result = self.ask("model", "decision", "resolve-implementor", "--work-id", "native-runtime",
                                 "--runtime", "cursor")
        self.assertEqual(native_result.returncode, 0, native_result.stderr or native_result.stdout)
        self.assertEqual(native_result.stdout.strip(), "cursor-native-agent")
        self.assertEqual(native_path.read_bytes(), native_bytes)

    def test_invalid_or_unavailable_project_submission_preserves_consent(self):
        initial = self.project_submit()
        self.assertEqual(initial.returncode, 0, initial.stderr or initial.stdout)
        path = self.project_models_path()
        before = path.read_bytes()
        invalid_cases = (
            (dict(self.selection_payload(), submission="invalid"), {}, "submission"),
            (self.selection_payload(overrides={"unknown-stage": "gpt-6-luna"}), {}, "stage"),
            (self.selection_payload(overrides={"06-implement": {"model": "gpt-99-luna", "reasoning_effort": "high"}}), {}, "model"),
            (self.selection_payload(), {"ASK_MODEL_RUNTIME_ADAPTER": f"{sys.executable} {self.adapter}"}, "effort"),
        )
        for payload, env, diagnostic in invalid_cases:
            if diagnostic == "effort":
                self.write_adapter(catalog={"authenticated": True, "access_verified": True,
                                             "models": list(MODELS.values()), "efforts": {}})
            result = self.project_submit(payload, env=env)
            self.assertNotEqual(result.returncode, 0, diagnostic)
            self.assertIn(diagnostic, (result.stderr + result.stdout).lower(), diagnostic)
            self.assertEqual(path.read_bytes(), before, diagnostic)
            self.write_adapter()

        outside = self.temp_root / "outside-models.yaml"
        outside.write_bytes(before)
        path.unlink()
        path.symlink_to(outside)
        blocked = self.project_submit(self.selection_payload(submission="change"))
        self.assertNotEqual(blocked.returncode, 0)
        self.assertEqual(outside.read_bytes(), before)
        path.unlink()
        path.write_bytes(before)

        bindings = path.parent
        real_bindings = bindings.with_name("bindings-real")
        bindings.rename(real_bindings)
        outside_dir = self.temp_root / "outside-bindings"
        outside_dir.mkdir()
        outside_path = outside_dir / "models.yaml"
        outside_path.write_bytes(before)
        bindings.symlink_to(outside_dir, target_is_directory=True)
        blocked_ancestor = self.project_submit(self.selection_payload(submission="change"))
        self.assertNotEqual(blocked_ancestor.returncode, 0)
        self.assertEqual(outside_path.read_bytes(), before)

    def test_challenge_exception_and_grill_reuse_contract_preserve_default(self):
        sync = self.ask("sync")
        self.assertEqual(sync.returncode, 0, sync.stderr + sync.stdout)
        grill = (self.root / ".agents/ask/stages/01-grill.md").read_text(encoding="utf-8")
        challenge = (self.root / ".agents/ask/stages/03-spec-challenge.md").read_text(encoding="utf-8")
        for text, phrases in (
            (grill, ("project", "submitted", "availability", "intent approval", "Accept")),
            (challenge, ("Sol high", "Astra", "medium", "reason", "actual identity", "artifact")),
        ):
            lower = text.lower()
            for phrase in phrases:
                self.assertIn(phrase.lower(), lower, phrase)
        for path in (
            ".agents/skills/kit-01-grill/SKILL.md", ".agents/skills/kit-03-spec-challenge/SKILL.md",
            ".cursor/commands/01-grill.md", ".cursor/commands/03-spec-challenge.md",
        ):
            projected = (self.root / path).read_text(encoding="utf-8")
            self.assertIn("model", projected.lower(), path)

        saved = self.project_submit()
        self.assertEqual(saved.returncode, 0, saved.stderr or saved.stdout)
        models_path = self.project_models_path()
        before = models_path.read_bytes()
        default = self.ask("model", "decision", "resolve", "--work-id", "new-challenge",
                           "--runtime", "codex", "--stage", "03-spec-challenge")
        self.assertEqual(default.returncode, 0, default.stderr or default.stdout)
        self.assertEqual(default.stdout.strip(), "gpt-6.1-sol")
        artifact = self.root / "work/new-challenge/spec-challenge.md"
        artifact.parent.mkdir(parents=True)
        artifact.write_text("exception: gpt-6-astra\neffort: medium\nreason: independent adversarial angle\nactual identity: gpt-6-astra medium\n")
        repeated = self.ask("model", "decision", "resolve", "--work-id", "new-challenge",
                            "--runtime", "codex", "--stage", "03-spec-challenge")
        self.assertEqual(repeated.returncode, 0, repeated.stderr or repeated.stdout)
        self.assertEqual(repeated.stdout.strip(), "gpt-6.1-sol")
        self.assertEqual(models_path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
