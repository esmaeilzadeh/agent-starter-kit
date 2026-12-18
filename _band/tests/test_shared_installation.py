"""Shared installation updates affect both clients without rewriting either."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


class SharedInstallationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='karband-installation-')
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.env = dict(os.environ, HOME=str(self.base / 'home'),
                        XDG_DATA_HOME=str(self.base / 'data with spaces'),
                        XDG_CONFIG_HOME=str(self.base / 'config'),
                        PYTHONDONTWRITEBYTECODE='1', GIT_CONFIG_GLOBAL=os.devnull,
                        KARBAND_BUILD_CACHE=os.environ.get('KARBAND_BUILD_CACHE',
                            str(Path.home() / '.cache/karband/build')))
        for key in ('BAND_ROOT', 'BAND_RUNTIME', 'KARBAND_TRANSACTION_ACTIVE', 'BAND_WORK_ID'):
            self.env.pop(key, None)
        self.source = self.base / 'source'
        self.run_cmd(['git', 'clone', '-q', '--no-hardlinks', str(ROOT), str(self.source)])
        self.run_cmd(['git', 'config', 'user.name', 'Fixture'], self.source)
        self.run_cmd(['git', 'config', 'user.email', 'fixture@example.invalid'], self.source)
        self.launcher = self.base / 'home/.local/bin/karband'
        self.cache = self.base / 'data with spaces/karband/band'

    def run_cmd(self, argv, cwd=None, success=True, env=None, timeout=180):
        result = subprocess.run(list(map(str, argv)), cwd=cwd or self.base,
                                env=env or self.env, text=True, capture_output=True, timeout=timeout)
        if success:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def revision(self):
        return self.run_cmd(['git', 'rev-parse', 'HEAD'], self.source).stdout.strip()

    def install(self):
        revision = self.revision()
        self.run_cmd([ROOT / 'karband', 'self-install', '--source', self.source,
                      '--ref', revision, '--expected-commit', revision])
        return revision

    def test_shared_update_lock_dirty_refusal_and_client_customizations(self):
        original_revision = self.install()
        clients = []
        for name in ('one', 'two'):
            client = self.base / name
            self.run_cmd(['git', 'init', '-q', str(client)])
            self.run_cmd([self.launcher, 'install', '--skip-prepare', client], client)
            (client / '.agents/band.local/session.md').write_text(name + ' customization\n')
            clients.append(client)
        snapshots = [{p.relative_to(c): p.read_bytes() for p in c.rglob('*')
                      if p.is_file() and '.git' not in p.relative_to(c).parts} for c in clients]
        workflow = self.source / '.agents/band/session.md'
        workflow.write_text(workflow.read_text() + '\nShared update visible\n')
        self.run_cmd(['git', 'add', '.agents/band/session.md'], self.source)
        self.run_cmd(['git', 'commit', '-qm', 'updated shared defaults'], self.source)
        update = [self.launcher, 'update', '--source', self.source,
                  '--ref', self.revision(), '--expected-commit', self.revision()]
        lock = self.base / 'data with spaces/karband/runtime.lock'
        code = 'import fcntl,sys; f=open(sys.argv[1],"w"); fcntl.flock(f,fcntl.LOCK_SH); print("locked",flush=True); sys.stdin.read()'
        holder = subprocess.Popen(['python3', '-u', '-c', code, str(lock)],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        try:
            self.assertEqual(holder.stdout.readline().strip(), 'locked')
            result = self.run_cmd(update, success=False)
            self.assertIn('in use', result.stderr)
        finally:
            holder.communicate('')
        self.run_cmd(update)
        for index, client in enumerate(clients):
            result = self.run_cmd([self.launcher, 'session'], client)
            self.assertIn('Shared update visible', result.stdout)
            self.assertIn(client.name + ' customization', result.stdout)
            self.assertEqual(snapshots[index], {p.relative_to(client): p.read_bytes()
                             for p in client.rglob('*') if p.is_file() and '.git' not in p.relative_to(client).parts})
        rollback = [self.launcher, 'update', '--source', self.source, '--ref', original_revision, '--expected-commit', original_revision]
        self.run_cmd(rollback)
        self.assertNotIn('Shared update visible', self.run_cmd([self.launcher, 'session'], clients[0]).stdout)
        self.run_cmd(update)
        default = self.cache / '.agents/band/session.md'
        default.write_text(default.read_text() + 'local edit\n')
        result = self.run_cmd(update, success=False)
        self.assertIn('modified', result.stderr)
        self.assertTrue(default.read_text().endswith('local edit\n'))

    def test_package_seeds_git_checkout_offline(self):
        if not shutil.which('dpkg-deb'):
            self.skipTest('dpkg-deb is unavailable')
        self.run_cmd(['git', 'tag', '-a', 'v99.0.0', '-m', 'fixture'], self.source)
        out = self.base / 'packages'
        self.run_cmd(['bash', self.source / '.github/scripts/build-deb.sh', 'v99.0.0', out], self.source)
        checked = self.run_cmd(
            ['bash', self.source / '.github/scripts/test-deb.sh', next(out.glob('karband_99.0.0_*.deb'))],
            timeout=900)
        print('\n'.join(checked.stdout.splitlines()[-3:]))
