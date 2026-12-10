"""Disposable client and runtime fixtures for client security journeys."""

from __future__ import annotations

import os
import json
import pty
import select
import subprocess
import tempfile
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class ClientFixture:
    def __init__(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="band-client-")
        self.root = Path(self._tmp.name)
        self.home = self.root / "home"
        self.config = self.root / "config"
        self.cache = self.root / "cache"
        self.prefix = self.root / "prefix"
        self.tmp = self.root / "tmp"
        for path in (self.home, self.config, self.cache, self.prefix, self.tmp):
            path.mkdir()
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        (self.bin / 'karband').symlink_to(ROOT / 'karband')
        self.env = {
            "PATH": str(self.bin) + os.pathsep + os.environ.get("PATH", "/usr/bin:/bin"),
            "LANG": "C.UTF-8",
            "LC_ALL": "C.UTF-8",
            "TZ": "UTC",
            "PYTHONDONTWRITEBYTECODE": "1",
            "HOME": str(self.home),
            "TMPDIR": str(self.tmp),
            "XDG_CONFIG_HOME": str(self.config),
            "XDG_CACHE_HOME": str(self.cache),
            "XDG_DATA_HOME": str(self.cache),
            "KARBAND_PREFIX": str(self.prefix),
            "KARBAND_SKIP_COMPLETION_INSTALL": "1",
            "SKIP_INSTALL": "1",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_COUNT": "3",
            "GIT_CONFIG_KEY_0": "init.defaultBranch",
            "GIT_CONFIG_VALUE_0": "main",
            "GIT_CONFIG_KEY_1": "user.name",
            "GIT_CONFIG_VALUE_1": "Client Test",
            "GIT_CONFIG_KEY_2": "user.email",
            "GIT_CONFIG_VALUE_2": "client@example.invalid",
        }

    def close(self) -> None:
        self._tmp.cleanup()

    def run(self, argv: list[str], *, cwd: Path | None = None,
            env: dict[str, str] | None = None, input: str | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            argv,
            cwd=cwd or ROOT,
            env=env or self.env,
            input=input,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=60,
        )

    def run_tty(self, argv: list[str], *, cwd: Path, env: dict[str, str],
                input: str) -> subprocess.CompletedProcess[str]:
        master, slave = pty.openpty()
        process = subprocess.Popen(argv, cwd=cwd, env=env, stdin=slave, stdout=slave, stderr=slave,
                                   close_fds=True)
        os.close(slave)
        os.write(master, input.encode())
        output = bytearray()
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            ready, _, _ = select.select([master], [], [], 0.1)
            if ready:
                try:
                    output.extend(os.read(master, 65536))
                except OSError:
                    break
            if process.poll() is not None and not ready:
                break
        if process.poll() is None:
            process.kill()
            raise subprocess.TimeoutExpired(argv, 60, output=bytes(output))
        process.wait()
        os.close(master)
        text = output.decode(errors="replace")
        return subprocess.CompletedProcess(argv, process.returncode, text, text)

    def git_project(self, path: Path) -> Path:
        path.mkdir(parents=True, exist_ok=True)
        self.run(["git", "init", "-q", str(path)])
        self.run(["git", "-C", str(path), "config", "user.name", "Client Test"])
        self.run(["git", "-C", str(path), "config", "user.email", "client@example.invalid"])
        (path / "README.md").write_text("client-owned\n", encoding="utf-8")
        self.run(["git", "-C", str(path), "add", "README.md"])
        self.run(["git", "-C", str(path), "commit", "-qm", "initial client"])
        return path

    def install_launcher(self) -> Path:
        revision = self.run(["git", "rev-parse", "HEAD"], cwd=ROOT).stdout.strip()
        proc = self.run(
            ["bash", "-s", "--", "--source", str(ROOT), "--ref", revision,
             "--prefix", str(self.prefix)],
            cwd=self.root,
            input=(ROOT / "karband").read_text(encoding="utf-8"),
        )
        if proc.returncode:
            raise AssertionError(f"launcher install failed: {proc.stderr}")
        return self.prefix / "bin" / "karband"

    def make_untrusted_source(self, marker: Path) -> Path:
        source = self.git_project(self.root / "untrusted-band")
        karband = source / "karband"
        karband.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        karband.chmod(0o755)
        helper = source / "_band/scripts/install-user-completion.sh"
        helper.parent.mkdir(parents=True, exist_ok=True)
        helper.write_text(
            "#!/bin/sh\nprintf executed > \"$KARBAND_TEST_MARKER\"\n", encoding="utf-8"
        )
        helper.chmod(0o755)
        migrate = source / "_band/scripts/copy-project-config.sh"
        migrate.write_text(
            "#!/bin/sh\nprintf executed > \"$KARBAND_TEST_MARKER\"\n", encoding="utf-8"
        )
        migrate.chmod(0o755)
        self.run(["git", "-C", str(source), "add", "karband", "_band"])
        self.run(["git", "-C", str(source), "commit", "-qm", "untrusted source"])
        return source

    def fake_model_runtime(self, *, identity: str = "gpt-6.1-sol",
                           models: list[str] | None = None,
                           can_switch: bool = False) -> tuple[Path, Path, Path]:
        adapter = self.root / "fake-model-runtime.py"
        log = self.root / "model-runtime.jsonl"
        config = self.root / "model-runtime.json"
        config.write_text(json.dumps({
            "identity": identity,
            "models": models or ["gpt-6.1-sol", "gpt-6-luna", "gpt-6-astra"],
            "can_switch": can_switch,
        }), encoding="utf-8")
        adapter.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, sys\n"
            "request = json.load(sys.stdin)\n"
            "with open(os.environ['BAND_MODEL_RUNTIME_CONFIG'], encoding='utf-8') as f: "
            "config = json.load(f)\n"
            "with open(os.environ['BAND_MODEL_RUNTIME_LOG'], 'a', encoding='utf-8') as f:\n"
            "    f.write(json.dumps(request) + '\\n')\n"
            "action = request['action']\n"
            "response = {'models': config['models'], 'authenticated': True, "
            "'access_verified': True} if action == 'catalog' else "
            "({'model': config['identity'], 'switch_supported': config['can_switch']} if action == 'identity' else "
            "({'supported': config['can_switch'], 'model': request.get('model')} if action == 'switch' else {}))\n"
            "print(json.dumps(response))\n",
            encoding="utf-8",
        )
        adapter.chmod(0o755)
        return adapter, log, config
