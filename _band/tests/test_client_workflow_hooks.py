"""Client journeys for installing and updating Karband session hooks."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from client_security_fixtures import ROOT


class ClientWorkflowHooksTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="karband-client-hooks-")
        self.root = Path(self.temporary.name)
        self.kit = ROOT
        bindir = self.root / 'bin'
        bindir.mkdir()
        (bindir / 'karband').symlink_to(ROOT / 'karband')
        self.env = dict(os.environ, PATH=str(bindir) + os.pathsep + os.environ['PATH'])

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def git(self, *args: str, cwd: Path | None = None) -> str:
        result = subprocess.run(
            ["git", *args],
            cwd=cwd or self.root,
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()

    def client(self, name: str) -> Path:
        target = self.root / name
        target.mkdir()
        self.git("init", "-q", str(target))
        self.git("config", "user.name", "Karband test", cwd=target)
        self.git("config", "user.email", "karband-test@example.invalid", cwd=target)
        (target / "README.md").write_text("client\n", encoding="utf-8")
        self.git("add", "README.md", cwd=target)
        self.git("commit", "-qm", "client seed", cwd=target)
        return target

    def install(self, target: Path, *flags: str, source: Path | None = None) -> subprocess.CompletedProcess[str]:
        source = source or self.kit
        installer = source / "_band/scripts/install-band.sh"
        if not installer.is_file():
            installer = source / "_ask/scripts/install-kit.sh"
        return subprocess.run(
            ["bash", str(installer), *flags, str(target)],
            capture_output=True,
            text=True, env=self.env,
        )

    def invoke_cursor(self, target: Path) -> dict:
        handlers = json.loads((target / ".cursor/hooks.json").read_text())["hooks"]["sessionStart"]
        command = next(item["command"] for item in handlers if item["command"] == "karband session --runtime cursor")
        result = subprocess.run(command, shell=True, cwd=target, env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def invoke_codex(self, target: Path) -> dict:
        handlers = json.loads((target / ".codex/hooks.json").read_text())["hooks"]["SessionStart"]
        hook = next(item for item in handlers if any(
            entry.get("command") == "karband session --runtime codex" for entry in item.get("hooks", [])))
        command = hook["hooks"][0]["command"]
        result = subprocess.run(command, shell=True, cwd=target / "nested", env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def assert_loaded(self, target: Path) -> None:
        cursor = self.invoke_cursor(target)["additional_context"]
        codex = self.invoke_codex(target)["hookSpecificOutput"]["additionalContext"]
        for context in (cursor, codex):
            self.assertIn("Karband session instructions", context)
            self.assertIn("treat Karband as installed workflow tooling", context)
            self.assertIn("Never inspect, debug, or modify Karband implementation or kit tests in a client checkout", context)
            self.assertIn("Karband repairs belong in the Karband source repository", context)
            self.assertIn("report the failing command and its diagnostic", context)
            self.assertIn("classify each deliverable", context)
            for route in ("investigation", "review", "maintenance"):
                self.assertIn(route, context)
            self.assertIn("workflow.md#model-confidence-escalation", context)
            self.assertIn("_band/policies/verification.md", context)
            self.assertIn("project access preflight passed", context)
            self.assertIn("Keep branch-name mismatches on the Karband path", context)
        self.assertIn("karband session", (target / ".cursor/rules/starter-band-bootstrap.mdc").read_text())

    def assert_startup_instructions(self, target: Path) -> None:
        instructions = target / "AGENTS.md"
        self.assertTrue(instructions.is_file(), "Hookless sessions need root instructions")
        for path in (instructions, target / ".claude/rules/karband.md"):
            content = path.read_text(encoding="utf-8")
            self.assertEqual(content.count("<!-- BEGIN Karband workflow -->"), 1)
            self.assertIn("Before any repository work", content)
            self.assertIn("karband session", content)
            self.assertIn("stop and report setup failure", content)
        result = subprocess.run(["git", "check-ignore", "AGENTS.md", ".claude/rules/karband.md"],
                                cwd=target, env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)

    def test_fresh_install_loads_workflow_in_both_runtimes(self) -> None:
        target = self.client("fresh")
        (target / "nested").mkdir()
        self.assertEqual(self.install(target, "--skip-prepare").returncode, 0)
        self.assert_startup_instructions(target)
        self.assert_loaded(target)

        (target / '.band/binding.json').write_text('{"schema":"unsupported"}')
        result = subprocess.run([str(ROOT / 'karband'), 'session'], cwd=target,
                                capture_output=True, text=True, env=self.env)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('incompatible Karband binding', result.stdout + result.stderr)

    def test_reinstall_preserves_client_instructions_and_hooks(self) -> None:
        target = self.client("existing")
        (target / "nested").mkdir()
        agents = b"# Client instructions\r\n\r\nPreserve the final line"
        (target / "AGENTS.md").write_bytes(agents)
        override = "# Client override\n"
        (target / "AGENTS.override.md").write_text(override)
        (target / "CLAUDE.md").symlink_to("AGENTS.md")
        claude_rule = target / ".claude/rules/karband.md"
        claude_rule.parent.mkdir(parents=True)
        claude_rule.write_bytes(b"# Client Claude rule\r\n")
        cursor_config = {
            "version": 1,
            "hooks": {"sessionStart": [{"command": "client-cursor-hook"}],
                      "afterFileEdit": [{"command": "client-format-hook"}]},
        }
        codex_config = {
            "hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "client-codex-hook"}]}],
                      "PostToolUse": [{"matcher": "Write", "hooks": [{"type": "command", "command": "client-review-hook"}]}]},
        }
        (target / ".cursor").mkdir()
        (target / ".cursor/hooks.json").write_text(json.dumps(cursor_config))
        (target / ".codex").mkdir()
        (target / ".codex/hooks.json").write_text(json.dumps(codex_config))
        for flags in (("--skip-prepare",), ("--force", "--skip-prepare")):
            result = self.install(target, *flags)
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((target / "AGENTS.md").read_bytes().startswith(agents + b"\r\n\r\n"))
        self.assertEqual((target / "CLAUDE.md").readlink(), Path("AGENTS.md"))
        self.assert_startup_instructions(target)
        override_after = (target / "AGENTS.override.md").read_text()
        self.assertTrue(override_after.startswith(override))
        self.assertEqual(override_after.count("<!-- BEGIN Karband workflow -->"), 1)
        self.assertTrue(claude_rule.read_bytes().startswith(b"# Client Claude rule\r\n\r\n"))
        (target / "AGENTS.md").write_bytes((target / "AGENTS.md").read_bytes() + b"\nClient addition\n")
        result = self.install(target, "--skip-prepare")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((target / "AGENTS.md").read_bytes().endswith(b"\nClient addition\n"))
        ownership = json.loads((target / ".git/karband-transactions/owned-files.json").read_bytes())
        self.assertNotIn("AGENTS.md", ownership["files"])
        self.assertNotIn("AGENTS.override.md", ownership["files"])
        self.assertNotIn(".claude/rules/karband.md", ownership["files"])
        cursor_after = json.loads((target / ".cursor/hooks.json").read_text())
        codex_after = json.loads((target / ".codex/hooks.json").read_text())
        self.assertEqual(cursor_after["hooks"]["afterFileEdit"], cursor_config["hooks"]["afterFileEdit"])
        self.assertEqual(codex_after["hooks"]["PostToolUse"], codex_config["hooks"]["PostToolUse"])
        self.assertEqual(cursor_after["hooks"]["sessionStart"][0], cursor_config["hooks"]["sessionStart"][0])
        self.assertEqual(codex_after["hooks"]["SessionStart"][0], codex_config["hooks"]["SessionStart"][0])
        self.assertEqual(sum(item["command"] != "client-cursor-hook" for item in cursor_after["hooks"]["sessionStart"]), 1)
        self.assertEqual(sum(item["hooks"][0]["command"] != "client-codex-hook" for item in codex_after["hooks"]["SessionStart"]), 1)
        self.assert_loaded(target)

    def test_malformed_hook_configuration_aborts_install(self) -> None:
        target = self.client("malformed")
        prior = b'{"hooks": {"SessionStart": "invalid"}}'
        (target / ".codex").mkdir()
        (target / ".codex/hooks.json").write_bytes(prior)
        result = self.install(target, "--skip-prepare")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("hook", (result.stderr + result.stdout).lower())
        self.assertEqual((target / ".codex/hooks.json").read_bytes(), prior)
        self.assertFalse((target / "band").exists())

    def test_malformed_workflow_block_aborts_install(self) -> None:
        target = self.client("partial-instructions")
        prior = b"# Client instructions\n<!-- BEGIN Karband workflow -->\n"
        (target / "AGENTS.md").write_bytes(prior)
        result = self.install(target, "--skip-prepare")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid Karband workflow block", result.stderr)
        self.assertEqual((target / "AGENTS.md").read_bytes(), prior)
        self.assertFalse((target / "band").exists())

    def test_install_leaves_source_checkout_instructions_alone(self) -> None:
        target = self.client("source")
        (target / "karband").touch(mode=0o755)
        (target / "_band").mkdir()
        (target / "_band/OWNED-PATHS.md").touch()
        agents = b"# Karband self-development\n"
        (target / "AGENTS.md").write_bytes(agents)
        result = self.install(target, "--skip-prepare")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((target / "AGENTS.md").read_bytes().startswith(agents))
        self.assertFalse((target / "band").exists())
        self.assertTrue((target / ".band/binding.json").is_file())

    def test_install_preserves_hook_files_without_startup_events(self) -> None:
        target = self.client("other-events-only")
        (target / "nested").mkdir()
        configurations = {
            ".cursor": {"version": 1, "hooks": {"afterFileEdit": [{"command": "client-format"}]}},
            ".codex": {"hooks": {"PostToolUse": [{"hooks": [{"type": "command", "command": "client-review"}]}]}},
        }
        for runtime, config in configurations.items():
            (target / runtime).mkdir()
            (target / runtime / "hooks.json").write_text(json.dumps(config))
        result = self.install(target, "--skip-prepare")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for runtime, config in configurations.items():
            installed = json.loads((target / runtime / "hooks.json").read_text())
            for event, handlers in config["hooks"].items():
                self.assertEqual(installed["hooks"][event], handlers)
        self.assert_loaded(target)

    def test_upgrade_registers_hooks_for_previous_release_clients(self) -> None:
        target = self.client("upgrade")
        (target / "nested").mkdir()
        (target / "AGENTS.md").write_text("# Client-owned\n")
        cursor_config = {
            "version": 1,
            "hooks": {"sessionStart": [{"command": "client-cursor-hook"}],
                      "afterFileEdit": [{"command": "client-format-hook"}]},
        }
        codex_config = {
            "hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "client-codex-hook"}]}],
                      "PostToolUse": [{"matcher": "Write", "hooks": [{"type": "command", "command": "client-review-hook"}]}]},
        }
        (target / ".cursor").mkdir()
        (target / ".cursor/hooks.json").write_text(json.dumps(cursor_config))
        (target / ".codex").mkdir()
        (target / ".codex/hooks.json").write_text(json.dumps(codex_config))
        previous = self.root / "previous"
        fetched = subprocess.run(
            ["git", "clone", "--quiet", "--shared", str(self.kit), str(previous)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(fetched.returncode, 0, fetched.stderr)
        self.git("checkout", "--quiet", "v2.0.1", cwd=previous)
        installed = self.install(target, "--skip-prepare", source=previous)
        self.assertEqual(installed.returncode, 0, installed.stderr)
        for _ in range(2):
            upgraded = subprocess.run(
                [str(self.kit / "karband"), "upgrade"],
                cwd=target, capture_output=True,
                text=True,
            )
            self.assertEqual(upgraded.returncode, 0, upgraded.stderr)
        self.assertTrue((target / "AGENTS.md").read_text().startswith("# Client-owned\n\n"))
        self.assert_startup_instructions(target)
        cursor_after = json.loads((target / ".cursor/hooks.json").read_text())
        codex_after = json.loads((target / ".codex/hooks.json").read_text())
        self.assertEqual(cursor_after["hooks"]["afterFileEdit"], cursor_config["hooks"]["afterFileEdit"])
        self.assertEqual(codex_after["hooks"]["PostToolUse"], codex_config["hooks"]["PostToolUse"])
        self.assertEqual(cursor_after["hooks"]["sessionStart"][0], cursor_config["hooks"]["sessionStart"][0])
        self.assertEqual(codex_after["hooks"]["SessionStart"][0], codex_config["hooks"]["SessionStart"][0])
        self.assertEqual(sum(item["command"] == "karband session --runtime cursor"
                             for item in cursor_after["hooks"]["sessionStart"]), 1)
        self.assertEqual(sum(any(hook.get("command") == "karband session --runtime codex"
                                 for hook in item.get("hooks", []))
                             for item in codex_after["hooks"]["SessionStart"]), 1)
        self.assertTrue((target / ".codex/hooks.json").is_file(),
                        f"Codex session hook was not installed by upgrade: {upgraded.stdout} {upgraded.stderr}")
        self.assert_loaded(target)
