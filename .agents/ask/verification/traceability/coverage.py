"""Validate the whole accepted obligation registry before selecting task scope."""
from __future__ import annotations
import re
from pathlib import Path
from .contracts import TYPES, POLICY, Violation, digest, indexed, safe_path, scenario, slug, string_list, text


NODE_SUFFIXES = {'.js', '.cjs', '.mjs'}
JEST_SUFFIXES = NODE_SUFFIXES | {'.jsx', '.ts', '.tsx', '.mts', '.cts'}
JAVASCRIPT_ADAPTERS = {'node-test', 'jest'}
JEST_LOCKFILES = {'npm': 'package-lock.json', 'pnpm': 'pnpm-lock.yaml', 'yarn': 'yarn.lock'}


def runner_files(runner):
    argv = runner['argv']
    if runner['adapter'] == 'jest':
        return argv[4:] if argv[3:4] == ['--'] else argv[3:]
    return argv[2:]


def supported_runner(runner):
    argv = runner.get('argv')
    if not isinstance(argv, list) or len(argv) < 3 or not all(text(arg) for arg in argv):
        return False
    adapter = runner.get('adapter')
    if adapter == 'unittest':
        return len(argv) >= 4 and argv[0] in {'python', 'python3'} and argv[1:3] == ['-m', 'unittest']
    if adapter == 'node-test' and argv[:2] == ['node', '--test']:
        suffixes = NODE_SUFFIXES
    elif adapter == 'jest' and argv[0] in JEST_LOCKFILES:
        manager, action, target = argv[:3]
        script = action == 'run' and re.fullmatch(r'test(?::[a-zA-Z0-9_.-]+)*', target)
        binary = target == 'jest' and (manager, action) in {
            ('pnpm', 'exec'), ('yarn', 'exec'), ('yarn', 'run'),
        }
        if not (script or binary) or (manager == 'npm' and argv[3:4] != ['--']):
            return False
        suffixes = JEST_SUFFIXES
    else:
        return False
    files = runner_files(runner)
    return bool(files) and len(set(files)) == len(files) and all(
        safe_path(path) and Path(path).as_posix() == path and not path.startswith('-')
        and '::' not in path and Path(path).suffix in suffixes for path in files)



def _validate_plan(spec: dict, plan: dict, accepted_task_graph: dict | None = None) -> list[Violation]:
    errors=[]
    if not isinstance(spec,dict) or not isinstance(plan,dict):
        return [Violation('invalid_contract',field='spec/plan')]
    for doc,name,version in [(spec,'spec','ask-spec/v1'),(plan,'plan','ask-test-plan/v1')]:
        if doc.get('schema')!=version: errors.append(Violation('unsupported_schema',field=name))
        if not slug(doc.get('work_id')): errors.append(Violation('invalid_work_id',field=name))
    if spec.get('work_id')!=plan.get('work_id'): errors.append(Violation('work_id_mismatch'))
    if type(spec.get('revision')) is not int or spec['revision']<1: errors.append(Violation('invalid_revision'))
    if plan.get('spec_digest')!=digest(spec): errors.append(Violation('spec_digest_mismatch'))
    criteria=indexed(spec.get('criteria'),'criteria',errors)
    tests=indexed(plan.get('tests'),'tests',errors)
    obligations=indexed(plan.get('obligations'),'obligations',errors,'criterion_id')
    runners=indexed(plan.get('runners'),'runners',errors)
    scopes=indexed(plan.get('task_scopes'),'task_scopes',errors,'task_id')
    if not criteria: errors.append(Violation('empty_criteria'))
    for cid,c in criteria.items():
        if not scenario(c): errors.append(Violation('empty_behavior',cid,field=f'criteria.{cid}'))
        mode=c.get('verification_mode')
        if mode=='tests':
            if cid not in obligations: errors.append(Violation('missing_obligation',cid))
        elif mode=='review':
            decision=c.get('review_decision',{})
            if (not text(c.get('reason')) or not isinstance(decision,dict)
                or decision.get('decision')!='APPROVED' or decision.get('policy')!=POLICY
                or not text(decision.get('reviewer')) or not text(decision.get('recorded_by'))):
                errors.append(Violation('unauthorized_review_only',cid))
        else: errors.append(Violation('invalid_verification_mode',cid))
    for cid,o in obligations.items():
        if cid not in criteria or criteria[cid].get('verification_mode')!='tests': errors.append(Violation('invalid_obligation',cid))
        types=o.get('required_types')
        if not string_list(types) or not set(types)<=TYPES:
            errors.append(Violation('invalid_required_types',cid));continue
        for kind in types:
            if not any(t.get('type')==kind and cid in (t.get('criterion_ids') or []) for t in tests.values()):
                errors.append(Violation('missing_test_type',cid,required_type=kind))
    seen=set()
    for tid,t in tests.items():
        links=t.get('criterion_ids')
        if not string_list(links): errors.append(Violation('orphan_test',test_id=tid));links=[]
        for cid in links:
            if cid not in criteria or criteria[cid].get('verification_mode')!='tests':
                errors.append(Violation('unknown_criterion',cid,tid))
        if not text(t.get('type')) or t.get('type') not in TYPES: errors.append(Violation('invalid_test_type',test_id=tid))
        if not text(t.get('change_kind')) or t.get('change_kind') not in {'new','changed','regression'}: errors.append(Violation('invalid_change_kind',test_id=tid))
        if not scenario(t.get('scenario')): errors.append(Violation('empty_behavior',test_id=tid))
        assertions=indexed(t.get('expected_assertions'),'expected_assertions',errors,'criterion_id')
        if set(assertions)!=set(links) or any(not string_list(a.get('checks')) for a in assertions.values()):
            errors.append(Violation('missing_expected_assertions',test_id=tid))
        if not string_list(t.get('source_paths')) or not all(safe_path(p) for p in t.get('source_paths',[])):
            errors.append(Violation('invalid_source_paths',test_id=tid))
        if not text(t.get('runner_id')) or t.get('runner_id') not in runners or not text(t.get('case_id')):
            errors.append(Violation('invalid_runner_case',test_id=tid));continue
        runner = runners[t['runner_id']]
        if runner.get('adapter') in JAVASCRIPT_ADAPTERS and supported_runner(runner):
            path, _, name = t['case_id'].partition('::')
            if (not text(name) or path not in runner_files(runner)
                    or not string_list(t.get('source_paths')) or path not in t['source_paths']):
                errors.append(Violation('invalid_runner_case',test_id=tid))
        identity=(t['runner_id'],t['case_id'])
        if identity in seen: errors.append(Violation('duplicate_case',test_id=tid))
        seen.add(identity)
    jest_managers = set()
    for rid,r in runners.items():
        if not supported_runner(r):
            errors.append(Violation('unsupported_runner',field=rid))
        elif r['adapter'] == 'jest':
            jest_managers.add(r['argv'][0])
        if 'env_allow' in r and (not isinstance(r['env_allow'],list) or any(not isinstance(x,str) for x in r['env_allow'])):
            errors.append(Violation('invalid_env_allow',field=rid))
    if len(jest_managers) > 1:
        errors.append(Violation('mixed_jest_package_managers',field='runners'))
    graph_ids=set(indexed((accepted_task_graph or {}).get('tasks',[]),'graph.tasks',errors))
    if set(scopes)!=graph_ids: errors.append(Violation('task_graph_mismatch'))
    assigned=set()
    for task_id,s in scopes.items():
        ids=s.get('test_ids')
        if not string_list(ids,nonempty=False) or not set(ids)<=tests.keys(): errors.append(Violation('invalid_task_scope',field=task_id));continue
        assigned.update(ids)
    if graph_ids and assigned!=set(tests): errors.append(Violation('unassigned_tests'))
    if 'historical_red_exceptions' in plan:
        declarations=plan.get('historical_red_exceptions')
        if not isinstance(declarations,list) or not declarations:
            errors.append(Violation('invalid_historical_red_exception'))
        else:
            seen_exceptions=set()
            for item in declarations:
                if not isinstance(item,dict):
                    errors.append(Violation('invalid_historical_red_exception'))
                    continue
                identity=(item.get('work_id'),item.get('task_id'),item.get('test_id'))
                test=tests.get(item.get('test_id'))
                if (identity!=('continuation-recovery','CR-3','CR-T21')
                    or plan.get('work_id')!='continuation-recovery'
                    or not test or test.get('task_id')!='CR-3' or test.get('change_kind')!='new'
                    or item.get('kind')!='historical-red-unavailable'
                    or not text(item.get('decision_artifact'))
                    or not safe_path(item.get('decision_artifact'))
                    or not isinstance(item.get('decision_digest'),str)
                    or not re.fullmatch(r'[0-9a-f]{64}',item.get('decision_digest',''))
                    or not text(item.get('missing_red'))):
                    errors.append(Violation('unsupported_historical_red_exception',field=str(identity)))
                if identity in seen_exceptions:
                    errors.append(Violation('duplicate_historical_red_exception',field=str(identity)))
                seen_exceptions.add(identity)
    exceptions=plan.get('task_scoped_baseline_regression_exemptions',{})
    if not isinstance(exceptions,dict):
        errors.append(Violation('invalid_baseline_regression_exemptions'))
    else:
        for task_id,ids in exceptions.items():
            scope=scopes.get(task_id)
            if (not scope or not string_list(ids) or not set(ids)<=set(scope.get('test_ids',[]))
                or any(tests.get(tid,{}).get('change_kind')!='new' for tid in ids)):
                errors.append(Violation('invalid_baseline_regression_exemptions',field=task_id))
    return errors


def PathName(value):
    from pathlib import Path
    return Path(value).name


def scoped_tests(plan,scope='workstream',task_id=None):
    if scope=='workstream' and task_id is None: return plan['tests']
    if scope=='task' and task_id:
        matches=[s['test_ids'] for s in plan['task_scopes'] if s['task_id']==task_id]
        if len(matches)==1: return [t for t in plan['tests'] if t['id'] in matches[0]]
    raise ValueError('invalid accepted task/workstream scope')


def validate_plan(spec,plan,accepted_task_graph=None):
    try:return _validate_plan(spec,plan,accepted_task_graph)
    except (TypeError,KeyError,AttributeError) as exc:return [Violation('invalid_field_type',field=str(exc))]
