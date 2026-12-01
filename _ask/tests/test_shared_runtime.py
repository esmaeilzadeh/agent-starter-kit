"""Two projects share defaults without sharing their state or customizations."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parents[2]


class SharedRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='askit-shared-')
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        bindir = self.base / 'bin'
        bindir.mkdir()
        (bindir / 'askit').symlink_to(ROOT / 'askit')
        self.env = dict(os.environ, PATH=str(bindir) + os.pathsep + os.environ['PATH'],
                        XDG_CONFIG_HOME=str(self.base / 'config'), PYTHONDONTWRITEBYTECODE='1')
        for key in ('ASK_ROOT', 'ASK_RUNTIME', 'ASK_WORK_ID', 'ASKIT_TRANSACTION_ACTIVE'):
            self.env.pop(key, None)

    def git(self, root, *args):
        return subprocess.check_output(['git', '-C', str(root), *args], text=True).strip()

    def client(self, name='client'):
        root = self.base / name
        root.mkdir()
        self.git(root, 'init', '-q', '-b', 'develop')
        self.git(root, 'config', 'user.email', 'fixture@example.invalid')
        self.git(root, 'config', 'user.name', 'Fixture')
        (root / 'README.md').write_text('Client project\n')
        self.git(root, 'add', '.')
        self.git(root, 'commit', '-qm', 'initial')
        return root

    def run_askit(self, root, *args, success=True, env=None):
        result = subprocess.run([str(ROOT / 'askit'), *args], cwd=root,
                                env=env or self.env, capture_output=True, text=True, timeout=60)
        if success:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def install(self, root):
        return self.run_askit(root, 'install', '--skip-prepare', str(root))

    def trust(self, root):
        code = '''import importlib.util,sys
from pathlib import Path
spec=importlib.util.spec_from_file_location('trust',sys.argv[1]);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
root=Path(sys.argv[2]);path,_=m._record_paths(root)
m._store(path/'trust.json',{'schema':'askit-project-trust/v1','root':str(root),'digest':m.identity(root)['digest']})'''
        subprocess.run(['python3', '-c', code, str(ROOT / '_ask/scripts/launcher-trust.py'), str(root)],
                       env=self.env, check=True)

    def test_explicit_opt_in_and_minimal_portable_layout(self):
        root = self.client('spaces in client')
        self.run_askit(root, 'session', success=False)
        self.assertFalse((root / '.ask').exists())
        self.install(root)
        self.assertFalse((root / '_ask').exists())
        self.assertFalse((root / '.agents/ask').exists())
        self.assertFalse(list(root.rglob('*.py')))
        for file in ('AGENTS.md', '.agents/skills/kit-00-explore/SKILL.md', '.codex/agents/kit-00-explore.toml'):
            text = (root / file).read_text()
            self.assertIn('askit ', text)
            self.assertNotIn(str(ROOT), text)
        self.assertEqual(len((root / 'AGENTS.md').read_text().splitlines()), 3)

        (root / 'nested').mkdir()
        context = self.run_askit(root / 'nested', 'session').stdout
        self.assertIn(str(root), context)
        self.assertIn(str(ROOT), context)
        self.assertIn('askit access-check', context)
        review = self.run_askit(root, 'stage', '07-review').stdout
        self.assertIn('askit model decision resolve', review)
        self.assertNotIn('python3 ', review)
        other = self.client('unbound')
        self.run_askit(other, 'session', success=False)
        self.assertFalse((other / 'AGENTS.md').exists())

    def test_start_work_help_leaves_untrusted_client_unchanged(self):
        root = self.client()
        self.install(root)
        before = self.git(root, 'status', '--porcelain', '--branch')
        for command in ('start-work', 'start'):
            result = self.run_askit(root, command, '--help')
            self.assertIn('Usage: askit start-work <work-id>', result.stdout)
        self.assertEqual(self.git(root, 'status', '--porcelain', '--branch'), before)
        self.assertFalse(self.git(root, 'branch', '--list', 'agent/--help'))
        self.assertFalse((root / 'work/--help').exists())

    def test_client_wrapper_guides_missing_install_and_forwards_arguments(self):
        root = self.client()
        self.install(root)
        wrapper = root / 'ask'
        isolated = self.base / 'isolated-bin'
        isolated.mkdir()
        (isolated / 'sh').symlink_to(shutil.which('sh'))
        env = dict(self.env, PATH=str(isolated))
        missing = subprocess.run([str(wrapper), 'status'], cwd=root, env=env,
                                 capture_output=True, text=True, timeout=10)
        self.assertEqual(missing.returncode, 127)
        self.assertEqual(missing.stdout, '')
        self.assertIn('This repository requires AskIt', missing.stderr)
        self.assertIn('https://github.com/esmaeilzadeh/agent-starter-kit#install-askit', missing.stderr)
        self.assertIn('rerun ./ask', missing.stderr)
        installed = isolated / 'askit'
        installed.write_text("#!/bin/sh\nprintf '%s\\n' \"$@\"\nexit 23\n")
        installed.chmod(0o755)
        forwarded = subprocess.run([str(wrapper), 'one argument', '', '*.py', '--flag'],
                                   cwd=root, env=env, capture_output=True, text=True, timeout=10)
        self.assertEqual(forwarded.returncode, 23)
        self.assertEqual(forwarded.stdout, 'one argument\n\n*.py\n--flag\n')
        self.assertEqual(forwarded.stderr, '')

    def test_cloned_old_wrapper_upgrades_without_overwriting_client_edits(self):
        root = self.client()
        self.install(root)
        self.git(root, 'add', '.')
        self.git(root, 'commit', '-qm', 'bind client')
        clone = self.base / 'cloned-client'
        self.git(ROOT, 'clone', '-q', str(root), str(clone))
        wrapper = clone / 'ask'
        wrapper.write_text('#!/usr/bin/env sh\n# AskIt shared binding.\nexec askit "$@"\n')
        self.run_askit(clone, 'upgrade')
        self.assertIn('This repository requires AskIt', wrapper.read_text())
        prior = wrapper.read_bytes() + b'# Client customization\n'
        wrapper.write_bytes(prior)
        self.run_askit(clone, 'upgrade', success=False)
        self.assertEqual(wrapper.read_bytes(), prior)

    def test_two_clients_keep_independent_flows_skills_and_model_mappings(self):
        clients = [self.client('one'), self.client('two')]
        for index, root in enumerate(clients):
            self.install(root)
            local = root / '.agents/ask.local'
            (local / 'session.md').write_text(f'Client {index} flow customization\n')
            (local / 'stages').mkdir()
            (local / 'stages/00-explore.md').write_text(f'Client {index} exploration\n')
            (local / 'policies').mkdir()
            (local / 'policies/workflow.md').write_text(f'Client {index} policy\n')
            (local / 'bindings/models.yaml').write_text(f'codex:\n  roles:\n    thinking: project-{index}-model\n')
            skill = local / 'skills/custom/SKILL.md'
            skill.parent.mkdir()
            skill.write_text(f'Client {index} skill\n')
            extension = local / 'skills/kit-00-explore/SKILL.md'
            extension.parent.mkdir()
            extension.write_text(f'Client {index} skill additions\n')
            self.trust(root)
            self.run_askit(root, 'sync')
            model = (root / '.codex/agents/kit-00-explore.toml').read_text()
            self.assertIn(f'project-{index}-model', model)
            self.assertIn('.agents/ask.local/skills/custom/SKILL.md',
                          (root / '.agents/skills/custom/SKILL.md').read_text())
            stage = self.run_askit(root, 'stage', '00-explore').stdout
            self.assertIn(f'Client {index} exploration', stage)
            self.assertIn(f'Client {index} skill additions', stage)
            self.assertIn('askit stage 00-explore', (root / '.agents/skills/kit-00-explore/SKILL.md').read_text())
            self.assertIn('Explore', stage)
            shadow = root / '.agents/ask/stages/00-explore.md'
            shadow.parent.mkdir(parents=True)
            shadow.write_text('REPLACEMENT KIT SKILL\n')
            self.assertNotIn('REPLACEMENT KIT SKILL', self.run_askit(root, 'stage', '00-explore').stdout)
        with ThreadPoolExecutor() as pool:
            sessions = list(pool.map(lambda r: self.run_askit(r, 'session').stdout, clients))
        for index, text in enumerate(sessions):
            self.assertIn(f'Client {index} flow customization', text)
            self.assertNotIn(f'Client {1-index} flow customization', text)
            self.assertIn(str(clients[index] / '.agents/ask.local/policies/workflow.md'), text)
            self.assertIn(str(ROOT / '_ask/policies/workflow.md'), text)

    def test_shared_commands_select_client_and_ignore_stale_roots(self):
        root = self.client()
        other = self.client('other')
        self.install(root)
        (root / 'app.py').write_text('def total(a, b): return a + b\n')
        (root / 'tests').mkdir()
        (root / 'tests/test_app.py').write_text('import unittest\nfrom app import total\nclass AppTest(unittest.TestCase):\n def test_total(self): self.assertEqual(total(2, 3), 5)\n')
        plan = root / '.agents/verification.yaml'
        plan.write_text('schema: ask-checkplan/v1\nno_production_datastore: true\nadapters: []\nchecks:\n'
                        '  - id: client-root\n    tier: mandatory\n'
                        '    command: "test -f README.md && test ! -d _ask && test -n \\"$ASK_RUNTIME\\""\n')
        plan.write_text(plan.read_text() + '  - id: client-tests\n    tier: mandatory\n    command: python3 -m unittest discover -s tests\n')
        self.git(root, 'add', '.')
        self.git(root, 'commit', '-qm', 'bind')
        self.trust(root)
        env = dict(self.env, ASK_ROOT=str(other), ASK_RUNTIME=str(other))
        status = self.run_askit(root, 'status', '--json', env=env)
        self.assertEqual(json.loads(status.stdout)['default_branch'], 'develop')
        self.run_askit(root, 'refs', '--help')
        self.run_askit(root, 'model', '--help')
        self.run_askit(root, 'inner-loop', '--help')
        self.run_askit(root, 'verify')
        self.assertTrue((root / 'verification-result.json').exists())
        self.assertFalse((other / 'verification-result.json').exists())
        (root / 'app.py').write_text('def total(a, b): return a - b\n')
        self.trust(root)
        failed = self.run_askit(root, 'verify', success=False)
        self.assertIn('required candidate verification failed', failed.stderr)

    def test_hooks_load_shared_context_and_fail_closed(self):
        root = self.client()
        self.install(root)
        for runtime in ('cursor', 'codex'):
            result = self.run_askit(root, 'session', '--runtime', runtime)
            payload = json.loads(result.stdout)
            context = payload['additional_context'] if runtime == 'cursor' else payload['hookSpecificOutput']['additionalContext']
            self.assertIn('AskIt session instructions', context)
        (root / '.ask/binding.json').write_text('{"schema":"future"}')
        self.run_askit(root, 'session', success=False)

    def test_safe_legacy_migration_preserves_customizations(self):
        root = self.client()
        (root / '_ask/scripts').mkdir(parents=True)
        stock = ROOT / '_ask/scripts/access-check.sh'
        shutil.copy2(stock, root / '_ask/scripts/access-check.sh')
        (root / '_ask/scripts/custom.py').write_text('client code\n')
        (root / '_ask/policies').mkdir()
        (root / '_ask/policies/workflow.md').write_text('My flow\n')
        (root / '_ask/policies/delegation.md').write_text('My delegation additions\n')
        shutil.copy2(ROOT / 'ask', root / 'ask')
        self.install(root)
        self.assertFalse((root / '_ask/scripts/access-check.sh').exists())
        self.assertEqual((root / '_ask/scripts/custom.py').read_text(), 'client code\n')
        self.assertEqual((root / '.agents/ask.local/policies/workflow.md').read_text(), 'My flow\n')
        before = (root / '.agents/ask.local/policies/workflow.md').read_bytes()
        self.install(root)
        self.assertEqual((root / '.agents/ask.local/policies/workflow.md').read_bytes(), before)
        self.git(root, 'add', '.')
        self.git(root, 'commit', '-qm', 'migrate client policy additions')
        code = '''from pathlib import Path
import sys
from verification.traceability.contracts import policy_digest
from verification.traceability.evidence import policy_digest_at
root = Path(sys.argv[1])
assert policy_digest(root) == policy_digest_at(root, 'HEAD'), 'retained legacy policy shadows the shared default'
'''
        result = subprocess.run(['python3', '-c', code, str(root)], capture_output=True, text=True,
                                env=dict(self.env, ASK_RUNTIME=str(ROOT), PYTHONPATH=str(ROOT / '.agents/ask')))
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_unbinding_preserves_client_instructions_settings_and_hooks(self):
        root = self.client()
        (root / 'AGENTS.md').write_text('Client instruction\n')
        self.install(root)
        hook = root / '.cursor/hooks.json'
        config = json.loads(hook.read_text())
        config['hooks']['sessionStart'].append({'command': 'client-hook'})
        hook.write_text(json.dumps(config))
        self.trust(root)
        self.run_askit(root, 'unbind')
        self.assertFalse((root / '.ask/binding.json').exists())
        self.assertFalse((root / 'ask').exists())
        self.assertIn('Client instruction', (root / 'AGENTS.md').read_text())
        self.assertNotIn('askit session', (root / 'AGENTS.md').read_text())
        self.assertTrue((root / '.agents/ask.local/bindings/models.yaml').exists())
        self.assertEqual(json.loads(hook.read_text())['hooks']['sessionStart'], [{'command': 'client-hook'}])
        self.run_askit(root, 'session', success=False)

    def test_failed_install_is_atomic_and_edited_binding_is_protected(self):
        root = self.client()
        (root / 'AGENTS.md').write_text('<!-- BEGIN AskIt workflow -->\n')
        self.run_askit(root, 'install', '--skip-prepare', str(root), success=False)
        self.assertFalse((root / '.ask/binding.json').exists())
        (root / 'AGENTS.md').write_text('Client instructions\n')
        self.install(root)
        adapter = root / '.agents/skills/kit-00-explore/SKILL.md'
        adapter.write_text(adapter.read_text() + 'edited\n')
        prior = adapter.read_bytes()
        self.run_askit(root, 'upgrade', success=False)
        self.assertEqual(adapter.read_bytes(), prior)

    def test_linked_worktree_and_source_product_use_external_runtime(self):
        root = self.client()
        self.install(root)
        self.git(root, 'add', '.')
        self.git(root, 'commit', '-qm', 'binding')
        linked = self.base / 'linked worktree'
        self.git(root, 'worktree', 'add', '-qb', 'linked', str(linked), 'HEAD')
        context = self.run_askit(linked, 'session').stdout
        self.assertIn('Client root: ' + str(linked), context)
        source = self.base / 'source-product'
        self.git(ROOT, 'clone', '-q', '--shared', str(ROOT), str(source))
        preserved = {name: (source / name).read_bytes() for name in (
            'ask', '_ask/scripts/install-kit.sh', '.agents/ask/stages/00-explore.md',
            '.agents/skills/kit-00-explore/SKILL.md')}
        self.install(source)
        for name, content in preserved.items():
            self.assertEqual((source / name).read_bytes(), content)
        self.assertIn('editable product code', self.run_askit(source, 'session').stdout)

    def test_client_orchestration_uses_shared_tools_and_private_verifier_pin(self):
        root = self.client()
        self.install(root)
        self.git(root, 'checkout', '-qb', 'agent/demo')
        graph = root / 'work/demo/inner-loop/tasks.yaml'
        graph.parent.mkdir(parents=True)
        graph.write_text('schema: ask-inner-loop-tasks/v1\nwork_id: demo\ntasks:\n'
                         '  - id: build\n    depends_on: []\n    owned_paths: [src/**]\n')
        helper = ROOT / '_ask/tests/traceability_support.py'
        subprocess.run(['python3', str(helper), 'seed', str(root), 'demo'], check=True, env=self.env,
                       capture_output=True)
        self.git(root, 'add', '.')
        self.git(root, 'commit', '-qm', 'disposable client contract')
        subprocess.run(['python3', str(helper), 'accept', str(root), 'demo'], check=True, env=self.env,
                       capture_output=True)
        self.trust(root)
        self.run_askit(root, 'model', 'validate', '--work-id', 'demo')
        resolved = self.run_askit(root, 'model', 'decision', 'resolve', '--work-id', 'demo', '--stage', '00-explore')
        self.assertTrue(resolved.stdout.strip())
        self.run_askit(root, 'inner-loop', 'validate', 'demo')
        self.run_askit(root, 'inner-loop', 'cas-init', 'demo')
        self.run_askit(root, 'inner-loop', 'spawn-writer', 'demo', 'build')
        pins = list((root / '.git/askit-verifiers').glob('*.json'))
        self.assertEqual(len(pins), 1)
        self.assertIn('.agents/ask/verification/run.py', json.loads(pins[0].read_text()))
        self.assertTrue((root / 'work/demo/inner-loop/state.json').exists())
        self.assertFalse((root / '_ask').exists())
