"""Repository verification retains execution evidence across output-only commits."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SOURCE = Path(__file__).resolve().parents[2]


class VerificationStateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.git('init', '-q', '-b', 'develop')
        self.git('config', 'user.name', 'Fixture')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.put('.gitignore', 'calls.log\nverification-result.json\n')
        self.put('.agents/verification.yaml', 'schema: band-checkplan/v1\n'
                 'no_production_datastore: true\nchecks:\n'
                 '  - id: behavior\n    command: python3 check.py\n')
        self.put('app.py', 'VALUE = 1\n')
        self.put('check.py', "from pathlib import Path\nfrom app import VALUE\n"
                 "with Path('calls.log').open('a') as log: log.write('run\\n')\n"
                 'assert VALUE == 1\n')
        self.commit('source')

    def put(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root, text=True).strip()

    def commit(self, message):
        self.git('add', '.')
        self.git('commit', '-qm', message)
        return self.git('rev-parse', 'HEAD')

    def verify(self, *args, status=0):
        env = {k: v for k, v in os.environ.items() if not k.startswith('ASK_')
               and k not in {'VERIFY_JSON', 'VERIFY_OUT_DIR'}}
        env['BAND_ROOT'] = str(self.root)
        result = subprocess.run([str(SOURCE / 'band'), 'verify', *args], cwd=self.root,
                                env=env, text=True, capture_output=True)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return json.loads((self.root / 'verification-result.json').read_text())

    def calls(self):
        return len((self.root / 'calls.log').read_text().splitlines())

    def test_log_commit_retains_result_and_original_execution_revision(self):
        original = self.verify()
        self.put('work/w/traceability/run.log', 'stored output\n')
        self.put('work/w/verification.json', json.dumps(original))
        self.commit('retain logs')
        self.assertEqual(self.verify(), original)
        self.assertEqual(self.calls(), 1)
        self.git('rm', 'work/w/traceability/run.log')
        self.commit('remove stored log')
        self.assertEqual(self.verify(), original)
        self.assertEqual(self.calls(), 1)
        self.verify('--fresh')
        self.assertEqual(self.calls(), 2)

    def test_failed_checks_stay_failed_after_log_commit(self):
        self.put('app.py', 'VALUE = 2\n')
        self.commit('broken source')
        original = self.verify(status=1)
        self.put('work/w/traceability/run.log', 'failure output\n')
        self.commit('store failure log')
        self.assertEqual(self.verify(status=1), original)
        self.assertEqual(self.calls(), 1)

    def test_source_tests_config_and_contract_changes_invalidate_result(self):
        self.verify()
        for i, name in enumerate(('app.py', 'check.py', '.agents/verification.yaml',
                                  'specs/current/w.md', 'work/w/plan.md'), 2):
            path = self.root / name
            previous = path.read_text() if path.exists() else ''
            self.put(name, previous + '\n# changed input\n')
            sha = self.commit('change ' + name)
            self.assertEqual(self.verify()['commit_sha'], sha)
            self.assertEqual(self.calls(), i)

    def test_dirty_source_and_code_inside_report_directory_invalidate_result(self):
        self.verify()
        self.put('app.py', 'VALUE = 2\n')
        self.verify(status=1)
        self.assertEqual(self.calls(), 2)
        self.put('app.py', 'VALUE = 1\n')
        self.put('work/w/traceability/helper.py', 'VALUE = 1\n')
        sha = self.commit('source inside report directory')
        self.assertEqual(self.verify()['commit_sha'], sha)
        self.assertEqual(self.calls(), 3)

    def test_incomplete_or_legacy_report_runs_checks(self):
        original = self.verify()
        original.pop('input_identity', None)
        self.put('verification-result.json', json.dumps(original))
        self.verify()
        self.assertEqual(self.calls(), 2)

    def test_executable_and_symlink_outputs_are_inputs(self):
        self.verify()
        output = self.put('work/w/traceability/helper.log', 'source\n')
        output.chmod(0o755)
        self.commit('executable with log suffix')
        self.verify()
        self.assertEqual(self.calls(), 2)
        output.unlink()
        output.symlink_to('../../../app.py')
        self.commit('symlink with log suffix')
        self.verify()
        self.assertEqual(self.calls(), 3)


if __name__ == '__main__':
    unittest.main()
