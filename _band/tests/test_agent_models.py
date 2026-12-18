"""Project-scoped model consent, isolation, and generated decision contracts."""
from __future__ import annotations

import json
import importlib.util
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
        shutil.copy2(ROOT / "band", root / "band")
        for source, target in (
            (ROOT / "_band/scripts", root / "_band/scripts"),
            (ROOT / "_band/bindings", root / "_band/bindings"),
            (ROOT / ".agents/band", root / ".agents/band"),
        ):
            shutil.copytree(source, target, ignore=shutil.ignore_patterns("__pycache__"))
        local_models = root / ".agents/band.local/bindings/models.yaml"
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
               if not key.startswith(("BAND_MODEL_", "BAND_EFFORT_"))
               and key not in {"BAND_ROOT", "BAND_RUNTIME", "KARBAND_TRANSACTION_ACTIVE"}}
        active_root = root or self.root
        env.update(BAND_ROOT=str(active_root), BAND_MODEL_RUNTIME_ADAPTER=f"{sys.executable} {self.adapter}",
                   PYTHONDONTWRITEBYTECODE="1")
        env.update(extra)
        return env

    def ask(self, *args, root=None, input=None, env=None):
        active_root = root or self.root
        return subprocess.run([str(active_root / "band"), *args], cwd=active_root,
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
                        root=root, input=payload if isinstance(payload, str)
                        else json.dumps(payload or self.selection_payload()), env=env)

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
        return (root or self.root) / ".agents/band.local/bindings/models.yaml"

    def decision_api(self, root=None):
        active_root = root or self.root
        script = active_root / "_band/scripts/model-decisions.py"
        spec = importlib.util.spec_from_file_location("agent_models_candidate_api", script)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.ROOT = active_root
        return module

    def test_unconfirmed_codex_proposal_has_exact_high_matrix(self):
        path = self.project_models_path()
        before = path.read_bytes()
        api = self.decision_api()
        project_show = getattr(api, "show_project", None)
        self.assertTrue(callable(project_show), "project proposal API must be exposed")
        plan = project_show("codex")
        self.assertEqual(plan["runtime"], "codex")
        self.assertFalse(plan["confirmed"])
        self.assertEqual(plan["implementation_policy"], "exact")
        self.assertEqual({stage: plan["selections"][stage]["model"] for stage in STAGES}, MODELS)
        self.assertTrue(all("reasoning_effort" in plan["selections"][stage] for stage in STAGES),
                        "proposal must expose every stage's reasoning effort")
        self.assertEqual({plan["selections"][stage]["reasoning_effort"] for stage in STAGES}, {"high"})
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
        self.assertEqual({stage: plan_record["selections"][stage]["model"] for stage in STAGES}, MODELS)

        work_id = "future-work"
        (self.root / "work" / work_id).mkdir(parents=True)
        work_plan = self.ask("model", "decision", "show", "--work-id", work_id,
                             "--runtime", "codex")
        self.assertEqual(work_plan.returncode, 0, work_plan.stderr or work_plan.stdout)
        inherited = json.loads(work_plan.stdout)
        self.assertTrue(inherited["confirmed"])
        self.assertEqual(inherited["implementation_policy"], "exact")
        self.assertEqual({stage: inherited["selections"][stage]["model"] for stage in STAGES},
                         MODELS)
        self.assertTrue(all("reasoning_effort" in inherited["selections"][stage] for stage in STAGES),
                        "inherited plan must retain every selected effort")
        self.assertEqual({inherited["selections"][stage]["reasoning_effort"] for stage in STAGES}, {"high"})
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

        selected = {stage: {"model": "gpt-6-luna", "reasoning_effort": "high"}
                    for stage in STAGES}
        changed = self.project_submit(self.selection_payload(submission="change", overrides=selected))
        self.assertEqual(changed.returncode, 0, changed.stderr or changed.stdout)
        synced = self.ask("sync", env={"BAND_WORK_ID": ""})
        self.assertEqual(synced.returncode, 0, synced.stderr or synced.stdout)
        for stage in STAGES:
            generated = (self.root / ".codex/agents" / f"band-{stage}.toml").read_text(encoding="utf-8")
            self.assertIn('model = "gpt-6-luna"', generated, stage)
            self.assertIn('model_reasoning_effort = "high"', generated, stage)

        self.write_adapter(catalog={
            "authenticated": True, "access_verified": True,
            "models": ["gpt-6.1-sol", "gpt-6-luna", "gpt-6-luna-newer", "gpt-6-astra"],
            "efforts": {"gpt-6.1-sol": ["high"], "gpt-6-luna": ["high"],
                        "gpt-6-luna-newer": ["high"], "gpt-6-astra": ["medium", "high"]},
            "order": ["gpt-6-luna", "gpt-6-luna-newer", "gpt-6.1-sol", "gpt-6-astra"],
        })
        still_exact = self.ask("model", "decision", "resolve-implementor", "--work-id", work_id,
                               "--runtime", "codex")
        self.assertEqual(still_exact.returncode, 0, still_exact.stderr or still_exact.stdout)
        self.assertEqual(still_exact.stdout.strip(), "gpt-6-luna")

        other_runtime = self.project_show("cursor")
        self.assertEqual(other_runtime.returncode, 0, other_runtime.stderr or other_runtime.stdout)
        self.assertFalse(json.loads(other_runtime.stdout)["confirmed"])
        native = self.root / "work/native-runtime"
        native.mkdir(parents=True)
        (native / "models.yaml").write_text(
            "runtime: cursor\nrisk: LOW\ncursor:\n  06-implement: cursor-native-agent\n", encoding="utf-8")
        native_choice = self.ask("model", "decision", "resolve-implementor", "--work-id", "native-runtime",
                                 "--runtime", "cursor")
        self.assertEqual(native_choice.returncode, 0, native_choice.stderr or native_choice.stdout)
        self.assertEqual(native_choice.stdout.strip(), "cursor-native-agent")
        project_b = self.temp_root / "project-b"
        self._seed_project(project_b)
        unconfirmed_b = self.project_show(root=project_b)
        self.assertEqual(unconfirmed_b.returncode, 0, unconfirmed_b.stderr or unconfirmed_b.stdout)
        self.assertFalse(json.loads(unconfirmed_b.stdout)["confirmed"])

        fresh = self.temp_root / "fresh-install"
        self._seed_project(fresh)
        self.project_models_path(fresh).unlink()
        copied = subprocess.run(
            ["bash", str(fresh / "_band/scripts/copy-project-config.sh"), str(fresh),
             str(self.root / "_band/skills/manifest.yaml"), str(self.root)],
            cwd=fresh, env=self.env(fresh), text=True, capture_output=True,
        )
        self.assertEqual(copied.returncode, 0, copied.stderr or copied.stdout)
        fresh_record = yaml.safe_load(self.project_models_path(fresh).read_text(encoding="utf-8"))
        self.assertNotIn("model_plans", fresh_record)
        fresh_show = self.project_show(root=fresh)
        self.assertEqual(fresh_show.returncode, 0, fresh_show.stderr or fresh_show.stdout)
        self.assertFalse(json.loads(fresh_show.stdout)["confirmed"])
        upgrade = self.temp_root / "upgrade-install"
        self._seed_project(upgrade)
        upgrade_models = self.project_models_path(upgrade)
        upgrade_models.write_text("risk: LOW\nclient_setting: preexisting\ncodex:\n  06-implement: gpt-6-luna\n",
                                  encoding="utf-8")
        before_upgrade = upgrade_models.read_bytes()
        upgraded = subprocess.run(
            ["bash", str(upgrade / "_band/scripts/copy-project-config.sh"), str(upgrade),
             str(upgrade / "_band/skills/manifest.yaml"), str(self.root)],
            cwd=upgrade, env=self.env(upgrade), text=True, capture_output=True,
        )
        self.assertEqual(upgraded.returncode, 0, upgraded.stderr or upgraded.stdout)
        self.assertEqual(upgrade_models.read_bytes(), before_upgrade)
        self.assertNotIn("model_plans", yaml.safe_load(upgrade_models.read_text(encoding="utf-8")))

        # A normal workstream confirmation must persist the inherited project
        # choices so reload, resolution, and generated agents keep one matrix.
        inherited_id = "confirmed-inherited"
        (self.root / "work" / inherited_id).mkdir(parents=True)
        confirmed = self.ask("model", "decision", "save", "--work-id", inherited_id,
                             input=json.dumps({
                                 "runtime": "codex", "risk": "LOW", "submission": "confirm",
                                 "implementation_policy": "exact", "overrides": {},
                             }))
        reloaded = self.ask("model", "decision", "show", "--work-id", inherited_id,
                            "--runtime", "codex")
        reloaded_plan = json.loads(reloaded.stdout) if reloaded.returncode == 0 else {}
        resolved = {}
        for stage in ("03-spec-challenge", "06-implement", "07-review"):
            result = self.ask("model", "decision", "resolve", "--work-id", inherited_id,
                              "--runtime", "codex", "--stage", stage)
            resolved[stage] = result.stdout.strip() if result.returncode == 0 else None
        inherited_sync = self.ask("sync", env={"BAND_WORK_ID": inherited_id})
        generated_models = {}
        generated_efforts = {}
        if inherited_sync.returncode == 0:
            for stage in STAGES:
                profile = self.root / ".codex/agents" / f"band-{stage}.toml"
                if profile.is_file():
                    text = profile.read_text(encoding="utf-8")
                    generated_models[stage] = next(
                        (line.split('"')[1] for line in text.splitlines()
                         if line.startswith("model = ")), None)
                    generated_efforts[stage] = next(
                        (line.split('"')[1] for line in text.splitlines()
                         if line.startswith("model_reasoning_effort = ")), None)
        inherited_observation = {
            "save_exit": confirmed.returncode,
            "show_exit": reloaded.returncode,
            "show_models_match": {stage: item.get("model")
                                  for stage, item in reloaded_plan.get("selections", {}).items()}
                                  == {stage: "gpt-6-luna" for stage in STAGES},
            "show_efforts_match": {stage: item.get("reasoning_effort")
                                   for stage, item in reloaded_plan.get("selections", {}).items()}
                                   == {stage: "high" for stage in STAGES},
            "resolved": resolved,
            "sync_exit": inherited_sync.returncode,
            "generated_models_match": generated_models == {stage: "gpt-6-luna" for stage in STAGES},
            "generated_efforts_match": generated_efforts == {stage: "high" for stage in STAGES},
            "generated_profile_count": len(generated_models),
        }

        latest_payload = self.selection_payload(submission="change", overrides={
            stage: {"model": "gpt-6-luna", "reasoning_effort": "high"} for stage in STAGES
        })
        latest_payload["implementation_policy"] = "latest-accessible"
        latest_saved = self.project_submit(latest_payload)
        latest_id = "inherited-latest-accessible"
        (self.root / "work" / latest_id).mkdir(parents=True)
        latest_show = self.ask("model", "decision", "show", "--work-id", latest_id,
                               "--runtime", "codex")
        latest_plan = json.loads(latest_show.stdout) if latest_show.returncode == 0 else {}
        latest_resolution = self.ask("model", "decision", "resolve-implementor", "--work-id",
                                     latest_id, "--runtime", "codex")
        latest_observation = {
            "submit_exit": latest_saved.returncode,
            "show_exit": latest_show.returncode,
            "show_policy": latest_plan.get("implementation_policy"),
            "resolve_exit": latest_resolution.returncode,
            "implementor": latest_resolution.stdout.strip() if latest_resolution.returncode == 0 else None,
        }

        numeric = self.temp_root / "numeric-setting-project"
        self._seed_project(numeric)
        numeric_path = self.project_models_path(numeric)
        numeric_path.write_text("risk: HIGH\nclient_setting: 17\n", encoding="utf-8")
        numeric_saved = self.project_submit(root=numeric)
        numeric_record = yaml.safe_load(numeric_path.read_text(encoding="utf-8"))
        numeric_path.write_text("risk: HIGH\nclient_setting: 0xDE\n", encoding="utf-8")
        hex_saved = self.project_submit(root=numeric)
        hex_record = yaml.safe_load(numeric_path.read_text(encoding="utf-8"))
        numeric_observation = {
            "submit_exit": numeric_saved.returncode,
            "client_setting": numeric_record.get("client_setting"),
            "hex_submit_exit": hex_saved.returncode,
            "hex_setting": hex_record.get("client_setting"),
        }
        observed_regressions = {
            "inherited_confirmation": inherited_observation,
            "latest_accessible": latest_observation,
            "numeric_setting": numeric_observation,
        }
        expected_regressions = {
                "inherited_confirmation": {
                    "save_exit": 0, "show_exit": 0,
                    "show_models_match": True, "show_efforts_match": True,
                    "resolved": {"03-spec-challenge": "gpt-6-luna",
                                 "06-implement": "gpt-6-luna", "07-review": "gpt-6-luna"},
                    "sync_exit": 0,
                    "generated_models_match": True, "generated_efforts_match": True,
                    "generated_profile_count": len(STAGES),
                },
                "latest_accessible": {
                    "submit_exit": 0, "show_exit": 0,
                    "show_policy": "latest-accessible", "resolve_exit": 0,
                    "implementor": "gpt-6-luna-newer",
                },
                "numeric_setting": {"submit_exit": 0, "client_setting": 17,
                                    "hex_submit_exit": 0, "hex_setting": 222},
        }
        self.assertEqual(
            observed_regressions, expected_regressions,
            "R1 inherited confirmation, R2 latest-accessible policy, and R3 numeric config: "
            + json.dumps(observed_regressions, sort_keys=True),
        )

    def test_workstream_and_legacy_exact_choices_override_project_inheritance(self):
        project_path = self.project_models_path()
        api = self.decision_api()
        resaved = self.root / "work/legacy-resave"
        resaved.mkdir(parents=True)
        resave_decision = {
            "runtime": "codex", "risk": "LOW", "submission": "confirm",
            "implementation_policy": "exact", "overrides": {},
        }
        api.save("legacy-resave", resave_decision)
        existing = self.root / "work/existing-before-project"
        existing.mkdir(parents=True)
        existing_path = existing / "models.yaml"
        api.save("existing-before-project", {
            "runtime": "codex", "risk": "LOW", "submission": "confirm",
            "implementation_policy": "exact", "overrides": {},
        })
        saved_before = api.show("existing-before-project", "codex")
        existing_bytes = existing_path.read_bytes()
        original_table = {
            stage: (item["model"], item.get("reasoning_effort"))
            for stage, item in saved_before["selections"].items()
        }
        dynamic = self.root / "work/dynamic-before-project"
        dynamic.mkdir(parents=True)
        dynamic_path = dynamic / "models.yaml"
        api.save("dynamic-before-project", {
            "runtime": "codex", "risk": "LOW", "submission": "confirm",
            "implementation_policy": "latest-accessible", "overrides": {},
        })
        dynamic_bytes = dynamic_path.read_bytes()
        dynamic_before = api.show("dynamic-before-project", "codex")
        dynamic_table = {
            stage: (item["model"], item.get("reasoning_effort"))
            for stage, item in dynamic_before["selections"].items()
        }
        project_saved = self.project_submit()
        self.assertEqual(project_saved.returncode, 0, project_saved.stderr or project_saved.stdout)
        api.save("legacy-resave", resave_decision)
        runtime_path = self.root / ".agents/band/bindings/runtimes/codex.yaml"
        runtime_before = runtime_path.read_text(encoding="utf-8")
        self.assertIn("  adversarial: gpt-6-astra\n", runtime_before)
        runtime_path.write_text(runtime_before.replace(
            "  adversarial: gpt-6-astra\n", "  adversarial: gpt-6.1-sol\n", 1), encoding="utf-8")
        try:
            dynamic_role = api.resolve("legacy-resave", "03-spec-challenge", "codex")
        finally:
            runtime_path.write_text(runtime_before, encoding="utf-8")
        self.assertEqual(dynamic_role, "gpt-6.1-sol")
        before_project = project_path.read_bytes()
        work = self.root / "work/existing"
        work.mkdir(parents=True)
        work_path = work / "models.yaml"
        work_path.write_text(
            "runtime: codex\nrisk: HIGH\nmodel_plan:\n  status: confirmed\n  runtime: codex\n"
            "  implementation_policy: exact\n  selections:\n    06-implement:\n"
            "      model: gpt-6-astra\n      reasoning_effort: medium\n"
            "  explicit_effort_overrides:\n    - 06-implement\n"
            "reasoning_effort:\n  codex:\n    06-implement: medium\n"
            "codex:\n  06-implement: gpt-6-astra\n",
            encoding="utf-8",
        )
        before_confirmed = work_path.read_bytes()
        shown_before_change = api.show("existing", "codex")
        self.assertTrue(shown_before_change["confirmed"])
        self.assertEqual(shown_before_change["selections"]["06-implement"]["model"], "gpt-6-astra")
        self.assertEqual(shown_before_change["selections"]["06-implement"]["reasoning_effort"], "medium")
        self.assertEqual(api.resolve("existing", "06-implement", "codex"), "gpt-6-astra")
        self.assertEqual(api.resolve_implementor("existing", "codex"), "gpt-6-astra")
        self.assertEqual(work_path.read_bytes(), before_confirmed)
        changed = self.project_submit(self.selection_payload(
            submission="change",
            overrides={**{stage: {"model": model, "reasoning_effort": "high"}
                       for stage, model in MODELS.items()},
                       "07-review": {"model": "gpt-6-astra", "reasoning_effort": "medium"}},
        ))
        self.assertEqual(changed.returncode, 0, changed.stderr or changed.stdout)
        self.assertNotEqual(project_path.read_bytes(), before_project)
        saved_after = api.show("existing-before-project", "codex")
        inherited_table = {
            stage: (item["model"], item.get("reasoning_effort"))
            for stage, item in saved_after["selections"].items()
        }
        self.assertEqual(inherited_table, original_table,
                         "new project consent must not change an existing workstream plan")
        self.assertEqual(existing_path.read_bytes(), existing_bytes)
        dynamic_after = api.show("dynamic-before-project", "codex")
        self.assertEqual(
            {stage: (item["model"], item.get("reasoning_effort"))
             for stage, item in dynamic_after["selections"].items()},
            dynamic_table,
            "new project consent must preserve a previously confirmed dynamic workstream table",
        )
        self.assertEqual(api.resolve("dynamic-before-project", "07-review", "codex"),
                         dynamic_table["07-review"][0])
        dynamic_implementor = self.ask("model", "decision", "resolve-implementor",
                                       "--work-id", "dynamic-before-project", "--runtime", "codex")
        self.assertEqual(dynamic_implementor.returncode, 0,
                         dynamic_implementor.stderr or dynamic_implementor.stdout)
        self.assertEqual(dynamic_implementor.stdout.strip(), dynamic_table["06-implement"][0])
        self.assertEqual(dynamic_path.read_bytes(), dynamic_bytes)
        for stage, (model, _effort) in original_table.items():
            self.assertEqual(api.resolve("existing-before-project", stage, "codex"), model)
        self.assertEqual(api.resolve_implementor("existing-before-project", "codex"),
                         original_table["06-implement"][0])
        self.assertEqual(existing_path.read_bytes(), existing_bytes)
        shown = api.show("existing", "codex")
        self.assertTrue(shown["confirmed"])
        self.assertEqual(shown["selections"]["06-implement"]["model"], "gpt-6-astra")
        self.assertEqual(shown["selections"]["06-implement"]["reasoning_effort"], "medium")
        self.assertEqual(api.resolve("existing", "06-implement", "codex"), "gpt-6-astra")
        self.assertEqual(api.resolve_implementor("existing", "codex"), "gpt-6-astra")
        self.assertEqual(work_path.read_bytes(), before_confirmed)
        repeated = api.show("existing", "codex")
        self.assertEqual(repeated["selections"]["06-implement"]["reasoning_effort"], "medium")
        self.assertEqual(work_path.read_bytes(), before_confirmed)

        matching = self.root / "work/new-matching"
        matching.mkdir(parents=True)
        matching_plan = api.show("new-matching", "codex")
        self.assertTrue(matching_plan["confirmed"])
        self.assertEqual(api.resolve("new-matching", "06-implement", "codex"), "gpt-6-luna")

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
        self.assertFalse(api.show("native-runtime", "cursor")["confirmed"])
        self.assertEqual(api.resolve_implementor("native-runtime", "cursor"), "cursor-native-agent")
        self.assertEqual(native_path.read_bytes(), native_bytes)

    def test_invalid_or_unavailable_project_submission_preserves_consent(self):
        unconfirmed = self.temp_root / "choice-required"
        self._seed_project(unconfirmed)
        unconfirmed_path = self.project_models_path(unconfirmed)
        unconfirmed_before = unconfirmed_path.read_bytes()
        missing_choice = self.selection_payload()
        missing_choice.pop("submission")
        missing = self.project_submit(missing_choice, root=unconfirmed)
        self.assertNotEqual(missing.returncode, 0,
                            "project consent must require an explicit confirm or change choice")
        self.assertEqual(unconfirmed_path.read_bytes(), unconfirmed_before)
        self.assertNotIn("model_plans", yaml.safe_load(unconfirmed_path.read_text(encoding="utf-8")))

        initial = self.project_submit()
        self.assertEqual(initial.returncode, 0, initial.stderr or initial.stdout)
        path = self.project_models_path()
        before = path.read_bytes()
        unsupported_runtime = self.selection_payload(overrides={
            stage: {"model": "gpt-6-luna"} for stage in STAGES
        })
        unsupported = self.project_submit(unsupported_runtime, runtime="unsupported-runtime")
        self.assertNotEqual(unsupported.returncode, 0,
                            "project consent must reject unsupported runtime identifiers")
        self.assertEqual(path.read_bytes(), before)
        invalid_cases = (
            (dict(self.selection_payload(), submission="invalid"), {}, "submission"),
            ("{malformed", {}, "invalid json"),
            (self.selection_payload(overrides={**{
                stage: {"model": model, "reasoning_effort": "high"} for stage, model in MODELS.items()
            }, "unknown-stage": {"model": "gpt-6-luna", "reasoning_effort": "high"}}), {}, "unknown stage"),
            (self.selection_payload(overrides={**{
                stage: {"model": model, "reasoning_effort": "high"} for stage, model in MODELS.items()
            }, "06-implement": {"model": "gpt-99-luna", "reasoning_effort": "high"}}), {}, "model unavailable"),
            (self.selection_payload(overrides={**{
                stage: {"model": model, "reasoning_effort": "high"} for stage, model in MODELS.items()
            }, "06-implement": {"model": "gpt-6-astra", "reasoning_effort": "xhigh"}}), {}, "effort unavailable"),
        )
        for payload, env, diagnostic in invalid_cases:
            result = self.project_submit(payload, env=env)
            self.assertNotEqual(result.returncode, 0, diagnostic)
            self.assertIn(diagnostic, (result.stderr + result.stdout).lower(), diagnostic)
            self.assertEqual(path.read_bytes(), before, diagnostic)
            self.write_adapter()

        unconfirmed = self.temp_root / "unconfirmed-project"
        self._seed_project(unconfirmed)
        unconfirmed_path = self.project_models_path(unconfirmed)
        unconfirmed_before = unconfirmed_path.read_bytes()
        no_catalog = {"authenticated": False, "access_verified": False,
                      "models": ["gpt-6-luna"], "efforts": {"gpt-6-luna": ["high"]}}
        self.write_adapter(catalog=no_catalog)
        missing_evidence = self.project_submit(root=unconfirmed, env={
            "BAND_MODEL_RUNTIME_ADAPTER": f"{sys.executable} {self.adapter}"})
        self.assertNotEqual(missing_evidence.returncode, 0)
        self.assertTrue(any(word in (missing_evidence.stderr + missing_evidence.stdout).lower()
                            for word in ("catalog", "capability", "access", "evidence")))
        self.assertEqual(unconfirmed_path.read_bytes(), unconfirmed_before)
        self.assertNotIn("model_plans", yaml.safe_load(unconfirmed_path.read_text(encoding="utf-8")))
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

        bindings.unlink()
        bindings.mkdir()
        special = bindings / "models.yaml"
        os.mkfifo(special)
        nonregular = self.project_submit(self.selection_payload(submission="change"))
        self.assertNotEqual(nonregular.returncode, 0)
        self.assertTrue(any(word in (nonregular.stderr + nonregular.stdout).lower()
                            for word in ("regular", "unsafe", "file")))
        self.assertEqual(outside_path.read_bytes(), before)

    def test_challenge_exception_and_grill_reuse_contract_preserve_default(self):
        sync = self.ask("sync")
        self.assertEqual(sync.returncode, 0, sync.stderr + sync.stdout)
        grill = (self.root / ".agents/band/stages/01-grill.md").read_text(encoding="utf-8")
        challenge = (self.root / ".agents/band/stages/03-spec-challenge.md").read_text(encoding="utf-8")
        grill_lower = " ".join(grill.lower().split())
        for phrase in (
            "reuse the submitted project model decision", "runtime availability",
            "one-time", "intent approval", "accept stage",
            "only when unconfirmed", "actual change", "capability issue",
        ):
            self.assertIn(phrase, grill_lower, phrase)
        challenge_lower = " ".join(challenge.lower().split())
        for phrase in (
            "gpt-6.1-sol", "high", "gpt-6-astra", "medium", "warranted",
            "reason", "actual model", "actual effort", "challenge artifact",
        ):
            self.assertIn(phrase, challenge_lower, phrase)
        grill_projections = (
            ".agents/skills/band-01-grill/SKILL.md", ".cursor/commands/01-grill.md",
        )
        for path in grill_projections:
            projected = " ".join((self.root / path).read_text(encoding="utf-8").lower().split())
            for phrase in (
                "reuse the submitted project model decision", "runtime availability",
                "one-time", "intent approval", "accept stage",
                "only when unconfirmed", "actual change", "capability issue",
            ):
                self.assertIn(phrase, projected, path + ": " + phrase)
        challenge_projections = (
            ".agents/skills/band-03-spec-challenge/SKILL.md", ".cursor/commands/03-spec-challenge.md",
        )
        for path in challenge_projections:
            projected = " ".join((self.root / path).read_text(encoding="utf-8").lower().split())
            for phrase in (
                "gpt-6.1-sol", "gpt-6-astra", "medium", "warranted", "reason",
                "actual model", "actual effort", "challenge artifact",
            ):
                self.assertIn(phrase, projected, path + ": " + phrase)

        saved = self.project_submit()
        self.assertEqual(saved.returncode, 0, saved.stderr or saved.stdout)
        models_path = self.project_models_path()
        before = models_path.read_bytes()
        work_models = self.root / "work/new-challenge/models.yaml"
        work_models.parent.mkdir(parents=True, exist_ok=True)
        work_models.write_text("runtime: codex\nrisk: HIGH\n", encoding="utf-8")
        work_before = work_models.read_bytes()
        default = self.ask("model", "decision", "resolve", "--work-id", "new-challenge",
                           "--runtime", "codex", "--stage", "03-spec-challenge")
        self.assertEqual(default.returncode, 0, default.stderr or default.stdout)
        self.assertEqual(default.stdout.strip(), "gpt-6.1-sol")
        artifact = self.root / "work/new-challenge/spec-challenge.md"
        artifact.parent.mkdir(parents=True, exist_ok=True)
        artifact.write_text("warranted exception: gpt-6-astra\nactual model: gpt-6-astra\nactual effort: medium\nreason: independent adversarial angle\n")
        artifact_text = artifact.read_text(encoding="utf-8")
        for field in ("gpt-6-astra", "medium", "independent adversarial angle"):
            self.assertIn(field, artifact_text)
        repeated = self.ask("model", "decision", "resolve", "--work-id", "new-challenge",
                            "--runtime", "codex", "--stage", "03-spec-challenge")
        self.assertEqual(repeated.returncode, 0, repeated.stderr or repeated.stdout)
        self.assertEqual(repeated.stdout.strip(), "gpt-6.1-sol")
        self.assertEqual(models_path.read_bytes(), before)
        self.assertEqual(work_models.read_bytes(), work_before)


if __name__ == "__main__":
    unittest.main()
