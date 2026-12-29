"""Exercise a packaged Karband from real, isolated Git client repositories."""
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tomllib


base = Path(sys.argv[1])
env = {key: value for key, value in os.environ.items()
       if not key.startswith(('ASK_', 'BAND_', 'KARBAND_')) or key == 'KARBAND_PREFIX'}
failures = []
checks = 0
families = set()


def run(root, *command, status=0, contains='', input=None, **overrides):
    global checks
    checks += 1
    if command[0] == './band' and len(command) > 1:
        families.add(command[1])
    result = subprocess.run(command, cwd=root, env=env | overrides, input=input,
                            stdin=subprocess.DEVNULL if input is None else None,
                            text=True, capture_output=True, timeout=60)
    output = result.stdout + result.stderr
    correct_status = result.returncode == status if status is not None else result.returncode != 0
    if not correct_status or contains not in output or 'Traceback (most recent call last)' in output:
        failures.append(f'{" ".join(command)}: expected exit {status} and {contains!r}, '
                        f'got exit {result.returncode}\n{output.strip()}')
    return result.stdout.strip()


def expect(condition, message):
    if not condition:
        failures.append(message)


def git(root, *arguments):
    return subprocess.check_output(['git', *arguments], cwd=root, env=env, text=True).strip()


def put(root, name, content):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8')
    return path


def commit(root, message):
    git(root, 'add', '-A')
    git(root, 'commit', '-qm', message)
    return git(root, 'rev-parse', 'HEAD')


def client(name):
    root = base / name
    root.mkdir()
    git(root, 'init', '-qb', 'develop')
    git(root, 'config', 'user.name', 'Package E2E')
    git(root, 'config', 'user.email', 'package-e2e@example.invalid')
    put(root, 'README.md', 'Package E2E client\n')
    run(root, 'karband', 'install', '--dry-run', '--skip-prepare', str(root))
    expect(not (root / '.band').exists(), 'install --dry-run created a binding')
    run(root, 'karband', 'install', '--skip-prepare', str(root))
    if not (root / 'band').is_file():
        raise SystemExit('\n'.join(failures))
    return root


def ask(root, *args, **kwargs):
    return run(root, './band', *args, **kwargs)


def trust(root):
    run(root, 'script', '-qec', './band trust', '/dev/null',
        input='y\n', contains='checkout trust recorded')


root = client('commands client')
control = client('defaults control')
work = 'package-e2e'
settings = '.agents/band.local/bindings/models.yaml'
resolve = ('model', 'decision', 'resolve', '--work-id', work, '--stage', '03-spec-challenge')
expected_default = 'gpt-6-astra'

bin_dir = base / 'client-bin'
put(bin_dir, 'git-lfs', '#!/bin/sh\nexit 1\n').chmod(0o755)
env['PATH'] = str(bin_dir) + os.pathsep + env['PATH']
for key, command in (('clean', 'git-lfs clean -- %f'), ('smudge', 'git-lfs smudge -- %f'),
                     ('process', 'git-lfs filter-process')):
    git(root, 'config', f'filter.lfs.{key}', command)

ask(root, 'access-check', contains='workspace are writable')
ask(root, 'session', contains='Karband session instructions')
ask(root, 'stage', '01-grill', contains='One model decision')
ask(root, 'start-work', '--help', contains='Usage: karband start-work')
expect(git(root, 'branch', '--show-current') == 'develop', 'start-work help switched branches')
ask(root, 'check-clean', status=None, contains='trust is missing or changed')
ask(root, 'completion', 'bash', contains='complete')
ask(root, 'completion', 'zsh', contains='compdef')
run(root, 'karband', 'completion-install', contains='user completion installed')

put(root, 'specs/current/package-e2e.md', '# Fixture spec\n\n## Status\nCURRENT\n')
put(root, 'results/package-run/config.yaml', 'fixture: true\n')
module = put(root, '.agents/band.local/checks.py', 'VALUE = 1\n')
put(root, '.gitignore', (root / '.gitignore').read_text() + '\n__pycache__/\n')
commit(root, 'Bind disposable client')
trust(root)
trust(control)
for _ in range(2):
    run(root, sys.executable, '-m', 'py_compile', str(module))
    ask(root, 'check-clean', contains='clean')
module.write_text('VALUE = 2\n')
ask(root, 'check-clean', status=1, contains='trust is missing or changed')
module.write_text('VALUE = 1\n')
ask(root, 'check-clean', contains='clean')
command_help = ask(root, contains='Commands:')
advertised = set(re.findall(r'^  ([a-z][a-z-]*)\b', command_help, flags=re.M))
for group in (('refs',), ('traceability',), ('model',), ('model', 'decision'),
              ('orchestrator-handoff',), ('inner-loop',)):
    help_text = ask(root, *group, '--help', contains='usage:')
    subcommands = re.search(r'\{([a-z,-]+)\}', help_text)
    expect(subcommands is not None, f'{" ".join(group)} help omitted its subcommands')
    if subcommands:
        for subcommand in subcommands[1].split(','):
            ask(root, *group, subcommand, '--help', contains='usage:')
ask(root, 'check-clean', contains='clean')
expect(ask(root, *resolve) == expected_default, 'unexpected packaged Spec Challenge default')
ask(root, 'start-work', work, contains=f'branch=agent/{work}')
request = put(base, 'intake.json', '{}\n')
for stage in ('00-explore', '01-grill'):
    ask(root, 'stage-intake', '--stage', stage, '--work-id', work, '--request', str(request),
        contains='"disposition": "chooser"')
ask(root, 'model', 'context', '--work-id', work, '--request', str(request),
    contains='"disposition": "chooser"')
ask(root, 'model', 'validate', '--work-id', work, contains='"valid": true')
ask(root, 'model', 'admit', '--work-id', work, contains='"valid": true')
ask(root, 'model', 'show', '--work-id', work, contains='"valid": true')
ask(root, 'model', 'watch', '--once', '--work-id', work, contains='"valid": true')
ask(root, 'check-workstream', work, '--allow-dirty', status=None, contains='confirmation')
ask(root, 'confirm-intent', '--work-id', work, '--choice', 'approve')
checkpoint = ('agent-checkpoint', '--work-id', work, '--actor', 'coordinator')
summary = 'Packaged client checkpoint recovery summary\n'
ask(root, checkpoint[0], 'save', *checkpoint[1:], '--status', 'complete', input=summary)
saved = ask(root, checkpoint[0], 'read', *checkpoint[1:], contains=summary.strip())
expect('status: complete' in saved, 'packaged checkpoint read lost its status')
expect(ask(root, checkpoint[0], 'due', *checkpoint[1:],
           BAND_SUBAGENT_CHECKPOINT_INTERVAL_SECONDS='3600') == 'false',
       'packaged checkpoint was unexpectedly due under the interval override')
commit(root, 'Confirm fixture intent')
ask(root, 'check-workstream', work, contains='check-workstream: ok')
ask(root, 'status', '--work-id', work, '--json', contains=work)
ask(root, 'orchestrator-handoff', 'preflight', '--work-id', work, '--entry', 'plan',
    contains='"status": "skipped"')

section = 'codex:\n  03-spec-challenge: gpt-6.1-sol\nreasoning_effort:\n  codex:\n    03-spec-challenge: low\n'
put(root, settings, section)
put(root, '.agents/band.local/session.md', 'Package E2E session addition\n')
put(root, '.agents/band.local/stages/01-grill.md', 'Package E2E stage addition\n')
trust(root)
ask(root, 'session', contains='Package E2E session addition')
ask(root, 'stage', '01-grill', contains='Package E2E stage addition')
expect('Package E2E stage addition' not in ask(control, 'stage', '01-grill'),
       'stage addition leaked to a second client')
expect(ask(root, *resolve) == 'gpt-6.1-sol', 'project override did not replace the package default')
expect(ask(control, *resolve) == expected_default, 'project model setting leaked to a second client')
ask(control, 'model', 'decision', 'save', '--work-id', work, input=json.dumps({
    'runtime': 'codex', 'risk': 'LOW',
    'submission': {'choice': 'change', 'response': 'Use Sol high for Spec Challenge'},
    'implementation_policy': 'latest-accessible',
    'overrides': {'03-spec-challenge': {'model': 'gpt-6.1-sol', 'reasoning_effort': 'high'}},
}), contains='"reasoning_effort": "high"')
ask(control, 'sync', BAND_WORK_ID=work)
challenge_path = '.codex/agents/band-03-spec-challenge.toml'
challenge = tomllib.loads((control / challenge_path).read_text())
expect(challenge.get('model') == 'gpt-6.1-sol' and challenge.get('model_reasoning_effort') == 'high',
       'sync did not project the structured Sol/high decision')
decision = {'runtime': 'codex', 'risk': 'LOW', 'submission': 'change',
            'implementation_policy': 'latest-accessible', 'overrides': {'03-spec-challenge': 'gpt-6-luna'}}
for command in ('save', 'submit'):
    ask(root, 'model', 'decision', command, '--work-id', work, input=json.dumps(decision),
        contains='"status": "confirmed"')
ask(root, 'model', 'decision', 'show', '--work-id', work, contains='"confirmed": true')
adapter = put(base, 'model-adapter.py', '''import json, sys
request = json.load(sys.stdin)
assert request['runtime'] == 'codex'
if request['action'] == 'catalog':
    print(json.dumps({'authenticated': True, 'access_verified': True,
                      'models': ['gpt-6-luna', 'gpt-6.2-luna'],
                      'order': ['gpt-6-luna', 'gpt-6.2-luna']}))
else:
    print(json.dumps({'model': 'gpt-6.1-sol', 'switch_supported': False}))
''')
adapter_env = {'BAND_MODEL_RUNTIME_ADAPTER': shlex.join([sys.executable, str(adapter)])}
ask(root, 'model', 'decision', 'capability', '--work-id', work, contains='"catalog": "supported"',
    **adapter_env)
ask(root, 'model', 'decision', 'resolve-implementor', '--work-id', work, contains='gpt-6.2-luna',
    **adapter_env)
expect(ask(root, *resolve) == 'gpt-6-luna', 'exact workstream override did not replace project model')
ask(root, 'sync', BAND_WORK_ID=work)
agent = root / challenge_path
generated = tomllib.loads(agent.read_text(encoding='utf-8'))
expect(generated.get('model') == 'gpt-6-luna',
       f'sync generated {generated.get("model")!r} instead of workstream model gpt-6-luna')
expect(generated.get('model_reasoning_effort') == 'low', 'sync did not project the project effort')
ask(root, 'status', '--work-id', work, '--json', contains=work)
agent_bytes = agent.read_bytes()
agent.write_bytes(agent_bytes + b'\n')
ask(root, 'status', status=1, contains='trust is missing or changed')
agent.write_bytes(agent_bytes)
ask(root, 'status', '--work-id', work, '--json', contains=work)
ask(root, 'prepare', SKIP_INSTALL='1', contains='Community skills are user-managed')
put(root, '.agents/band.local/skills/manifest.yaml',
    'skills:\n  package-test:\n    source: example/package-test-skills\n'
    '    revision: v1.2.3\n'
    '    skill: package-test\n    role: package-test\n')
trust(root)
ask(root, 'prepare', SKIP_INSTALL='1', contains='Community skills are user-managed')
ask(root, 'setup', '--help', contains='human-only')
ask(root, 'ui', status=127, contains='Streamlit is unavailable')

put(root, '.band.env', 'BAND_TRACKER=github\nBAND_TRACKER_URL=https://github.com/example/project\n'
    'TRACKER_TOKEN=fixture-value\n').chmod(0o600)
ask(root, 'credentials', 'migrate', contains='credentials migrated to private storage')
expect('fixture-value' not in (root / '.band.env').read_text(), 'legacy dummy credential was retained')

ask(root, 'inner-loop', 'check-paths', '--glob', 'src/**', 'src/lib.py', contains='ok')
ask(root, 'inner-loop', 'check-paths', '--glob', 'src/**', 'outside.py', status=1, contains='reject: outside.py')
put(root, f'work/{work}/inner-loop/tasks.yaml',
    f'schema: band-inner-loop-tasks/v1\nwork_id: {work}\ntasks:\n'
    '  - id: app\n    depends_on: []\n    owned_paths: [src/**]\n')
ask(root, 'inner-loop', 'validate', work, contains='ok')
ask(root, 'inner-loop', 'status', work, status=1, contains='no state')
ask(root, 'inner-loop', 'reconcile', work, contains='"status": "ready"')
ask(root, 'traceability', 'validate-plan', work, status=1,
    contains=f'migration_required: missing specs/current/{work}.json at HEAD')
spec = {'schema': 'band-spec/v1', 'work_id': work, 'revision': 1,
        'criteria': [{'id': 'C1', 'given': 'Valid input', 'when': 'Validated',
                      'then': ['Accepted'], 'verification_mode': 'tests'}]}
put(root, f'specs/current/{work}.json', json.dumps(spec))
put(root, 'test_app.py', 'import unittest\nclass Cases(unittest.TestCase):\n'
    '    def test_behavior(self):\n        self.assertEqual(2 + 3, 5)\n')
plan = {'schema': 'band-test-plan/v1', 'work_id': work,
        'spec_digest': hashlib.sha256(json.dumps(spec, sort_keys=True, separators=(',', ':')).encode()).hexdigest(),
        'obligations': [{'criterion_id': 'C1', 'required_types': ['unit']}],
        'runners': [{'id': 'unit', 'adapter': 'unittest',
                     'argv': ['python3', '-m', 'unittest', 'test_app']}],
        'task_scopes': [{'task_id': 'app', 'test_ids': ['CASE-1']}],
        'tests': [{'id': 'CASE-1', 'criterion_ids': ['C1'], 'type': 'unit',
                   'change_kind': 'new', 'runner_id': 'unit',
                   'case_id': 'test_app.Cases.test_behavior', 'source_paths': ['test_app.py'],
                   'scenario': {'given': 'Valid input', 'when': 'Validated', 'then': ['Accepted']},
                   'expected_assertions': [{'criterion_id': 'C1', 'checks': ['Exact accepted result']}]}]}
batch = put(base, 'scoped-plan.json', json.dumps({
    'commands': [{'op': 'add_node', 'node': {
        'id': 'case', 'type': 'test', 'title': 'Behavior assertion', 'lifecycle': 'draft',
        'reference': {'path': f'work/{work}/test-plan.json', 'id': 'CASE-1'}}}],
    'files': {f'work/{work}/test-plan.json': json.dumps(plan)}}))
trust(root)
snapshot = json.loads(ask(root, 'model', 'validate', '--work-id', work,
                          contains='"valid": true'))['snapshot']['digest']
ask(root, 'model', 'edit', '--work-id', work, '--expected', snapshot,
    '--batch', str(batch), contains='"valid": true')
if not (root / f'work/{work}/test-plan.json').is_file():
    raise SystemExit('\n'.join(failures))
expect(json.loads((root / f'work/{work}/test-plan.json').read_text()) == plan,
       'model edit did not publish the scoped test plan with bundled Python')
sha = commit(root, 'Save settings and generated agents')
ask(root, 'record-result', '--work-id', work, '--commit-sha', sha, '--result', 'checked')
expect((root / 'work' / work / 'result.json').is_file(), 'record-result did not write client evidence')
commit(root, 'Record fixture work result')
sha = git(root, 'rev-parse', 'HEAD')
ask(root, 'record-run', '--run-id', 'package-run', '--commit-sha', sha, '--metric', '1')
expect((root / 'results/package-run/run_manifest.json').is_file(), 'record-run did not create the client manifest')
ask(root, 'refs', 'status', 'repository-runs/run/1@1', contains='repository-runs/run/1@1')
ask(root, 'refs', 'show', 'repository-runs/run/1@1', contains='package-run')
bundle = base / 'run-references.json'
ask(root, 'refs', 'export', 'repository-runs', '--out', str(bundle))
ask(root, 'refs', 'import', str(bundle))

ask(root, 'traceability', 'validate-plan', work, contains='band-test-plan/v1')
review = f'work/{work}/plan-review.json'
put(root, review, json.dumps({
    'decision': 'APPROVED', 'reviewer': 'fixture-independent',
    'spec_digest': plan['spec_digest'],
    'plan_digest': hashlib.sha256(json.dumps(plan, sort_keys=True, separators=(',', ':')).encode()).hexdigest(),
}))
ask(root, 'traceability', 'accept-plan', work, '--reviewer', 'fixture-independent',
    '--recorded-by', 'fixture-coordinator', '--evidence', review,
    contains='band-accepted-tests/v1')
commit(root, 'Pin reviewed fixture test obligations')
ask(root, 'traceability', 'run', work, contains='"outcome": "passed"')

ask(root, 'upgrade', '--dry-run')
ask(root, 'upgrade')
expect((root / settings).read_text() == section, 'upgrade changed the client model settings')
trust(root)
ask(root, 'unbind')
expect(not (root / '.band/binding.json').exists(), 'unbind left its binding in place')
expect((root / settings).is_file(), 'unbind removed client model settings')
trust(control)
ask(control, 'uninstall')
expect(not (control / '.band/binding.json').exists(), 'uninstall left its binding in place')

expect(not (advertised - families - {'verify', 'install'}),
       f'Untested advertised command families: {sorted(advertised - families - {"verify", "install"})}')
for failure in failures:
    print(f'FAIL: {failure}', file=sys.stderr)
print(f'Packaged client command checks: {checks}; failed assertions: {len(failures)}')
print('Packaged command families: ' + ', '.join(sorted(advertised)))
raise SystemExit(bool(failures))
