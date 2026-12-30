"""Exercise guarded v2 plan replacement through disposable repositories."""
from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SOURCE / '.agents/band'))
from verification.traceability.contracts import digest
from verification.yaml_lite import parse_yaml


class GuardedPlanTransitionTests(unittest.TestCase):
    spec_path = 'specs/current/pilot.json'
    spec_text = 'specs/current/pilot.md'
    plan_path = 'work/pilot/test-plan.json'
    graph_path = 'work/pilot/inner-loop/tasks.yaml'
    model_path = 'work/pilot/engineering-model.json'
    review_path = 'work/pilot/traceability/plan-review.json'
    authority = 'refs/band/accepted-tests/pilot'
    checkpoint = 'refs/band/inner-loop/pilot'
    pointer = 'work/pilot/traceability/model-state/current.json'

    def setUp(self, *, mapped_case=False):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.git('init', '-qb', 'agent/pilot')
        self.git('config', 'user.name', 'Transition fixture')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.write('.gitignore', 'work/pilot/traceability/\nwork/pilot/inner-loop/state.*\n')
        self.write('_band/policies/delegation.md', (SOURCE / '_band/policies/delegation.md').read_text())
        for binding in ('runtimes/codex.yaml', 'models.defaults.yaml'):
            self.write(f'_band/bindings/{binding}', (SOURCE / '.agents/band/bindings' / binding).read_text())
        self.write('app.py', 'VALUE = 1\n')
        self.old_spec, self.old_plan, self.old_graph = self.contract('OLD', 'old', 1)
        self.new_spec, self.new_plan, self.new_graph = self.contract('NEW', 'new', 2)
        if mapped_case:
            alternate = deepcopy(self.old_plan['tests'][0])
            alternate.update(id='ALTERNATE', case_id='fixture_cases.Cases.test_alternate')
            self.old_plan['tests'].append(alternate)
            self.old_plan['task_scopes'][0]['test_ids'].append('ALTERNATE')
            mapping = {'scenario_case': {'scope': 'local', 'case_id': 'CASE'},
                       'test_case': {'scope': 'local', 'case_id': 'ALTERNATE'}}
            self.old_plan['flow_mappings'] = [{**mapping, 'review': {'body_digest': digest(mapping),
                'decision': {'decision': 'APPROVED', 'reviewer': 'fixture-reviewer', 'independent': True}}}]
        self.old_nodes, self.old_edges = self.nodes('old', 'OLD', self.old_plan)
        if mapped_case:
            self.old_nodes[2]['reference']['id'] = 'ALTERNATE'
        self.write(self.spec_path, self.old_spec)
        self.write(self.spec_text, '# Old specification\n')
        self.write(self.plan_path, self.old_plan)
        self.write(self.graph_path, self.old_graph)
        self.write(self.model_path, {'schema': 'band-engineering-model/v2', 'work_id': 'pilot',
              'revision': 1, 'nodes': self.old_nodes, 'edges': self.old_edges})
        self.commit('old contract')
        self.accept(self.old_spec, self.old_plan, self.old_graph, replace=False)
        self.commit('old authority pin')
        self.run_ok('inner-loop', 'cas-init', 'pilot')
        self.old_authority = self.git('rev-parse', self.authority)
        self.old_checkpoint = self.git('rev-parse', self.checkpoint)
        self.snapshot = json.loads(self.run_ok('model', 'validate', '--work-id', 'pilot'))['snapshot']['digest']

    def git(self, *args):
        return subprocess.run(['git', *args], cwd=self.root, text=True, capture_output=True, check=True).stdout.strip()

    def command(self, *args, crash=None):
        env = {key: value for key, value in os.environ.items() if not key.startswith(('BAND_', 'VERIFY_'))}
        env['BAND_ROOT'] = str(self.root)
        if crash is not None:
            env['BAND_INNER_LOOP_CRASH_AT'] = crash
        return subprocess.run([str(SOURCE / 'band'), *args], cwd=self.root, env=env,
                              text=True, capture_output=True)

    def run_ok(self, *args):
        result = self.command(*args)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def write(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value if isinstance(value, str) else json.dumps(value, indent=2) + '\n')
        return path

    def commit(self, message):
        self.git('add', '.')
        self.git('commit', '-qm', message)

    def contract(self, criterion, task, revision):
        scenario = {'given': 'a fixture', 'when': 'checked', 'then': [criterion + ' behavior']}
        spec = {'schema': 'band-spec/v1', 'work_id': 'pilot', 'revision': revision,
                'criteria': [{'id': criterion, 'verification_mode': 'tests', **scenario}]}
        plan = {'schema': 'band-test-plan/v1', 'work_id': 'pilot', 'spec_digest': digest(spec),
                'obligations': [{'criterion_id': criterion, 'required_types': ['unit']}],
                'runners': [{'id': 'fixture', 'adapter': 'unittest',
                             'argv': ['python3', '-m', 'unittest', 'fixture_cases']}],
                'tests': [{'id': 'CASE', 'criterion_ids': [criterion], 'type': 'unit', 'change_kind': 'new',
                           'runner_id': 'fixture', 'case_id': 'fixture_cases.Cases.test_behavior',
                           'source_paths': ['fixture_cases.py'], 'scenario': scenario,
                           'expected_assertions': [{'criterion_id': criterion, 'checks': scenario['then']}]}],
                'task_scopes': [{'task_id': task, 'test_ids': ['CASE']}]}
        graph = ('schema: band-inner-loop-tasks/v1\nwork_id: pilot\ntasks:\n'
                 f'  - id: {task}\n    depends_on: []\n    owned_paths: [app.py]\n')
        return spec, plan, graph

    def nodes(self, task, criterion, plan):
        requirement, scenario, test = (f'{task}-{kind}' for kind in ('requirement', 'scenario', 'test'))
        reference = {'path': self.spec_path, 'id': criterion}
        return [
            {'id': requirement, 'type': 'requirement', 'title': criterion, 'lifecycle': 'active', 'reference': reference},
            {'id': scenario, 'type': 'scenario', 'title': 'Fixture scenario', 'lifecycle': 'active', 'reference': reference,
             'case': {'work_id': 'pilot', 'plan_digest': digest(plan), 'case_id': 'CASE'}},
            {'id': test, 'type': 'test', 'title': 'Fixture test', 'lifecycle': 'active',
             'reference': {'path': self.plan_path, 'id': 'CASE'}},
        ], [{'type': 'contains', 'source': requirement, 'target': scenario},
            {'type': 'covers', 'source': test, 'target': scenario}]

    def replacement(self):
        nodes, edges = self.nodes('new', 'NEW', self.new_plan)
        return {
            'commands': [{'op': 'revise_node', 'id': node['id'], 'changes': {'lifecycle': 'retired'}}
                         for node in self.old_nodes]
                        + [{'op': 'add_node', 'node': node} for node in nodes]
                        + [{'op': 'add_edge', 'edge': edge} for edge in edges],
            'files': {self.spec_path: json.dumps(self.new_spec), self.spec_text: '# New specification\n',
                      self.plan_path: json.dumps(self.new_plan), self.graph_path: self.new_graph},
        }

    def stage(self, *, expected=None, proposal=None):
        batch = self.write('work/pilot/traceability/replacement.json', proposal or self.replacement())
        return self.command('model', 'edit', '--work-id', 'pilot', '--expected', expected or self.snapshot,
                            '--batch', str(batch), '--replace-plan')

    def accept(self, spec, plan, graph, *, replace, bad_graph_review=False, crash=None):
        review = {'decision': 'APPROVED', 'reviewer': 'fixture-reviewer',
                  'spec_digest': digest(spec), 'plan_digest': digest(plan), 'graph_digest': digest(parse_yaml(graph))}
        if replace:
            review.update(previous_authority=self.old_authority, previous_checkpoint=self.old_checkpoint)
        if bad_graph_review:
            review['graph_digest'] = digest(parse_yaml(self.old_graph))
        self.write(self.review_path, review)
        args = ('traceability', 'accept-plan', 'pilot', '--reviewer', 'fixture-reviewer',
                '--recorded-by', 'fixture-coordinator', '--evidence', self.review_path)
        if replace:
            return self.command(*args, '--replace-unstarted', crash=crash)
        return self.run_ok(*args)

    def protected(self):
        paths = (self.spec_path, self.spec_text, self.model_path, self.plan_path, self.graph_path, self.pointer)
        return ({path: (self.root / path).read_bytes() for path in paths}, self.git('rev-parse', self.authority),
                self.git('rev-parse', self.checkpoint))

    def test_stages_valid_replacement_and_resolves_history(self):
        self.setUp(mapped_case=True)
        result = self.stage()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.run_ok('model', 'validate', '--work-id', 'pilot')
        changed = json.loads((self.root / self.model_path).read_bytes())
        cases = {node['id']: node for node in changed['nodes'] if node['type'] == 'scenario'}
        self.assertEqual(cases['old-scenario']['lifecycle'], 'retired')
        self.assertEqual(cases['old-scenario']['case'], self.old_nodes[1]['case'])
        self.assertEqual(cases['new-scenario']['case']['plan_digest'], digest(self.new_plan))
        self.assertEqual((self.root / self.graph_path).read_text(), self.new_graph)
        archive = self.root / f'work/pilot/plan-history/{digest(self.old_plan)}'
        self.assertEqual(json.loads((archive / 'test-plan.json').read_bytes()), self.old_plan)
        self.assertEqual(json.loads((archive / 'spec.json').read_bytes()), self.old_spec)
        self.assertEqual(self.git('rev-parse', self.authority), self.old_authority)

    def test_refuses_invalid_or_stale_document_replacement(self):
        before = self.protected()
        invalid = deepcopy(self.replacement())
        scenario = next(command['node'] for command in invalid['commands'] if command.get('node', {}).get('id') == 'new-scenario')
        scenario['case']['plan_digest'] = digest(self.old_plan)
        for result, diagnostic in ((self.stage(expected='f' * 64), 'EM007_STALE_INPUT'),
                                   (self.stage(proposal=invalid), 'EM001_FLOW_CASE')):
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(diagnostic, result.stdout + result.stderr)
            self.assertEqual(self.protected(), before)

    def test_accepts_reviewed_graph_and_preserves_checkpoint(self):
        self.new_plan['task_scopes'][0]['task_id'] = 'old'
        self.new_graph = self.new_graph.replace('id: new', 'id: old')
        result = self.stage()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.commit('replacement documents')
        before = self.command('inner-loop', 'spawn-writer', 'pilot', 'old')
        self.assertNotEqual(before.returncode, 0, before.stdout)
        self.assertIn('reviewed replacement', before.stdout + before.stderr)
        self.assertEqual(self.git('rev-parse', self.checkpoint), self.old_checkpoint)
        interrupted = self.accept(self.new_spec, self.new_plan, self.new_graph, replace=True,
                                  crash='after_ref_publication')
        self.assertEqual(interrupted.returncode, 76, interrupted.stdout + interrupted.stderr)
        retry = self.accept(self.new_spec, self.new_plan, self.new_graph, replace=True)
        self.assertEqual(retry.returncode, 0, retry.stdout + retry.stderr)
        self.commit('replacement authority pin')
        self.run_ok('inner-loop', 'reconcile', 'pilot')
        authority = json.loads(self.git('show', f'{self.authority}:accepted.json'))
        self.assertEqual(authority['plan_digest'], digest(self.new_plan))
        self.assertEqual(self.git('rev-parse', f'refs/band/accepted-tests-history/pilot/{self.old_authority}'), self.old_authority)
        self.git('merge-base', '--is-ancestor', self.old_checkpoint, self.checkpoint)
        state = json.loads((self.root / 'work/pilot/inner-loop/state.json').read_bytes())
        self.assertEqual({key: row['status'] for key, row in state['tasks'].items()}, {'old': 'pending'})

    def test_refuses_unreviewed_or_started_graph(self):
        result = self.stage()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.commit('replacement documents')
        bad = self.accept(self.new_spec, self.new_plan, self.new_graph, replace=True, bad_graph_review=True)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn('graph digest', bad.stdout + bad.stderr)
        self.assertEqual(self.git('rev-parse', self.authority), self.old_authority)
        self.assertEqual(self.git('rev-parse', self.checkpoint), self.old_checkpoint)
        for status in ('pending', 'running'):
            self.setUp()
            staged = self.stage()
            self.assertEqual(staged.returncode, 0, staged.stdout + staged.stderr)
            self.commit('attempted graph replacement fixture')
            sys.path.insert(0, str(SOURCE / '_band/scripts'))
            from inner_loop.state import _publish_state, state_lock

            state = json.loads((self.root / 'work/pilot/inner-loop/state.json').read_bytes())
            state['tasks']['old'].update(status=status, attempt_number=1, attempt_id='old:attempt-1')
            state['revision'] += 1
            with state_lock(self.root, 'pilot'):
                _publish_state(self.root, 'pilot', state)
            self.old_checkpoint = self.git('rev-parse', self.checkpoint)
            rejected = self.accept(self.new_spec, self.new_plan, self.new_graph, replace=True)
            self.assertNotEqual(rejected.returncode, 0)
            self.assertEqual(self.git('rev-parse', self.authority), self.old_authority)
            self.assertEqual(self.git('rev-parse', self.checkpoint), self.old_checkpoint)

        for defect in ('cycle', 'missing-retired-definitions'):
            self.setUp()
            staged = self.stage()
            self.assertEqual(staged.returncode, 0, staged.stdout + staged.stderr)
            graph = self.new_graph
            if defect == 'cycle':
                graph = graph.replace('depends_on: []', 'depends_on: [new]')
                self.write(self.graph_path, graph)
            else:
                model = json.loads((self.root / self.model_path).read_bytes())
                model['nodes'] = [node for node in model['nodes'] if node['lifecycle'] != 'retired']
                model['edges'] = [edge for edge in model['edges'] if not edge['source'].startswith('old-')]
                self.write(self.model_path, model)
            self.commit('invalid replacement fixture')
            result = self.accept(self.new_spec, self.new_plan, graph, replace=True)
            self.assertNotEqual(result.returncode, 0, f'{defect}: {result.stdout}')
            self.assertEqual(self.git('rev-parse', self.authority), self.old_authority)
            self.assertEqual(self.git('rev-parse', self.checkpoint), self.old_checkpoint)
