"""Focused distribution and dependency approval checks for disposable clients."""

from __future__ import annotations

import json
import base64
import hashlib
import io
import re
import shutil
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from client_security_fixtures import ClientFixture, ROOT
sys.path.insert(0, str(ROOT / "_band/scripts"))
import distribution


class ClientTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fx = ClientFixture()

    def tearDown(self) -> None:
        self.fx.close()

    def test_immutable_pins(self) -> None:
        pins_path = ROOT / "_band/skills/dependency-pins.json"
        self.assertTrue(pins_path.is_file(), "reviewed dependency pin record is missing")
        pins = json.loads(pins_path.read_text(encoding="utf-8"))
        self.assertEqual(pins["schema"], "band-dependency-pins/v1")

        manifest = ROOT / "_band/skills/manifest.yaml"
        entries: dict[str, dict[str, str]] = {}
        current: dict[str, str] | None = None
        for line in manifest.read_text(encoding="utf-8").splitlines():
            item = re.fullmatch(r"  ([A-Za-z0-9_-]+):", line)
            field = re.fullmatch(r"    (source|revision|skill):\s*['\"]?([^'\"]+)['\"]?", line)
            if item:
                current = entries.setdefault(item.group(1), {})
            elif field and current is not None:
                current[field.group(1)] = field.group(2)

        self.assertEqual(set(entries), set(pins["skills"]))
        for skill_id, entry in entries.items():
            identity = pins["skills"][skill_id]
            self.assertEqual(entry["source"], identity["source"])
            self.assertEqual(entry["revision"], identity["commit"])
            self.assertEqual(entry["skill"], identity["skill"])
            self.assertRegex(entry["revision"], r"^[0-9a-f]{40}$")
            self.assertRegex(identity["tree"], r"^[0-9a-f]{40}$")
            self.assertRegex(identity["skill_sha256"], r"^[0-9a-f]{64}$")
            self.assertTrue(identity["path"] == "SKILL.md" or identity["path"].endswith("/SKILL.md"))

        cli = pins["packages"]["skills"]
        self.assertEqual(cli["version"], "1.5.18")
        self.assertEqual(cli["node"], ">=18")
        self.assertEqual(
            cli["integrity"],
            "sha512-WwQuqIhmS2nrn1H3HAbE2tGe7e2npc1cwMcucMKqmkBdqzm7nxzcZBTqXiHjUKhpalQLE/nNPtEdcx3QYX4TTw==",
        )
        self.assertRegex(cli["source_commit"], r"^[0-9a-f]{40}$")

        tracker = pins["packages"]["mcp-atlassian"]
        self.assertEqual(tracker["version"], "0.24.6")
        self.assertEqual(tracker["python"], ">=3.10")
        self.assertEqual(
            tracker["wheel_sha256"],
            "d515b53b7b3f330c94ac6b675bcf2bdd244deb725f5db575575627dfe0786070",
        )
        self.assertRegex(tracker["source_commit"], r"^[0-9a-f]{40}$")

        project = self.fx.root / "project"
        local_bin = project / "node_modules/.bin"
        local_bin.mkdir(parents=True)
        fake_npm = local_bin / "npm"
        fake_npm.write_text("#!/bin/sh\nexit 99\n", encoding="utf-8")
        fake_npm.chmod(0o755)
        (project / ".npmrc").write_text("registry=https://bad.invalid\n", encoding="utf-8")
        local_package = project / "node_modules/skills"
        local_package.mkdir()
        (local_package / "package.json").write_text('{"name":"skills","version":"1.5.18"}')
        artifact = b"fixture skills CLI artifact"
        integrity = "sha512-" + base64.b64encode(hashlib.sha512(artifact).digest()).decode()

        class Response(io.BytesIO):
            @staticmethod
            def geturl() -> str:
                return "https://registry.npmjs.org/skills/-/skills-1.5.18.tgz"

        calls: list[tuple[list[str], Path, dict[str, str]]] = []

        def npm_install(argv, *, cwd, env, text, capture_output):
            calls.append((argv, Path(cwd), env))
            package = Path(cwd) / "node_modules/skills"
            (package / "dist").mkdir(parents=True)
            (package / "package.json").write_text(
                '{"name":"skills","version":"1.5.18","bin":{"skills":"dist/cli.js"}}',
                encoding="utf-8",
            )
            (package / "dist/cli.js").write_text("// verified fixture\n", encoding="utf-8")
            return SimpleNamespace(returncode=0)

        cli_pins = {"packages": {"skills": {
            "version": "1.5.18", "tarball": "https://registry.npmjs.org/skills/-/skills-1.5.18.tgz",
            "integrity": integrity,
        }}}
        with patch.dict("os.environ", {"PATH": f"{local_bin}:{self.fx.env['PATH']}"}), \
             patch("distribution.urllib.request.urlopen", return_value=Response(artifact)), \
             patch("distribution.subprocess.run", side_effect=npm_install):
            node, executable, env = distribution.install_skills_cli(
                cli_pins, project, self.fx.root / "verified-cli")
        self.assertEqual(len(calls), 1)
        argv, cwd, npm_env = calls[0]
        self.assertNotEqual(Path(argv[0]), fake_npm.resolve())
        self.assertNotEqual(cwd, project)
        self.assertIn("--ignore-scripts", argv)
        self.assertIn("--registry=https://registry.npmjs.org", argv)
        npm_configs = [Path(arg.split("=", 1)[1]) for arg in argv
                       if arg.startswith(("--userconfig=", "--globalconfig="))]
        self.assertEqual(len(set(npm_configs)), 2)
        self.assertTrue(all(path.read_text(encoding="utf-8").strip() == "" for path in npm_configs))
        self.assertNotIn(str(project / "node_modules/.bin"), npm_env["PATH"])
        self.assertTrue(node.is_file())
        self.assertTrue(executable.is_file())
        self.assertNotIn(str(project), env["PATH"])
        cli_pins["packages"]["skills"]["integrity"] = "sha512-" + base64.b64encode(
            hashlib.sha512(b"different artifact").digest()).decode()
        with patch("distribution.urllib.request.urlopen", return_value=Response(artifact)), \
             patch("distribution.subprocess.run") as run:
            with self.assertRaisesRegex(distribution.DistributionError, "integrity mismatch"):
                distribution.install_skills_cli(cli_pins, project, self.fx.root / "rejected-cli")
            run.assert_not_called()

    def _source_project(self, name: str) -> tuple[Path, str]:
        source = self.fx.git_project(self.fx.root / name)
        skill = source / "skill/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("---\nname: demo\n---\n", encoding="utf-8")
        self.fx.run(["git", "-C", str(source), "add", "skill/SKILL.md"])
        self.fx.run(["git", "-C", str(source), "commit", "-qm", "skill source"])
        commit = self.fx.run(["git", "-C", str(source), "rev-parse", "HEAD"]).stdout.strip()
        return source, commit

    @staticmethod
    def _skill_manifest(source: Path, commit: str, skill: str = "demo") -> str:
        return (
            "skills:\n"
            f"  {skill}:\n"
            f"    source: \"{source}\"\n"
            f"    revision: \"{commit}\"\n"
            f"    skill: {skill}\n"
            "    role: fixture\n"
            "    required: false\n"
        )

    def test_reject_mismatched_source(self) -> None:
        marker = self.fx.root / "source-helper-ran"
        source = self.fx.make_untrusted_source(marker)
        wrong_commit = "0" * 40

        cache = self.fx.cache / "karband/band"
        cache.mkdir(parents=True)
        old_launcher = cache / "karband"
        old_launcher.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        old_launcher.chmod(0o755)
        installed = self.fx.prefix / "bin/karband"
        installed.parent.mkdir(parents=True)
        installed.symlink_to(old_launcher)
        cache_sentinel = cache / "client-state"
        cache_sentinel.write_text("preserve\n", encoding="utf-8")

        self_install = self.fx.run(
            ["bash", "-s", "--", "--source", str(source), "--ref", "main",
             "--expected-commit", wrong_commit, "--prefix", str(self.fx.prefix)],
            cwd=self.fx.root,
            input=(ROOT / "karband").read_text(encoding="utf-8"),
        )
        self.assertNotEqual(self_install.returncode, 0)
        self.assertIn("mismatch", self_install.stderr.lower())
        self.assertFalse(marker.exists(), "unverified source helper ran during self-install")
        self.assertEqual(cache_sentinel.read_text(encoding="utf-8"), "preserve\n")
        self.assertEqual(installed.resolve(), old_launcher)
        self.assertEqual(list((self.fx.cache / "karband").glob("kit.*")), [])

        client = self.fx.git_project(self.fx.root / "upgrade-client")
        installed_band = self.fx.run(
            [str(ROOT / "_band/scripts/install-band.sh"), "--skip-prepare", str(client)]
        )
        self.assertEqual(installed_band.returncode, 0, installed_band.stderr)
        before = (client / "README.md").read_bytes()
        upgrade = self.fx.run(
            [str(ROOT / "karband"), "upgrade", "--source", str(source)],
            cwd=client,
        )
        self.assertNotEqual(upgrade.returncode, 0)
        self.assertIn("unknown argument --source", upgrade.stderr)
        self.assertFalse(marker.exists(), "unverified upgrade helper ran")
        self.assertEqual((client / "README.md").read_bytes(), before)
        self.assertTrue((client / "band").is_file())
        shutil.rmtree(cache)
        installed.unlink()
        launcher = self.fx.install_launcher()
        cache = self.fx.cache / "karband/band"
        modified_marker = self.fx.root / "modified-cache-helper-ran"
        helper = cache / "_band/scripts/install-user-completion.sh"
        helper_path = "_band/scripts/install-user-completion.sh"
        original_helper = self.fx.run(
            ["git", "-C", str(cache), "show", f"HEAD:{helper_path}"]
        ).stdout

        for flag, clear in (("--assume-unchanged", "--no-assume-unchanged"),
                            ("--skip-worktree", "--no-skip-worktree")):
            self.fx.run(["git", "-C", str(cache), "update-index", "--no-assume-unchanged", "--", helper_path])
            self.fx.run(["git", "-C", str(cache), "update-index", "--no-skip-worktree", "--", helper_path])
            helper.write_text(original_helper, encoding="utf-8")
            helper.write_text(f"#!/bin/sh\nprintf executed > '{modified_marker}'\n", encoding="utf-8")
            helper.chmod(0o755)
            self.fx.run(["git", "-C", str(cache), "update-index", flag, "--", helper_path])
            if flag == "--assume-unchanged":
                status = self.fx.run(["git", "-C", str(cache), "status", "--porcelain"]).stdout
                self.assertEqual(status, "", f"fixture flag did not hide its edit: {flag}")

            client = self.fx.git_project(self.fx.root / f"modified-cache-client-{flag[2:]}")
            direct = self.fx.run([str(launcher)], cwd=client)
            self.assertNotEqual(direct.returncode, 0)
            self.assertIn("cached release", direct.stderr)
            self.assertFalse(modified_marker.exists())

        bootstrap = self.fx.run(
            ["bash", str(cache / "_band/scripts/karband-bootstrap.sh")], cwd=client,
            env=self.fx.env | {"KARBAND_ROOT": str(cache)},
        )
        self.assertNotEqual(bootstrap.returncode, 0)
        self.assertIn("cached release", bootstrap.stderr)
        self.assertFalse(modified_marker.exists())

    def test_source_approval_before_fetch(self) -> None:
        project = self.fx.git_project(self.fx.root / "advisory-client")
        with patch("distribution.approve_sources", side_effect=AssertionError("unexpected source access")), \
             patch("distribution.install_skills_cli", side_effect=AssertionError("unexpected installer")):
            self.assertEqual(distribution.prepare(project, project / "missing", project / "missing"), 0)

    def test_mandatory_failure_propagates(self) -> None:
        kit = self.fx.root / "failing-kit"
        cloned = self.fx.run(["git", "clone", "--no-hardlinks", "--local", str(ROOT), str(kit)])
        self.assertEqual(cloned.returncode, 0, cloned.stderr)
        self.fx.run(["git", "-C", str(kit), "config", "user.name", "Client Test"])
        self.fx.run(["git", "-C", str(kit), "config", "user.email", "client@example.invalid"])
        prepare_script = kit / "_band/skills/prepare-skills.sh"
        prepare_script.write_text("#!/bin/sh\necho fixture failure >&2\nexit 47\n", encoding="utf-8")
        prepare_script.chmod(0o755)
        self.fx.run(["git", "-C", str(kit), "add", "_band/skills/prepare-skills.sh"])
        self.fx.run(["git", "-C", str(kit), "commit", "-qm", "failing prepare fixture"])

        client = self.fx.git_project(self.fx.root / "install-client")
        install = self.fx.run(
            [str(kit / "_band/scripts/install-band.sh"), "--force", str(client)]
        )
        self.assertEqual(install.returncode, 0, install.stderr)
        self.assertNotIn("fixture failure", install.stderr)

        bootstrap_client = self.fx.git_project(self.fx.root / "bootstrap-client")
        bootstrap = self.fx.run(
            ["bash", str(kit / "_band/scripts/karband-bootstrap.sh")], cwd=bootstrap_client,
            env=self.fx.env | {"KARBAND_ROOT": str(kit), "KARBAND_INSTALL_FLAGS": "--force"},
        )
        self.assertEqual(bootstrap.returncode, 0, bootstrap.stderr)
        self.assertNotIn("fixture failure", bootstrap.stderr)

        upgrade_client = self.fx.git_project(self.fx.root / "upgrade-failure-client")
        upgrade = self.fx.run(
            [str(kit / "_band/scripts/upgrade-band.sh"), "--prepare"],
            cwd=upgrade_client,
        )
        self.assertNotEqual(upgrade.returncode, 0, "upgrade reported success after prepare failed")
        self.assertIn("fixture failure", upgrade.stderr)
        self.assertNotIn("upgrade-band: refreshed", upgrade.stdout)

    def test_tag_resolution_and_approval_follow_the_exact_commit(self) -> None:
        project = self.fx.git_project(self.fx.root / "tag-client")
        with patch("distribution.resolve_tag", side_effect=AssertionError("unexpected tag lookup")):
            self.assertEqual(distribution.prepare(project, project / "missing", project / "missing"), 0)


if __name__ == "__main__":
    unittest.main()
