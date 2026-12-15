"""Public checkpoint behavior and operational-output boundaries."""
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]


class AgentCheckpointTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="ask-agent-checkpoints-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copy2(ROOT / "ask", self.root / "ask")
        shutil.copytree(ROOT / "_ask/scripts", self.root / "_ask/scripts",
                        ignore=shutil.ignore_patterns("__pycache__"))
        delegation = ROOT / "_ask/policies/delegation.md"
        if delegation.is_file():
            (self.root / "_ask/policies").mkdir(parents=True, exist_ok=True)
            shutil.copy2(delegation, self.root / "_ask/policies/delegation.md")
        shutil.copytree(ROOT / ".agents/ask", self.root / ".agents/ask",
                        ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(ROOT / ".agents/skills", self.root / ".agents/skills",
                        ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy2(ROOT / ".agents/verification.yaml", self.root / ".agents/verification.yaml")
        shutil.copy2(ROOT / ".gitignore", self.root / ".gitignore")
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.commit("fixture")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, text=True).strip()

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def env(self, **extra):
        env = {key: value for key, value in os.environ.items()
               if key not in {"ASK_ROOT", "ASK_WORK_ID", "ASK_SUBAGENT_CHECKPOINT_INTERVAL_SECONDS"}}
        env.update(ASK_ROOT=str(self.root), PYTHONDONTWRITEBYTECODE="1")
        env.update(extra)
        return env

    def ask(self, *args, input=None, env=None):
        return subprocess.run([str(self.root / "ask"), *args], cwd=self.root,
                              env=self.env(**(env or {})), input=input,
                              text=True, capture_output=True)

    def note(self, actor="coordinator", assignment=None):
        suffix = f"/{assignment}.md" if assignment else "/coordinator.md"
        return self.root / "work/w/checkpoints" / suffix.lstrip("/")

    def save(self, status="running", summary="stage=06\nnext action=continue", **args):
        return self.ask("agent-checkpoint", "save", "--work-id", "w", "--actor",
                        args.pop("actor", "coordinator"), *self._actor_args(args),
                        "--status", status, input=summary)

    @staticmethod
    def _actor_args(args):
        assignment = args.pop("assignment", None)
        return ["--assignment-id", assignment] if assignment else []

    def load_utility(self):
        path = self.root / "_ask/scripts/agent-checkpoint.py"
        scripts = str(path.parent)
        sys.path.insert(0, scripts)
        self.addCleanup(lambda: sys.path.remove(scripts) if scripts in sys.path else None)
        spec = importlib.util.spec_from_file_location("agent_checkpoint_test", path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        return module

    def test_interval_due_and_transition_saves(self):
        first = self.save()
        self.assertEqual(first.returncode, 0, first.stderr or first.stdout)
        module = self.load_utility()
        note = self.note()
        updated = datetime.fromisoformat(note.read_text().splitlines()[1].split(": ", 1)[1])
        times = iter((updated + timedelta(seconds=59), updated + timedelta(seconds=60),
                      updated + timedelta(seconds=4), updated + timedelta(seconds=5)))
        with patch.object(module, "_now", side_effect=lambda: next(times)):
            self.assertFalse(module.is_due(note, 60))
            self.assertTrue(module.is_due(note, 60))
            self.assertFalse(module.is_due(note, 5))
            self.assertTrue(module.is_due(note, 5))
        before = self.ask("agent-checkpoint", "due", "--work-id", "w", "--actor", "coordinator")
        self.assertEqual(before.returncode, 0, before.stderr)
        self.assertIn(before.stdout.strip(), {"true", "false"})
        waiting = self.save("waiting", "question=which API?\nnext action=await answer")
        self.assertEqual(waiting.returncode, 0, waiting.stderr or waiting.stdout)
        read = self.ask("agent-checkpoint", "read", "--work-id", "w", "--actor", "coordinator")
        self.assertEqual(read.returncode, 0, read.stderr)
        self.assertIn("status: waiting", read.stdout)
        self.assertIn("question=which API?", read.stdout)

    def test_invalid_intervals_preserve_previous_bytes(self):
        saved = self.save()
        self.assertEqual(saved.returncode, 0, saved.stderr or saved.stdout)
        path = self.note()
        before = path.read_bytes()
        for invalid in ("0", "-1", "1.5", "", "nonsense"):
            result = self.ask("agent-checkpoint", "save", "--work-id", "w", "--actor",
                              "coordinator", "--status", "waiting", input="replacement",
                              env={"ASK_SUBAGENT_CHECKPOINT_INTERVAL_SECONDS": invalid})
            self.assertNotEqual(result.returncode, 0, invalid)
            self.assertIn("interval", (result.stderr + result.stdout).lower(), invalid)
            self.assertEqual(path.read_bytes(), before, invalid)
            due = self.ask("agent-checkpoint", "due", "--work-id", "w", "--actor",
                           "coordinator", env={"ASK_SUBAGENT_CHECKPOINT_INTERVAL_SECONDS": invalid})
            self.assertNotEqual(due.returncode, 0, invalid)
            self.assertIn("interval", (due.stderr + due.stdout).lower(), invalid)

    def test_failed_atomic_replace_preserves_previous_checkpoint(self):
        saved = self.save(summary="old complete summary")
        self.assertEqual(saved.returncode, 0, saved.stderr or saved.stdout)
        module = self.load_utility()
        path = self.note()
        before = path.read_bytes()
        with patch.object(module.os, "replace", side_effect=OSError("injected replace failure")):
            result = module.save(self.root, "w", "coordinator", None, "waiting", "new summary")
        self.assertNotEqual(result, 0)
        self.assertEqual(path.read_bytes(), before)
        read = self.ask("agent-checkpoint", "read", "--work-id", "w", "--actor", "coordinator")
        self.assertEqual(read.returncode, 0, read.stderr)
        self.assertIn("old complete summary", read.stdout)
        self.assertEqual(list(path.parent.glob(".checkpoint-*.tmp")), [])

    def test_unsafe_actor_and_paths_preserve_outside_files(self):
        good = self.save(summary="coordinator note")
        self.assertEqual(good.returncode, 0, good.stderr or good.stdout)
        child = self.save(summary="child note", actor="child", assignment="job-1")
        self.assertEqual(child.returncode, 0, child.stderr or child.stdout)
        outside = self.root.parent / (self.root.name + "-sentinel")
        outside.write_text("sentinel")
        self.addCleanup(lambda: outside.unlink(missing_ok=True))
        coordinator_bytes = self.note().read_bytes()
        child_bytes = self.note(assignment="job-1").read_bytes()
        invalid = [
            ("child", "../sentinel", None),
            ("child", "coordinator", None),
            ("child", "job-3", "leaf-symlink"),
            ("child", "job-4", "executable"),
            ("child", "job-5", "directory"),
            ("child", "job-2", "ancestor"),
        ]
        for actor, assignment, target_kind in invalid:
            if target_kind == "ancestor":
                work = self.root / "work/w"
                work.rename(self.root / "work/w-real")
                work.symlink_to(self.root / "work/w-real", target_is_directory=True)
            elif target_kind == "leaf-symlink":
                path = self.root / "work/w/checkpoints/job-3.md"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.symlink_to(outside)
            elif target_kind == "executable":
                path = self.root / "work/w/checkpoints/job-4.md"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("old")
                path.chmod(0o755)
            elif target_kind == "directory":
                (self.root / "work/w/checkpoints/job-5.md").mkdir(parents=True)
            result = self.ask("agent-checkpoint", "save", "--work-id", "w", "--actor", actor,
                              "--assignment-id", assignment, "--status", "waiting", input="unsafe")
            self.assertNotEqual(result.returncode, 0, target_kind or assignment)
            self.assertEqual(outside.read_text(), "sentinel")
            if target_kind is None:
                self.assertEqual(self.note().read_bytes(), coordinator_bytes)
                self.assertEqual(self.note(assignment="job-1").read_bytes(), child_bytes)
        self.assertNotEqual(coordinator_bytes, child_bytes)

    def test_fresh_process_clarification_and_recovery_lifecycle(self):
        authority = "work/w/intent.md and work/w/inner-loop/tasks.yaml"
        for status, summary in (
            ("running", f"stage=06\nscope=AGC-CHECKPOINT\nauthority={authority}\nchild=job-1 native=native-9 path=work/w/checkpoints/job-1.md"),
            ("waiting", "question=which field?\nnext action=return for recorded answer"),
            ("interrupted", "reason=process restart\nnext action=inspect Git and runner state"),
            ("complete", "decision=answer recorded at work/w/answer.md\nnext action=resume job-1"),
        ):
            result = self.save(status, summary)
            self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
            read = self.ask("agent-checkpoint", "read", "--work-id", "w", "--actor", "coordinator")
            self.assertEqual(read.returncode, 0, read.stderr)
            self.assertIn(f"status: {status}", read.stdout)
            self.assertIn(summary.splitlines()[0], read.stdout)
        child = self.save("complete", "scope=AGC-CHECKPOINT\nanswer=work/w/answer.md",
                          actor="child", assignment="job-1")
        self.assertEqual(child.returncode, 0, child.stderr or child.stdout)
        child_read = self.ask("agent-checkpoint", "read", "--work-id", "w", "--actor", "child",
                              "--assignment-id", "job-1")
        self.assertEqual(child_read.returncode, 0, child_read.stderr)
        self.assertIn("status: complete", child_read.stdout)
        self.assertIn("answer=work/w/answer.md", child_read.stdout)
        second = self.save("running", "separate assignment", actor="child", assignment="job-2")
        self.assertEqual(second.returncode, 0, second.stderr or second.stdout)
        self.assertNotEqual(self.note(assignment="job-1").read_bytes(),
                            self.note(assignment="job-2").read_bytes())

    def test_generated_runtime_contract_reachability(self):
        sync = self.ask("sync")
        self.assertEqual(sync.returncode, 0, sync.stdout + sync.stderr)
        policy = self.root / "_ask/policies/delegation.md"
        self.assertTrue(policy.is_file())
        shared = policy.read_text(encoding="utf-8")
        self.assertIn("fresh", shared.lower())
        self.assertIn("clarification", shared.lower())
        self.assertIn("same-assignment", shared.lower())
        self.assertIn("credentials", shared.lower())
        for runtime, pattern in (("cursor", ".cursor/agents/kit-*.md"),
                                 ("claude", ".claude/agents/kit-*.md"),
                                 ("codex", ".codex/agents/kit-*.toml"),
                                 ("opencode", ".opencode/agents/kit-*.md")):
            files = list(self.root.glob(pattern))
            self.assertTrue(files, runtime)
            self.assertTrue(all("delegation.md" in item.read_text(encoding="utf-8")
                                for item in files), runtime)
        session = (self.root / ".agents/ask/session.md").read_text(encoding="utf-8")
        task_loop = (self.root / ".agents/ask/task-loop.md").read_text(encoding="utf-8")
        self.assertIn("delegation.md", session)
        self.assertIn("delegation.md", task_loop)
        codex = (self.root / ".agents/ask/bindings/templates/agent.toml.tpl").read_text()
        self.assertIn("native schema", codex.lower())
        self.assertIn("available budget", shared.lower())
        self.assertIn("approval", shared.lower())

    def test_checkpoint_identity_exclusion_preserves_source_and_mode_guards(self):
        ignore = self.root / ".gitignore"
        ignore.write_text(ignore.read_text() + "\ncalls.log\n")
        (self.root / ".agents/verification.yaml").write_text(
            "schema: ask-checkplan/v1\nno_production_datastore: true\nchecks:\n"
            "  - id: behavior\n    command: python3 -c \"from pathlib import Path; "
            "p=Path('calls.log'); p.write_text(p.read_text()+'run\\n' if p.exists() else 'run\\n')\"\n")
        self.git("add", ".agents/verification.yaml")
        self.commit("configure counted check")
        verify = self.ask("verify")
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        receipt = (self.root / "verification-result.json").read_bytes()
        calls = (self.root / "calls.log").read_text().splitlines()
        note = self.root / "work/w/checkpoints/coordinator.md"
        note.parent.mkdir(parents=True)
        note.write_text("first note\n")
        self.commit("add operational note")
        note.write_text("updated operational note\n")
        self.commit("update operational note")
        reused = self.ask("verify")
        self.assertEqual(reused.returncode, 0, reused.stdout + reused.stderr)
        self.assertEqual((self.root / "verification-result.json").read_bytes(), receipt)
        self.assertEqual((self.root / "calls.log").read_text().splitlines(), calls)
        source = self.root / "app.py"
        source.write_text("VALUE = 'changed source'\n")
        changed = self.ask("verify")
        self.assertEqual(changed.returncode, 0, changed.stdout + changed.stderr)
        self.assertEqual(len((self.root / "calls.log").read_text().splitlines()), len(calls) + 1)
        executable = self.root / "work/w/checkpoints/exec.md"
        executable.write_text("executable\n")
        executable.chmod(0o755)
        self.commit("executable checkpoint")
        self.ask("verify")
        self.assertEqual(len((self.root / "calls.log").read_text().splitlines()), len(calls) + 2)
        executable.unlink()
        symlink = self.root / "work/w/checkpoints/link.md"
        symlink.symlink_to("../../app.py")
        self.commit("symlink checkpoint")
        self.ask("verify")
        self.assertEqual(len((self.root / "calls.log").read_text().splitlines()), len(calls) + 3)
        source.write_text("VALUE = 'uncommitted source'\n")
        dirty = self.ask("check-clean")
        self.assertNotEqual(dirty.returncode, 0)
        self.assertIn("app.py", dirty.stderr + dirty.stdout)
        policy_path = self.root / "_ask/policies/delegation.md"
        self.assertTrue(policy_path.is_file())
        policy = policy_path.read_text(encoding="utf-8")
        self.assertIn("approval", policy.lower())


if __name__ == "__main__":
    unittest.main()
