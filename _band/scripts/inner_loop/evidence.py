"""Candidate-bound review and executed checks for cooperative coordinators.

Repository write access is not an authentication boundary. Workers submit history;
only coordinator operations record review decisions and execute integration checks.
"""
from __future__ import annotations
from .schema_ids import schema_matches

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from inner_loop.state import state_transaction
from inner_loop.local_verifier import PREFIX, executable_source, read_pin

POLICY = '_band/policies/delegation.md'
EXEMPTIONS = {'documentation-only', 'generated-projections', 'non-behavioral-config'}
USER_PROCESS_WAIVER = 'user-authorized-process-waiver'
USER_PROCESS_WAIVER_TEXT = (
    'do not let this loop on Red requirements or hash-sum integrity checks while developing '
    'the ask kit; temporary integrity breaks are allowed during development, with the system '
    'stabilized at the end.'
)
RUNTIME_FILES = ('state.json', 'state.lock')
RUNTIME_DIRS = ('results/', 'evidence/')


class NotIntegrable(RuntimeError):
    pass


def result_path(root: Path, work_id: str, task_id: str) -> Path:
    return root / 'work' / work_id / 'inner-loop' / 'results' / f'{task_id}.json'


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_digest(value: object) -> str:
    """Digest structured evidence using the same stable JSON encoding everywhere."""
    return digest(json.dumps(value, sort_keys=True, separators=(',', ':')).encode())


def git(root: Path, *args: str) -> str:
    proc = subprocess.run(['git', *args], cwd=root, capture_output=True, text=True)
    if proc.returncode:
        raise NotIntegrable(f"git {' '.join(args)}: {proc.stderr.strip()}")
    return proc.stdout.strip()


def _commit_is_ancestor(root: Path, ancestor: str, descendant: str) -> bool:
    return subprocess.run(
        ['git', 'merge-base', '--is-ancestor', ancestor, descendant], cwd=root,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    ).returncode == 0


def _candidate_in_task_lineage(root: Path, task: dict, candidate: str) -> bool:
    """Accept current in-place work or the selected task branch before its FF."""
    if _commit_is_ancestor(root, candidate, git(root, 'rev-parse', 'HEAD')):
        return True
    branch = task.get('task_branch')
    if not isinstance(branch, str) or not branch or branch.startswith('-'):
        return False
    tip = subprocess.run(['git', 'rev-parse', '--verify', f'refs/heads/{branch}^{{commit}}'],
                         cwd=root, capture_output=True, text=True)
    return (tip.returncode == 0
            and _commit_is_ancestor(root, candidate, tip.stdout.strip()))


def source_changes(root: Path, work_id: str) -> list[str]:
    names = set()
    for args in [('diff', '--name-only', '-z'), ('diff', '--cached', '--name-only', '-z'),
                 ('ls-files', '--others', '--exclude-standard', '-z')]:
        proc = subprocess.run(['git', *args], cwd=root, check=True, capture_output=True, text=True)
        names.update(proc.stdout.split('\0'))
    prefix = f'work/{work_id}/inner-loop/'
    def operational(name):
        return (name in {prefix + f for f in RUNTIME_FILES}
                or name.startswith(tuple(prefix + d for d in RUNTIME_DIRS))
                or (name.startswith(prefix + '.state-') and name.endswith('.tmp'))
                or name.startswith(f'work/{work_id}/traceability/')
                or name == f'work/{work_id}/result.json')
    catalog = f'work/{work_id}/references/'
    integrity_runtime = {catalog + 'integrity.json', catalog + 'integrity.json.pending'}
    return sorted(n for n in names if n and not operational(n) and n not in integrity_runtime)


def runtime_exclusions(work_id: str) -> list[str]:
    prefix = f'work/{work_id}/inner-loop/'
    return ([f':(literal,exclude){prefix}{f}' for f in RUNTIME_FILES]
            + [f':(glob,exclude){prefix}{d}**' for d in RUNTIME_DIRS]
            + [f':(glob,exclude){prefix}.state-*.tmp']
            + [f':(glob,exclude)work/{work_id}/traceability/**',f':(literal,exclude)work/{work_id}/result.json'])


@dataclass
class Candidate:
    result: dict
    identity: dict
    result_digest: str


def read_candidate(root: Path, work_id: str, task_id: str, doc: dict) -> Candidate:
    task = (doc.get('tasks') or {}).get(task_id)
    if not task or task.get('status') != 'running':
        raise NotIntegrable(f'task {task_id} is not running')
    path = result_path(root, work_id, task_id)
    try:
        raw = path.read_bytes()
        result = json.loads(raw)
    except (OSError, ValueError) as exc:
        raise NotIntegrable(f'missing or invalid TaskResult {path}: {exc}') from exc
    if not isinstance(result, dict) or not schema_matches(result.get('schema'), 'band-task-result/v2'):
        raise NotIntegrable('integration requires TaskResult band-task-result/v2')
    if result.get('work_id') != work_id:
        raise NotIntegrable('TaskResult work_id mismatch')
    if result.get('task_id') != task_id:
        raise NotIntegrable('TaskResult task_id mismatch')
    base = task.get('base_sha') or ''
    if not base or result.get('base_sha') != base:
        raise NotIntegrable('TaskResult base_sha mismatch')
    ref = task.get('task_branch') or 'HEAD'
    sha = git(root, 'rev-parse', '--verify', f'{ref}^{{commit}}')
    if result.get('candidate_sha') != sha:
        raise NotIntegrable('TaskResult candidate_sha mismatch')
    git(root, 'merge-base', '--is-ancestor', base, sha)
    git(root, 'merge-base', '--is-ancestor', base, 'HEAD')
    git(root, 'merge-base', '--is-ancestor', 'HEAD', sha)
    return Candidate(result, {'work_id': work_id, 'task_id': task_id,
                             'base_sha': base, 'candidate_sha': sha}, digest(raw))


def _check_user_process_waiver(result: dict, exemption: dict, *, root: Path,
                               candidate_sha: str, accepted_plan_digest: str) -> None:
    work_id, task_id = result.get('work_id'), result.get('task_id')
    if not isinstance(work_id, str) or not isinstance(task_id, str):
        raise NotIntegrable('process waiver requires work and task identities')
    expected_path = f'work/{work_id}/inner-loop/evidence/task-{task_id}-process-waiver.json'
    if exemption.get('authorization_artifact') != expected_path:
        raise NotIntegrable('process waiver must name its task-scoped authorization artifact')
    try:
        path = (root / expected_path).resolve()
        path.relative_to(root.resolve())
        raw = path.read_bytes()
        authorization = json.loads(raw)
    except (OSError, ValueError) as exc:
        raise NotIntegrable(f'process waiver authorization artifact is unavailable: {exc}') from exc
    if exemption.get('authorization_sha256') != digest(raw):
        raise NotIntegrable('process waiver authorization artifact digest mismatch')
    if (not isinstance(authorization, dict)
            or not schema_matches(authorization.get('schema'), 'band-task-process-waiver/v1')
            or authorization.get('work_id') != work_id
            or authorization.get('task_id') != task_id
            or authorization.get('candidate_sha') != candidate_sha
            or authorization.get('accepted_plan_digest') != accepted_plan_digest
            or authorization.get('kind') != USER_PROCESS_WAIVER
            or authorization.get('waived_gate') != 'behavioral-red'
            or authorization.get('reason') != exemption.get('reason')
            or authorization.get('authorization_source') != 'explicit-user-direction'
            or authorization.get('user_authorization') != USER_PROCESS_WAIVER_TEXT):
        raise NotIntegrable('process waiver authorization does not match this task candidate and plan')
    if authorization.get('constraints') != [
            'do-not-fabricate-or-reuse-red', 'green-required',
            'review-and-integration-checks-remain-required']:
        raise NotIntegrable('process waiver must preserve the remaining verification gates')


def check_integrable(result: dict, *, root: Path | None = None,
                     candidate_sha: str | None = None,
                     accepted_plan_digest: str | None = None) -> None:
    exemption = result.get('exemption')
    tdd = result.get('tdd')
    if exemption is not None:
        if (not isinstance(exemption, dict)
                or not isinstance(exemption.get('reason'), str) or not exemption['reason'].strip()):
            raise NotIntegrable('unsupported exemption: kind and reason required')
        if tdd is not None:
            raise NotIntegrable('exemption and TDD history are mutually exclusive')
        if exemption.get('kind') == USER_PROCESS_WAIVER:
            if root is None or not candidate_sha or not accepted_plan_digest:
                raise NotIntegrable('process waiver validation requires candidate and accepted-plan identity')
            _check_user_process_waiver(result, exemption, root=root,
                                       candidate_sha=candidate_sha,
                                       accepted_plan_digest=accepted_plan_digest)
            return
        if (exemption.get('kind') not in EXEMPTIONS
                or exemption.get('reviewer_ack') is not True):
            raise NotIntegrable('unsupported exemption: kind, reason and reviewer_ack required')
        return
    if not isinstance(tdd, dict) or not str(tdd.get('seam') or '').strip():
        raise NotIntegrable('missing TDD history/seam')
    red = tdd.get('red')
    missing_historical_red = (
        result.get('work_id') == 'continuation-recovery'
        and result.get('task_id') == 'CR-3'
        and isinstance(red, dict)
        and red.get('status') == 'unavailable'
        and red.get('kind') == 'historical-red-unavailable'
        and isinstance(red.get('reason'), str) and bool(red['reason'].strip())
        and red.get('exit_code') is None
    )
    for name in ('red', 'green'):
        step = tdd.get(name)
        if name == 'red' and missing_historical_red:
            continue
        if (not isinstance(step, dict) or type(step.get('exit_code')) is not int
                or not isinstance(step.get('command'), str) or not step['command'].strip()
                or not isinstance(step.get('output'), str) or not step['output'].strip()):
            raise NotIntegrable(f'{name} requires command, captured output and integer exit_code')
        if (name == 'red' and step['exit_code'] == 0) or (name == 'green' and step['exit_code'] != 0):
            raise NotIntegrable(f'{name} did not {"fail" if name == "red" else "pass"}')
    if result.get('work_id') == 'client-security-hardening' and result.get('task_id') == 'CSH-10':
        _validate_adopted_early_red_result(result, Path(root).resolve() if root else None,
                                           candidate_sha)


def _validate_adopted_early_red_result(result: dict, root: Path | None,
                                       candidate_sha: str | None) -> None:
    if root is None or not candidate_sha:
        raise NotIntegrable('CSH-10 early-Red validation requires repository candidate identity')
    import shlex
    sys.path.insert(0, str(Path(os.environ.get('BAND_RUNTIME') or root) / '.agents' / 'band'))
    from verification.traceability.evidence import (
        load_accepted, load_historical_accepted, read_at,
        retained_adoption_context, validate_historical_continuity,
    )
    from verification.traceability.contracts import Invalid as TraceabilityInvalid
    work_id = 'client-security-hardening'
    context = retained_adoption_context(root, work_id)
    if context is None or not context.early_red_continuity:
        raise NotIntegrable('CSH-10 requires checkpoint-retained early-Red adoption authority')
    try:
        continuity = json.loads(context.early_red_continuity)
        red = result['tdd']['red']
        reference = red.get('continuity_receipt')
        expected_reference = {
            'schema': 'band-early-red-continuity-reference/v1',
            'run_id': continuity['run_id'],
            'candidate_sha': continuity['candidate_sha'],
            'report_digest': continuity['report_digest'],
            'ledger_row_digest': continuity['ledger_row_digest'],
            'continuity_sha256': context.early_red_continuity_sha256,
            'proposal_sha256': context.proposal_sha256,
            'review_sha256': context.review_sha256,
            'checkpoint_commit': context.checkpoint_commit,
        }
        if reference != expected_reference:
            raise NotIntegrable('CSH-10 Red lacks its exact digest-bound continuity receipt reference')
        report_path = (f'work/{work_id}/traceability/runs/{continuity["run_id"]}/results.json')
        report_raw = read_at(root, context.checkpoint_commit, 'artifacts/' + report_path)
        report = json.loads(report_raw)
        output_path = report['executions'][0]['output_artifact']
        output = read_at(root, context.checkpoint_commit, 'artifacts/' + output_path)
        ledger = json.loads(read_at(
            root, context.checkpoint_commit,
            f'artifacts/work/{work_id}/traceability/executions.json',
        ))
        rows = [row for row in ledger if isinstance(row, dict)
                and row.get('run_id') == continuity['run_id']]
        if len(rows) != 1:
            raise NotIntegrable('CSH-10 early-Red ledger row is missing or duplicated')
        execution = report['executions'][0]
        if (red.get('source_sha') != continuity['candidate_sha']
                or red.get('exit_code') != execution.get('exit_code')
                or red.get('output_digest') != continuity['output_digest']
                or red.get('command') != shlex.join(execution.get('argv', []))
                or red.get('output') != output.decode('utf-8', errors='replace')):
            raise NotIntegrable('CSH-10 Red command, output, exit status, or source differs from the retained baseline')
        original = load_historical_accepted(root, work_id, continuity['candidate_sha'])
        current = load_accepted(root, work_id, candidate_sha, candidate_sha)
        validate_historical_continuity(
            root, work_id, original, current, report, rows[0], [], candidate_sha,
            adoption_context=context,
        )
    except NotIntegrable:
        raise
    except (TraceabilityInvalid, OSError, ValueError, KeyError, TypeError) as exc:
        raise NotIntegrable(f'CSH-10 early-Red continuity proof is invalid: {exc}') from exc


def _execution_row(root: Path, work_id: str, task_id: str, run_id: str,
                   state: dict | None = None) -> tuple[dict, dict]:
    """Validate one complete task run and return its report and canonical ledger row."""
    import re
    if not isinstance(run_id, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,128}', run_id):
        raise NotIntegrable('invalid traceability run ID')
    sys.path.insert(0, str(Path(os.environ.get('BAND_RUNTIME') or root) / '.agents' / 'band'))
    from verification.traceability.evidence import load_accepted
    from verification.traceability.evidence import load_historical_accepted, retained_adoption_context
    from verification.traceability.contracts import Invalid as TraceabilityInvalid
    from verification.traceability.adapters import adapter_digest
    from verification.traceability.coverage import scoped_tests
    from verification.traceability.contracts import digest as contract_digest
    from verification.traceability.contracts import file_digest

    if state is None:
        from inner_loop.state import load_state
        state = load_state(root, work_id)
    task = (state.get('tasks') or {}).get(task_id) or {}
    base = task.get('base_sha') or ''
    if task.get('status') == 'interrupted':
        histories = [item for item in task.get('attempt_history', [])
                     if any(isinstance(run, dict) and run.get('run_id') == run_id
                            for run in item.get('execution_runs', []))]
        if len(histories) > 1:
            raise NotIntegrable('interrupted run is selected by multiple retained attempts')
        if histories:
            base = histories[0].get('base_sha') or ''
        else:
            attempts = task.get('attempt_history', [])
            if not attempts:
                raise NotIntegrable('interrupted run has no retained original task base')
            base = attempts[-1].get('base_sha') or ''
    run_dir = root / 'work' / work_id / 'traceability' / 'runs' / run_id
    try:
        report_raw = (run_dir / 'results.json').read_bytes()
        report = json.loads(report_raw)
    except (OSError, ValueError) as exc:
        raise NotIntegrable(f'complete traceability report is unavailable: {exc}') from exc
    if (not isinstance(report, dict) or not schema_matches(report.get('schema'), 'band-test-results/v1')
            or report.get('run_id') != run_id or report.get('scope') != 'task'
            or report.get('task_id') != task_id):
        raise NotIntegrable('migration_required/incomplete: traceability report identity/schema does not match the selected task/run')
    candidate = report.get('candidate_sha')
    current_sha = git(root, 'rev-parse', 'HEAD')
    adoption_context = retained_adoption_context(root, work_id, state=state)
    continuity = None
    if adoption_context is not None and adoption_context.early_red_continuity:
        try:
            continuity = json.loads(adoption_context.early_red_continuity)
        except ValueError as exc:
            raise NotIntegrable('retained early-Red continuity map is invalid') from exc
    adopted_early_red = bool(
        isinstance(continuity, dict)
        and continuity.get('run_id') == run_id
        and continuity.get('candidate_sha') == candidate
        and continuity.get('task_id') == task_id
        and report.get('phase', 'red') == 'red'
    )
    if (not base or not _commit_is_ancestor(root, base, current_sha)):
        raise NotIntegrable('run validation has no valid original/active task base')
    if (not isinstance(candidate, str) or not candidate
            or (not adopted_early_red and (
                not _commit_is_ancestor(root, base, candidate)
                or not _candidate_in_task_lineage(root, task, candidate)
            ))
            or (adopted_early_red and not _commit_is_ancestor(
                root, candidate, adoption_context.source_head
            ))):
        raise NotIntegrable('traceability candidate is outside the active task ancestry')

    historical_context = None
    if adopted_early_red:
        original_contracts = load_historical_accepted(root, work_id, candidate)
        current = load_accepted(root, work_id, current_sha, current_sha)
        contracts = original_contracts
        historical_context = (current, original_contracts, [], current_sha, adoption_context)
    else:
        try:
            contracts = load_accepted(root, work_id, candidate, candidate)
        except TraceabilityInvalid:
            current = load_accepted(root, work_id, current_sha, current_sha)
            contracts = load_historical_accepted(root, work_id, candidate)
            continuity = [item for item in current['plan'].get('historical_red_continuity', [])
                          if isinstance(item, dict) and item.get('work_id') == work_id
                          and item.get('task_id') == task_id and item.get('run_id') == run_id
                          and item.get('candidate_sha') == candidate
                          and item.get('original_plan_digest') == report.get('plan_digest')]
            if not continuity:
                raise NotIntegrable('historical Red has no exact current continuity decision')
            historical_context = (current, contracts, continuity, current_sha, None)
    plan, spec = contracts['plan'], contracts['spec']
    if (report.get('plan_digest') != contract_digest(plan)
            or report.get('spec_digest') != contract_digest(spec)):
        raise NotIntegrable('traceability report uses a stale accepted contract')
    expected = scoped_tests(plan, 'task', task_id)
    expected_by_id = {item['id']: item for item in expected}
    if not expected_by_id:
        raise NotIntegrable('accepted task scope has no mapped tests')

    runner_revision = candidate if adopted_early_red else base
    if work_id == 'continuation-recovery' and task_id == 'CR-3':
        migration = _authorized_cr3_migration(root, Candidate({}, {
            'work_id': work_id, 'task_id': task_id, 'base_sha': base,
            'candidate_sha': candidate}, ''))
        runner_revision = migration['verifier_sha']
    runners = {item.get('id'): item for item in plan.get('runners', []) if isinstance(item, dict)}

    runner_sources = verification_sources(root, runner_revision, local_base=base)

    def pinned_runner_hash(name):
        path = PREFIX + 'traceability/' + name
        if path not in runner_sources:
            raise NotIntegrable('active task base has no pinned traceability runner')
        return digest(runner_sources[path])

    expected_adapter_digest = adapter_digest(
        {runners[test['runner_id']]['adapter'] for test in expected}, pinned_runner_hash)
    runner_identity = report.get('runner_identity')
    if (not isinstance(runner_identity, dict)
            or not schema_matches(runner_identity.get('capability'), 'band-traceability/v1')
            or runner_identity.get('adapter_digest') != expected_adapter_digest):
        raise NotIntegrable('traceability runner differs from the task-base pinned runner')

    executions = report.get('executions')
    cases = report.get('cases')
    if (not isinstance(executions, list) or not executions
            or not isinstance(cases, list)):
        raise NotIntegrable(
            'migration_required/incomplete: traceability report lacks a complete execution/case inventory'
        )
    tests_by_runner: dict[str, dict] = {}
    for test_id, test in expected_by_id.items():
        tests_by_runner.setdefault(test['runner_id'], {})[test_id] = test
    execution_by_id = {}
    execution_by_runner = {}
    phases = set()
    prefix = f'work/{work_id}/traceability/runs/{run_id}/'
    for execution in executions:
        if not isinstance(execution, dict):
            raise NotIntegrable('malformed traceability execution')
        execution_id = execution.get('id')
        runner_id = execution.get('runner_id')
        runner = runners.get(runner_id) if isinstance(runner_id, str) else None
        phase = execution.get('phase')
        if (not isinstance(execution_id, str) or not execution_id
                or execution_id in execution_by_id or runner is None
                or runner_id not in tests_by_runner or runner_id in execution_by_runner):
            raise NotIntegrable('traceability execution is outside the accepted runner scope')
        if (execution.get('argv') != runner.get('argv')
                or execution.get('adapter') != runner.get('adapter')):
            raise NotIntegrable('traceability execution runner/argv differs from the accepted plan')
        if phase not in {'red', 'final_green'}:
            raise NotIntegrable('traceability run phase is unsupported')
        if (execution.get('source_sha') != candidate or execution.get('collection_status') != 'ok'
                or type(execution.get('exit_code')) is not int):
            raise NotIntegrable('traceability execution is incomplete or collected from another source')
        relative = execution.get('output_artifact')
        if (not isinstance(relative, str) or not relative.startswith(prefix)
                or Path(relative).is_absolute() or '..' in Path(relative).parts):
            raise NotIntegrable('traceability output path is outside the selected run')
        output = root / relative
        try:
            output_raw = output.read_bytes()
        except OSError as exc:
            raise NotIntegrable('traceability output log is missing') from exc
        output_digest = hashlib.sha256(output_raw).hexdigest()
        if output.is_symlink() or output_digest != execution.get('output_digest'):
            raise NotIntegrable('traceability output log digest/binding is invalid')
        execution_by_id[execution_id] = execution
        execution_by_runner[runner_id] = execution
        phases.add(phase)
    if set(execution_by_runner) != set(tests_by_runner) or len(phases) != 1:
        raise NotIntegrable('traceability executions do not cover accepted runners in one phase')
    phase = next(iter(phases))

    seen = set()
    seen_by_runner: dict[str, set[str]] = {runner_id: set() for runner_id in tests_by_runner}
    behavior_red = False
    behavior_red_executions = set()
    setup_error_executions = set()
    for case in cases:
        if not isinstance(case, dict):
            raise NotIntegrable('malformed traceability case')
        test_id = case.get('test_id')
        test = expected_by_id.get(test_id) if isinstance(test_id, str) else None
        execution_id = case.get('execution_id')
        execution = execution_by_id.get(execution_id) if isinstance(execution_id, str) else None
        if (test is None or test_id in seen
                or (case.get('runner_id'), case.get('case_id')) !=
                   (test.get('runner_id'), test.get('case_id'))
                or execution is None or case.get('runner_id') != execution.get('runner_id')
                or case.get('phase') != execution.get('phase')
                or case.get('source_sha') != candidate):
            raise NotIntegrable('traceability case is outside its accepted execution/phase binding')
        seen.add(test_id)
        seen_by_runner[test.get('runner_id')].add(test_id)
        expected_sources = {
            name: hashlib.sha256(subprocess.run(
                ['git', 'show', f'{candidate}:{name}'], cwd=root,
                check=True, capture_output=True,
            ).stdout).hexdigest()
            for name in test.get('source_paths', [])
        }
        if case.get('source_digests') != expected_sources:
            raise NotIntegrable('traceability case source digest does not match its candidate')
        outcome = case.get('outcome')
        if outcome == 'failed' and case.get('failure_kind') == 'behavior_assertion':
            if execution['phase'] != 'red' or execution['exit_code'] == 0:
                raise NotIntegrable('behavior assertion failure is not bound to a failing Red execution')
            behavior_red = True
            behavior_red_executions.add(execution['id'])
        elif (outcome == 'error' and case.get('failure_kind') == 'setup_or_runtime_error'
              and execution['phase'] == 'red'):
            # A setup/runtime error belongs to this case only. It must not
            # erase a sibling case's independently recorded behavior Red.
            if execution['exit_code'] == 0:
                raise NotIntegrable('setup/runtime error is bound to a passing execution')
            setup_error_executions.add(execution['id'])
        elif outcome != 'passed':
            raise NotIntegrable('traceability case contains an error or unsupported outcome')
        if execution['phase'] == 'final_green' and outcome != 'passed':
            raise NotIntegrable('final Green requires every mapped case to pass')
    if seen != set(expected_by_id):
        raise NotIntegrable('traceability run does not cover the complete accepted task scope')
    if any(seen_by_runner[runner_id] != set(expected)
           for runner_id, expected in tests_by_runner.items()):
        raise NotIntegrable('traceability execution does not cover its accepted runner cases')
    if phase == 'red' and (not behavior_red or not any(e['exit_code'] != 0 for e in executions)):
        raise NotIntegrable('Red requires a collected behavior assertion failure')
    if phase == 'red' and any(
            e['exit_code'] != 0
            and e['id'] not in behavior_red_executions | setup_error_executions
            for e in executions):
        raise NotIntegrable('failing Red execution has no mapped behavior or setup error')
    if phase == 'final_green' and (behavior_red or any(e['exit_code'] != 0 for e in executions)):
        raise NotIntegrable('final Green requires all mapped cases to pass')
    for case in cases:
        execution = execution_by_id[case['execution_id']]
        if (case.get('output_artifact') != execution.get('output_artifact')
                or case.get('output_digest') != execution.get('output_digest')):
            raise NotIntegrable('traceability case output binding differs from its execution')

    ledger_row = {
        'run_id': run_id,
        'digest': hashlib.sha256(json.dumps(report, sort_keys=True, separators=(',', ':')).encode()).hexdigest(),
        'phase': phase,
        'scope': 'task',
        'task_id': task_id,
        'candidate_sha': candidate,
        'spec_digest': report['spec_digest'],
        'plan_digest': report['plan_digest'],
    }
    if historical_context:
        current_contracts, original_contracts, decisions, current_sha, adoption_context = historical_context
        try:
            from verification.traceability.evidence import validate_historical_continuity
            validate_historical_continuity(root, work_id, original_contracts, current_contracts,
                                           report, ledger_row, decisions, current_sha,
                                           adoption_context=adoption_context)
        except TraceabilityInvalid as exc:
            raise NotIntegrable(str(exc)) from exc
    return report, ledger_row


def validate_task_verification_report(root: Path, work_id: str, task_id: str,
                                      candidate: Candidate, state: dict) -> tuple[dict, dict, dict]:
    """Validate the exact immutable test-run report named by TaskResult."""
    import re

    reference = candidate.result.get('verification_report')
    if (not isinstance(reference, dict)
            or not schema_matches(reference.get('schema'), 'band-task-verification-report/v1')
            or reference.get('candidate_sha') != candidate.identity['candidate_sha']):
        raise NotIntegrable('TaskResult verification_report identity/schema mismatch')
    run_id = reference.get('run_id')
    if not isinstance(run_id, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,128}', run_id):
        raise NotIntegrable('TaskResult verification_report run_id is invalid')
    expected_path = f'work/{work_id}/traceability/runs/{run_id}/results.json'
    if reference.get('report_path') != expected_path:
        raise NotIntegrable('TaskResult verification_report path does not match its run_id')
    unresolved = root / expected_path
    report_path = unresolved.resolve()
    if unresolved.is_symlink() or not report_path.is_relative_to(root.resolve()):
        raise NotIntegrable('TaskResult verification_report path escapes the repository')
    try:
        raw = report_path.read_bytes()
    except OSError as exc:
        raise NotIntegrable(f'TaskResult verification_report is unavailable: {exc}') from exc
    if digest(raw) != reference.get('sha256'):
        raise NotIntegrable('TaskResult verification_report digest mismatch')
    report, row = _execution_row(root, work_id, task_id, run_id, state=state)
    if (row.get('phase') != 'final_green'
            or row.get('candidate_sha') != candidate.identity['candidate_sha']
            or report.get('candidate_sha') != candidate.identity['candidate_sha']):
        raise NotIntegrable('TaskResult verification_report is not a final Green for this candidate')
    return report, row, {
        'schema': 'band-task-verification-report/v1',
        'candidate_sha': candidate.identity['candidate_sha'],
        'run_id': run_id,
        'report_path': expected_path,
        'sha256': reference['sha256'],
    }


def verification_report_receipt(root: Path, work_id: str, task_id: str,
                                candidate: Candidate, state: dict) -> dict:
    """Record a validated run report as integration evidence without rerunning it."""
    report, row, reference = validate_task_verification_report(
        root, work_id, task_id, candidate, state)
    if work_id == 'continuation-recovery' and task_id == 'CR-3':
        migration = _authorized_cr3_migration(root, candidate)
    else:
        migration = None
    executions = {item['id']: item for item in report['executions']}
    checks = []
    for case in report['cases']:
        execution = executions[case['execution_id']]
        checks.append({
            'id': case['test_id'], 'tier': 'mandatory',
            'command': ' '.join(execution['argv']), 'status': 'pass',
            'exit_code': execution['exit_code'],
            'evidence': execution['output_artifact'],
            'output_digest': execution['output_digest'],
        })
    evidence = dict(candidate.identity, schema='band-integration-evidence/v1',
                    result='pass', result_digest=candidate.result_digest,
                    checks=checks, tree_sha=git(root, 'rev-parse',
                                                f"{candidate.identity['candidate_sha']}^{{tree}}"),
                    traceability_run_ids=[reference['run_id']],
                    task_verification_report=reference,
                    task_report_digest=row['digest'],
                    runner_sha=candidate.identity['base_sha'],
                    runner_digest=(report.get('runner_identity') or {}).get('adapter_digest'),
                    traceability_plan_digest=row['plan_digest'])
    if migration:
        evidence.update({
            'coordinator_sha': migration['coordinator_sha'],
            'coordinator_tree': migration['coordinator_tree'],
            'verifier_sha': migration['verifier_sha'],
            'verifier_tree': migration['verifier_tree'],
            'p1_spec_digest': migration['p1_spec_digest'],
            'p1_plan_digest': migration['p1_plan_digest'],
            'p1_contract_sha': candidate.result.get('contract_sha'),
            'migration_binding_digest': canonical_digest(migration),
        })
    from tempfile import mkdtemp
    evidence_dir = root / 'work' / work_id / 'inner-loop' / 'evidence'
    evidence_dir.mkdir(parents=True, exist_ok=True)
    record_dir = Path(mkdtemp(prefix=f'verify-{reference["run_id"][:8]}-',
                              dir=evidence_dir))
    record_path = record_dir / 'integration.json'
    evidence['record_path'] = str(record_path.relative_to(root))
    record_path.write_text(json.dumps(evidence, indent=2) + '\n')
    return evidence


def _checkpoint_run_locked(root: Path, work_id: str, task_id: str, run_id: str,
                           state: dict) -> dict:
    """Finalize a validated report under an already-held coordinator state lock."""
    task = (state.get('tasks') or {}).get(task_id) or {}
    if task.get('status') != 'running':
        raise NotIntegrable('traceability run can only finalize for the active task attempt')
    report, row = _execution_row(root, work_id, task_id, run_id, state=state)
    traceability = root / 'work' / work_id / 'traceability'
    ledger_path = traceability / 'executions.json'
    ledger_lock = traceability / 'executions.lock'
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    import fcntl
    with ledger_lock.open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            try:
                entries = json.loads(ledger_path.read_text(encoding='utf-8'))
            except FileNotFoundError:
                entries = []
            except (OSError, ValueError) as exc:
                raise NotIntegrable(f'cannot read execution ledger: {exc}') from exc
            if not isinstance(entries, list) or any(not isinstance(item, dict) for item in entries):
                raise NotIntegrable('execution ledger has an unsupported shape')
            matches = [item for item in entries if item.get('run_id') == run_id]
            if matches and (len(matches) != 1 or matches[0] != row):
                raise NotIntegrable('execution ledger contains a conflicting run identity')
            if not matches:
                entries.append(row)
                from verification.traceability.evidence import write_json
                write_json(ledger_path, entries)
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)
    recorded = task.setdefault('evidence', {}).setdefault('traceability_runs', [])
    prior = [item for item in recorded if isinstance(item, dict) and item.get('run_id') == run_id]
    summary = {key: row[key] for key in ('run_id', 'digest', 'phase', 'task_id',
                                         'candidate_sha', 'spec_digest', 'plan_digest')}
    if prior and (len(prior) != 1 or prior[0] != summary):
        raise NotIntegrable('coordinator state contains a conflicting run identity')
    if not prior:
        recorded.append(summary)
    return summary


def checkpoint_run(root: Path, work_id: str, task_id: str, run_id: str) -> dict:
    """Validate, idempotently ledger and checkpoint one standalone task run."""
    from inner_loop.checkpoint import read_checkpoint, publish
    from inner_loop.state import load_state, state_lock, _write_state, state_path
    with state_lock(root, work_id):
        state = load_state(root, work_id)
        current = read_checkpoint(root, work_id)
        if current is None or current[1] != state:
            raise NotIntegrable('coordinator state differs from its retained checkpoint')
        from inner_loop.graph import load_graph
        from inner_loop.recovery import require_safe
        require_safe(root, work_id, load_graph(root, work_id), state)
        summary = _checkpoint_run_locked(root, work_id, task_id, run_id, state)
        state['revision'] = int(state['revision']) + 1
        publish(root, work_id, state)
        _write_state(state_path(root, work_id), state)
    return summary


def preflight_run(root: Path, work_id: str, task_id: str, run_id: str) -> dict:
    """Read-only validation of one run selected from an interrupted attempt."""
    from inner_loop.checkpoint import is_checkpoint_state_ancestor, read_checkpoint
    from inner_loop.state import load_state

    checkpoint = read_checkpoint(root, work_id)
    if checkpoint is None:
        raise NotIntegrable('preflight requires a retained coordinator checkpoint')
    checkpoint_sha, state, _checkpoint_files = checkpoint
    state_path = root / 'work' / work_id / 'inner-loop' / 'state.json'
    cache_status = 'missing'
    if state_path.exists():
        try:
            cached = json.loads(state_path.read_bytes())
        except (OSError, ValueError) as exc:
            raise NotIntegrable(f'preflight coordinator cache is unreadable: {exc}') from exc
        if cached == state:
            cache_status = 'current'
        elif (isinstance(cached, dict) and type(cached.get('revision')) is int
              and cached['revision'] < int(state.get('revision', -1))
              and is_checkpoint_state_ancestor(root, work_id, cached, checkpoint_sha)):
            cache_status = 'older'
        else:
            raise NotIntegrable('preflight coordinator cache conflicts with retained checkpoint')
    task = (state.get('tasks') or {}).get(task_id) or {}
    if task.get('status') != 'interrupted':
        raise NotIntegrable('preflight-run requires an interrupted task')
    report, row = _execution_row(root, work_id, task_id, run_id, state=state)
    summaries = [summary for attempt in task.get('attempt_history', [])
                 for summary in attempt.get('execution_runs', [])
                 if isinstance(summary, dict) and summary.get('run_id') == run_id]
    if summaries and (len(summaries) != 1 or summaries[0] != row):
        raise NotIntegrable('preflight run differs from retained attempt history')
    ledger_path = root / 'work' / work_id / 'traceability' / 'executions.json'
    try:
        rows = json.loads(ledger_path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        raise NotIntegrable(f'preflight execution ledger is unavailable: {exc}') from exc
    if not isinstance(rows, list) or rows.count(row) != 1:
        raise NotIntegrable('preflight run is missing or conflicting in the execution ledger')
    return {
        'schema': 'band-inner-loop-preflight/v1', 'status': 'valid', 'read_only': True,
        'work_id': work_id, 'task_id': task_id, 'run_id': run_id,
        'phase': row['phase'], 'candidate_sha': row['candidate_sha'],
        'spec_digest': row['spec_digest'], 'plan_digest': row['plan_digest'],
        'report_digest': row['digest'], 'checkpoint_sha': checkpoint_sha,
        'cache_status': cache_status,
        'assessment': 'original report, pinned runner, accepted contract and retained ledger row agree',
    }


def artifact(root: Path, name: str) -> tuple[str, str]:
    path = (root / name).resolve()
    try:
        if name == POLICY and (root / '.band/binding.json').is_file():
            runtime = Path(os.environ.get('BAND_RUNTIME') or Path(__file__).resolve().parents[3])
            sys.path.insert(0, str(runtime / '.agents/band'))
            from verification.traceability.contracts import policy_digest
            return name, policy_digest(root)
        relative = str(path.relative_to(root.resolve()))
        return relative, digest(path.read_bytes())
    except (OSError, ValueError) as exc:
        raise NotIntegrable(f'review/policy artifact must exist inside repository: {name}') from exc


def _record_review(root: Path, work_id: str, task_id: str, reviewer: str, policy: str,
                   evidence: str, verdict: str = 'APPROVED', boundary: str = 'ok') -> dict:
    """Coordinator records an attributable delegated decision, bound to result bytes."""
    if not reviewer.strip() or policy != POLICY:
        raise NotIntegrable(f'reviewer identity and canonical policy {POLICY} required')
    if verdict not in {'APPROVED', 'REJECTED'} or boundary not in {'ok', 'extras', 'glob_too_narrow'}:
        raise NotIntegrable('invalid review verdict/boundary')
    with state_transaction(root, work_id, update_review=True) as doc:
        candidate = read_candidate(root, work_id, task_id, doc)
        if verdict == 'APPROVED':
            check_integrable(candidate.result, root=root,
                             candidate_sha=candidate.identity['candidate_sha'],
                             accepted_plan_digest=doc['tasks'][task_id].get('accepted_plan_digest'))
        evidence_path, evidence_digest = artifact(root, evidence)
        _, policy_digest = artifact(root, policy)
        review = dict(candidate.identity, result_digest=candidate.result_digest,
                      reviewer=reviewer, policy=policy, policy_digest=policy_digest,
                      evidence=evidence_path, evidence_digest=evidence_digest,
                      verdict=verdict, boundary=boundary,
                      exemption_reason=(candidate.result['exemption'].get('reason')
                                        if isinstance(candidate.result.get('exemption'), dict) else None))
        doc['tasks'][task_id]['evidence']['review'] = review
    return review


def record_review(root: Path, work_id: str, task_id: str, reviewer: str, policy: str,
                  evidence: str, verdict: str = 'APPROVED', boundary: str = 'ok', *,
                  selected_task_id=None, selected_execution=None, delivery_task_id=None) -> dict:
    """Bind adopted task review to its explicit captured Task identity."""
    try:
        from engineering_model.workflow import adopted, workflow_admission
    except ModuleNotFoundError:
        from _band.scripts.engineering_model.workflow import adopted, workflow_admission
    if (selected_task_id is None and selected_execution is None
            and delivery_task_id is None and adopted(root, work_id)):
        delivery_task_id = task_id
    if selected_task_id is None and selected_execution is None and delivery_task_id is None:
        return _record_review(root, work_id, task_id, reviewer, policy, evidence, verdict, boundary)
    with workflow_admission(root, work_id, selected_task_id=selected_task_id,
                            selected_execution=selected_execution, delivery_task_id=delivery_task_id):
        return _record_review(root, work_id, task_id, reviewer, policy, evidence, verdict, boundary)


def validate_review(root: Path, task: dict, candidate: Candidate) -> dict:
    review = (task.get('evidence') or {}).get('review') or {}
    expected = dict(candidate.identity, result_digest=candidate.result_digest)
    if any(review.get(k) != v for k, v in expected.items()):
        raise NotIntegrable('missing or stale coordinator-recorded review for candidate/result')
    if (review.get('verdict') != 'APPROVED' or review.get('boundary') != 'ok'
            or not str(review.get('reviewer') or '').strip() or review.get('policy') != POLICY):
        raise NotIntegrable('coordinator review must be APPROVED with boundary ok, reviewer and policy')
    for name in ('evidence', 'policy'):
        _, current = artifact(root, review[name])
        if current != review.get(name + '_digest'):
            raise NotIntegrable(f'stale review {name} artifact')
    if review.get('exemption_reason') != (candidate.result.get('exemption') or {}).get('reason'):
        raise NotIntegrable('exemption reason differs from coordinator review')
    return review


def verification_sources(root: Path, revision: str, *, local_base: str | None = None) -> dict[str, bytes]:
    paths = git(root, 'ls-tree', '-r', '--name-only', revision, '--', PREFIX).splitlines()
    if not paths:
        try:
            return read_pin(root, local_base or revision)
        except (OSError, ValueError) as exc:
            raise NotIntegrable('recorded coordinator base has no pinned verification runner') from exc
    return {name: subprocess.run(['git', 'show', f'{revision}:{name}'], cwd=root,
                                 check=True, capture_output=True).stdout
            for name in paths if executable_source(name)}


def snapshot_runner(root: Path, base_sha: str, destination: Path) -> tuple[Path, str]:
    """Pin verifier and imports to the accepted coordinator base, even in-place."""
    hashes = {}
    for name, raw in verification_sources(root, base_sha).items():
        relative = Path(name).relative_to('.agents/band')
        path = destination / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        hashes[str(relative)] = digest(raw)
    runner = destination / 'verification/run.py'
    if not runner.is_file():
        raise NotIntegrable('recorded coordinator base has no verification runner')
    return runner, digest(json.dumps(hashes, sort_keys=True).encode())


def _pinned_cr3_verifier_sources(root: Path, work_id: str) -> dict:
    """Read the accepted verifier pin from Git before importing verifier code."""
    authority_ref = f'refs/band/accepted-tests/{work_id}'
    try:
        authority_commit = git(root, 'rev-parse', '--verify', authority_ref)
        pin = json.loads(git(root, 'show', f'{authority_commit}:accepted.json'))
    except (NotIntegrable, ValueError) as exc:
        raise NotIntegrable('accepted verifier authority is unavailable before import') from exc
    review = pin.get('plan_review') if isinstance(pin, dict) else None
    migration = review.get('coordinator_migration') if isinstance(review, dict) else None
    if (not isinstance(pin, dict)
            or not schema_matches(pin.get('schema'), 'band-accepted-tests/v1')
            or pin.get('work_id') != work_id
            or pin.get('plan_review_digest') != canonical_digest(review)
            or not isinstance(migration, dict)):
        raise NotIntegrable('accepted verifier authority is invalid before import')
    try:
        review_raw = subprocess.run(
            ['git', 'show', f"{pin['contract_sha']}:{migration['source_review_artifact']}"],
            cwd=root, check=True, capture_output=True).stdout
        source_review = json.loads(review_raw)
    except (KeyError, OSError, subprocess.CalledProcessError, ValueError) as exc:
        raise NotIntegrable('accepted verifier source review is unavailable before import') from exc
    verifier_sources = source_review.get('verifier_source_digests')
    if (hashlib.sha256(review_raw).hexdigest() != migration.get('source_review_digest')
            or source_review.get('decision') != 'APPROVED'
            or not str(source_review.get('reviewer') or '').strip()
            or source_review.get('verifier_sha') != migration.get('verifier_sha')
            or source_review.get('verifier_tree') != migration.get('verifier_tree')
            or not isinstance(verifier_sources, dict) or not verifier_sources):
        raise NotIntegrable('accepted verifier source review is invalid before import')
    verifier_root = root / '.agents' / 'band' / 'verification'
    current_sources = {
        str(path.relative_to(root)) for path in verifier_root.rglob('*.py')
    } if verifier_root.is_dir() else set()
    if current_sources != set(verifier_sources):
        raise NotIntegrable('current verifier source inventory differs from the accepted pin')
    verifier_sha = migration['verifier_sha']
    for name, expected in verifier_sources.items():
        current = (root / name).read_bytes()
        pinned = subprocess.run(['git', 'show', f'{verifier_sha}:{name}'], cwd=root,
                                capture_output=True)
        if (hashlib.sha256(current).hexdigest() != expected or pinned.returncode
                or hashlib.sha256(pinned.stdout).hexdigest() != expected):
            raise NotIntegrable(f'current verifier source differs from the accepted pin: {name}')
    return migration


def _authorized_cr3_migration(root: Path, candidate: Candidate) -> dict:
    """Resolve only the reviewed P1 coordinator/verifier pair for CR-3."""
    identity=candidate.identity
    if (identity.get('work_id')!='continuation-recovery'
        or identity.get('task_id')!='CR-3'
        or identity.get('base_sha')!='2c508ff4248f16a3e3121d33a0fae7297c9b378e'):
        raise NotIntegrable('coordinator migration is limited to the approved CR-3 base and scope')
    pinned_migration = _pinned_cr3_verifier_sources(root, identity['work_id'])
    sys.path.insert(0,str(Path(os.environ.get('BAND_RUNTIME') or root)/'.agents'/'band'))
    try:
        from verification.traceability.evidence import load_accepted
        accepted=load_accepted(root,'continuation-recovery',identity['candidate_sha'],
                               identity['candidate_sha'])
        pin=accepted['pin']
    except Exception as exc:
        raise NotIntegrable(f'accepted P1 migration authority is unavailable: {exc}') from exc
    migration=(pin.get('plan_review') or {}).get('coordinator_migration')
    if migration != pinned_migration:
        raise NotIntegrable('accepted migration binding changed during verifier import')
    required=('coordinator_sha','coordinator_tree','verifier_sha','verifier_tree',
              'original_base_sha','p1_spec_digest','p1_plan_digest','p0_plan_digest',
              'p0_review_identity','p0_review_digest','scope_decision_artifact',
              'scope_decision_digest','integration_output_schema','source_review_artifact',
              'source_review_digest')
    if (not isinstance(migration,dict) or any(not isinstance(migration.get(k),str)
                                               or not migration[k] for k in required)
        or migration.get('work_id')!='continuation-recovery'
        or migration.get('task_id')!='CR-3'
        or migration.get('original_base_sha')!=identity['base_sha']
        or migration.get('p1_spec_digest')!=pin.get('spec_digest')
        or migration.get('p1_plan_digest')!=pin.get('plan_digest')
        or not schema_matches(migration.get('integration_output_schema'), 'band-integration-evidence/v1')):
        raise NotIntegrable('accepted P1 coordinator migration binding is incomplete or stale')
    head=git(root,'rev-parse','HEAD')
    coordinator_tree=git(root,'rev-parse',f"{migration['coordinator_sha']}^{{tree}}")
    verifier_tree=git(root,'rev-parse',f"{migration['verifier_sha']}^{{tree}}")
    ancestry=subprocess.run(['git','merge-base','--is-ancestor',migration['coordinator_sha'],head],
                            cwd=root,capture_output=True)
    if (ancestry.returncode or coordinator_tree!=migration['coordinator_tree']
        or verifier_tree!=migration['verifier_tree']):
        raise NotIntegrable('coordinator/verifier source revisions differ from the reviewed P1 binding')
    try:
        review_proc=subprocess.run(
            ['git','show',f"{pin['contract_sha']}:{migration['source_review_artifact']}"],
            cwd=root,capture_output=True)
        if review_proc.returncode:
            raise OSError('source review is absent from the accepted P1 contract revision')
        review_raw=review_proc.stdout
        source_review=json.loads(review_raw)
    except (OSError,ValueError) as exc:
        raise NotIntegrable('independent coordinator/verifier source review is unavailable') from exc
    if (hashlib.sha256(review_raw).hexdigest()!=migration['source_review_digest']
        or source_review.get('decision')!='APPROVED'
        or source_review.get('coordinator_sha')!=migration['coordinator_sha']
        or source_review.get('coordinator_tree')!=migration['coordinator_tree']
        or source_review.get('verifier_sha')!=migration['verifier_sha']
        or source_review.get('verifier_tree')!=migration['verifier_tree']
        or source_review.get('original_base_sha')!=identity['base_sha']
        or source_review.get('p0_plan_digest')!=migration['p0_plan_digest']
        or source_review.get('review_identity')!=migration['p0_review_identity']
        or source_review.get('review_digest')!=migration['p0_review_digest']
        or not str(source_review.get('reviewer') or '').strip()):
        raise NotIntegrable('independent source review does not approve the exact C/V identities')
    coordinator_sources=source_review.get('coordinator_source_digests')
    verifier_sources=source_review.get('verifier_source_digests')
    if (not isinstance(coordinator_sources,dict) or not coordinator_sources
        or not isinstance(verifier_sources,dict) or not verifier_sources):
        raise NotIntegrable('independent source review omits coordinator/verifier source digests')
    def executable_sources(revision: str, prefix: str) -> set[str]:
        listing=subprocess.run(['git','ls-tree','-r','--name-only',revision,'--',prefix],
                               cwd=root,capture_output=True,text=True)
        if listing.returncode:
            raise NotIntegrable(f'cannot inventory reviewed executable sources under {prefix}')
        return {name for name in listing.stdout.splitlines() if name.endswith('.py')}
    expected_coordinator=executable_sources(migration['coordinator_sha'],'_band/scripts/inner_loop')
    expected_verifier=executable_sources(migration['verifier_sha'],'.agents/band/verification')
    if (set(coordinator_sources)!=expected_coordinator
        or set(verifier_sources)!=expected_verifier):
        raise NotIntegrable('independent source review does not bind the complete executable source inventory')
    for name,expected in coordinator_sources.items():
        for revision in (migration['coordinator_sha'],head):
            raw=subprocess.run(['git','show',f'{revision}:{name}'],cwd=root,capture_output=True)
            if raw.returncode or hashlib.sha256(raw.stdout).hexdigest()!=expected:
                raise NotIntegrable(f'independently reviewed coordinator source changed: {name}')
    for name,expected in verifier_sources.items():
        raw=subprocess.run(['git','show',f"{migration['verifier_sha']}:{name}"],cwd=root,
                           capture_output=True)
        if raw.returncode or hashlib.sha256(raw.stdout).hexdigest()!=expected:
            raise NotIntegrable(f'independently reviewed verifier source changed: {name}')
    decision_raw=subprocess.run(['git','show',f"{pin['contract_sha']}:{migration['scope_decision_artifact']}"],
                                cwd=root,capture_output=True)
    if (decision_raw.returncode
        or hashlib.sha256(decision_raw.stdout).hexdigest()!=migration['scope_decision_digest']):
        raise NotIntegrable('P1 migration does not bind the submitted human scope decision')
    exception_declarations=(pin.get('plan_review') or {}).get('historical_red_exceptions') or []
    if (len(exception_declarations)!=1
        or exception_declarations[0].get('work_id')!='continuation-recovery'
        or exception_declarations[0].get('task_id')!='CR-3'
        or exception_declarations[0].get('test_id')!='CR-T21'
        or exception_declarations[0].get('decision_artifact')!=migration['scope_decision_artifact']
        or exception_declarations[0].get('decision_digest')!=migration['scope_decision_digest']):
        raise NotIntegrable('P1 migration and exact T21 human decision do not agree')
    return migration


def plan_identity(checkout: Path, runner: Path) -> tuple[str, list[dict]]:
    # Resolve plans through pinned imports in a separate process. The current
    # coordinator checkout may already contain candidate changes to those files.
    code = '''
import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from verification import plan as plans
from verification.plan import load_plan,expand_plan
root=Path(sys.argv[2]);plan=load_plan(root);checks=expand_plan(root,plan)
def preset_path(name):
    if hasattr(plans,'preset_path'):
        return plans.preset_path(root,name)
    return root/'.agents/band/verification/presets'/f'{name}.yaml'
sources={'.agents/verification.yaml':root/'.agents/verification.yaml'}
sources.update({f'.agents/band/verification/presets/{n}.yaml':preset_path(n) for n in plan.get('presets') or []})
data={'plan':plan,'expanded_checks':checks,
      'sources':{name:hashlib.sha256(p.read_bytes()).hexdigest() for name,p in sources.items()}}
print(json.dumps({'digest':hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest(),'checks':checks}))
'''
    proc = subprocess.run([sys.executable, '-c', code, str(runner.parent.parent), str(checkout)],
                          cwd=checkout, capture_output=True, text=True)
    if proc.returncode:
        raise NotIntegrable('candidate CheckPlan could not load: ' + proc.stderr.strip())
    data = json.loads(proc.stdout)
    checks = data['checks']
    if not checks or not any(c.get('tier', 'mandatory') == 'mandatory' for c in checks):
        raise NotIntegrable('empty CheckPlan or zero mandatory checks')
    return data['digest'], checks


def verify_candidate(root: Path, candidate: Candidate) -> dict:
    identity = candidate.identity
    directory = root / 'work' / identity['work_id'] / 'inner-loop' / 'evidence'
    directory.mkdir(parents=True, exist_ok=True)
    out = Path(tempfile.mkdtemp(prefix='verify-', dir=directory))
    report = dict(identity, schema='band-integration-evidence/v1', result='fail',
                  result_digest=candidate.result_digest, checks=[], traceability_run_ids=[],
                  evidence_path=str((out / 'verification.json').relative_to(root)),
                  log_path=str((out / 'output.log').relative_to(root)))
    try:
        migration=None
        verifier_sha=identity['base_sha']
        if identity.get('work_id')=='continuation-recovery' and identity.get('task_id')=='CR-3':
            migration=_authorized_cr3_migration(root,candidate)
            verifier_sha=migration['verifier_sha']
            historical_runner=subprocess.run(
                ['git','show',f"{identity['base_sha']}:.agents/band/verification/traceability/unittest_runner.py"],
                cwd=root,capture_output=True)
            if historical_runner.returncode:
                # The original task base predates the product path rename.
                historical_runner=subprocess.run(
                    ['git','show',f"{identity['base_sha']}:.agents/ask/verification/traceability/unittest_runner.py"],
                    cwd=root,capture_output=True)
            if historical_runner.returncode:
                raise NotIntegrable('original task base has no historical runner identity')
            report.update({
                'original_task_base_sha':identity['base_sha'],
                'historical_runner_digest':hashlib.sha256(historical_runner.stdout).hexdigest(),
                'coordinator_sha':migration['coordinator_sha'],
                'coordinator_tree':migration['coordinator_tree'],
                'verifier_sha':verifier_sha,
                'verifier_tree':migration['verifier_tree'],
                'p1_spec_digest':migration['p1_spec_digest'],
                'p1_plan_digest':migration['p1_plan_digest'],
                'p1_contract_sha':candidate.result.get('contract_sha'),
                'migration_binding_digest':canonical_digest(migration),
            })
        with tempfile.TemporaryDirectory(prefix='ask-candidate-') as tmp:
            runner, report['runner_digest'] = snapshot_runner(root, verifier_sha, Path(tmp) / 'trusted')
            report['runner_sha'] = verifier_sha
            capability_file=runner.parent/'traceability/__init__.py'
            import ast
            capability=None
            if capability_file.is_file():
                try:
                    for statement in ast.parse(capability_file.read_text()).body:
                        if isinstance(statement,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='CAPABILITY' for t in statement.targets):
                            capability=ast.literal_eval(statement.value)
                except (SyntaxError,ValueError):
                    capability=None
            if not schema_matches(capability, 'band-traceability/v1'):
                raise NotIntegrable('migration_required: pinned runner has no supported traceability capability')
            checkout = Path(tmp) / 'checkout'
            git(root, 'worktree', 'add', '--detach', str(checkout), identity['candidate_sha'])
            try:
                if (runner.parent / 'presets').is_dir() and (checkout / PREFIX).exists():
                    raise NotIntegrable('candidate contains verifier files owned by the local Karband installation')
                report['tree_sha'] = git(checkout, 'rev-parse', 'HEAD^{tree}')
                report['checkplan_digest'], expected = plan_identity(checkout, runner)
                env = dict(os.environ, BAND_ROOT=str(checkout), VERIFY_JSON=str(out / 'verification.json'),
                           BAND_RUNTIME=str(Path(os.environ.get('BAND_RUNTIME') or root).resolve()),
                           VERIFY_OUT_DIR=str(out), BAND_WORK_ID=identity['work_id'],
                           # Keep verifier code pinned to base, but load accepted
                           # obligations from the candidate. A reviewed amendment
                           # may be accepted after this task's original base.
                           BAND_TRACEABILITY_ANCHOR_SHA=identity['candidate_sha'],
                           BAND_TRACEABILITY_RUNTIME_ROOT=str(root), BAND_TRACEABILITY_SCOPE='task',
                           BAND_TRACEABILITY_TASK_ID=identity['task_id'])
                with (out / 'output.log').open('w') as log:
                    proc = subprocess.run([sys.executable, str(runner)],
                                          cwd=checkout, env=env, stdout=log, stderr=subprocess.STDOUT)
                try:
                    executed = json.loads((out / 'verification.json').read_bytes())
                except (OSError, ValueError) as exc:
                    raise NotIntegrable('candidate verification produced no valid result') from exc
                checks = executed.get('checks') if isinstance(executed, dict) else None
                if not isinstance(checks, list) or not all(isinstance(c, dict) for c in checks):
                    raise NotIntegrable('malformed candidate check results')
                report['checks'] = checks
                identities = lambda cs: [(c.get('id', c.get('command')), c.get('tier', 'mandatory'), c.get('command')) for c in cs]
                if (proc.returncode != 0 or not schema_matches(executed.get('schema'), 'band-verify-result/v1')
                        or executed.get('commit_sha') != identity['candidate_sha']
                        or executed.get('result') != 'pass' or identities(checks) != identities(expected)
                        or any(type(c.get('exit_code')) is not int or c['exit_code'] != 0
                               or c.get('status') != 'pass' for c in checks)):
                    raise NotIntegrable('required candidate verification failed or mismatched its CheckPlan: ' + str(executed.get('error', '')))
                completion_path = (root / 'work' / identity['work_id'] / 'traceability' / 'completion.json')
                try:
                    completion_raw = completion_path.read_bytes()
                    completion = json.loads(completion_raw)
                except (OSError, ValueError) as exc:
                    raise NotIntegrable('trusted verification produced no valid completion receipt') from exc
                if (not isinstance(completion, dict) or completion.get('status') != 'pass'
                        or completion.get('candidate_sha') != identity['candidate_sha']
                        or completion.get('scope') != 'task'
                        or completion.get('task_id') != identity['task_id']):
                    raise NotIntegrable('completion receipt is not bound to this verified task candidate')
                static_path = root / 'work' / identity['work_id'] / 'traceability' / (
                    f"static-{identity['candidate_sha']}.json")
                try:
                    static_raw = static_path.read_bytes()
                    static_receipt = json.loads(static_raw)
                except (OSError, ValueError) as exc:
                    raise NotIntegrable('trusted verification produced no valid static receipt') from exc
                if (not isinstance(static_receipt, dict)
                        or static_receipt.get('candidate_sha') != identity['candidate_sha']
                        or static_receipt.get('result') != 'pass'):
                    raise NotIntegrable('static receipt is not bound to this verified task candidate')
                report['static_receipt_digest'] = hashlib.sha256(static_raw).hexdigest()
                prefix = f"work/{identity['work_id']}/traceability/runs/"
                selected_runs = set()
                artifacts = completion.get('execution_artifacts')
                if not isinstance(artifacts, list):
                    raise NotIntegrable('completion receipt has no execution artifact inventory')
                for artifact_name in artifacts:
                    if not isinstance(artifact_name, str) or not artifact_name.startswith(prefix):
                        continue
                    parts = Path(artifact_name).parts
                    if len(parts) < 5 or parts[3] != 'runs' or not parts[4]:
                        raise NotIntegrable('completion receipt contains an unsafe run artifact path')
                    run_path = root / prefix / parts[4] / 'results.json'
                    try:
                        run = json.loads(run_path.read_bytes())
                    except (OSError, ValueError) as exc:
                        raise NotIntegrable('completion receipt names an unavailable run report') from exc
                    if (not isinstance(run, dict) or not schema_matches(run.get('schema'), 'band-test-results/v1')
                            or run.get('run_id') != parts[4]):
                        raise NotIntegrable('completion receipt names an invalid run report')
                    # Completion retains historical proof from other tasks as
                    # well. Only this task's reports are coordinator milestones;
                    # the full checkpoint continues to retain all raw proof.
                    if run.get('scope') != 'task' or run.get('task_id') != identity['task_id']:
                        continue
                    selected_runs.add(parts[4])
                report['traceability_run_ids'] = sorted(selected_runs)
                report['completion_digest'] = hashlib.sha256(completion_raw).hexdigest()
                if migration and (
                    report.get('original_task_base_sha') != identity['base_sha']
                    or report.get('coordinator_sha') != migration['coordinator_sha']
                    or report.get('verifier_sha') != migration['verifier_sha']
                    or report.get('verifier_tree') != migration['verifier_tree']
                    or report.get('migration_binding_digest') != canonical_digest(migration)
                    or report.get('p1_spec_digest') != migration['p1_spec_digest']
                    or report.get('p1_plan_digest') != migration['p1_plan_digest']
                    or report.get('p1_contract_sha') != candidate.result.get('contract_sha')
                    or completion.get('candidate_sha') != identity['candidate_sha']
                    or completion.get('task_id') != identity['task_id']
                    or completion.get('scope') != 'task'
                    or not report.get('traceability_run_ids')
                ):
                    raise NotIntegrable('coordinator migration integration receipt is incomplete or mismatched')
                if (git(checkout, 'rev-parse', 'HEAD') != identity['candidate_sha']
                        or git(checkout, 'status', '--porcelain')
                        or plan_identity(checkout, runner)[0] != report['checkplan_digest']):
                    raise NotIntegrable('candidate source/CheckPlan changed during verification')
                report['result'] = 'pass'
            finally:
                git(root, 'worktree', 'remove', '--force', str(checkout))
    except NotIntegrable as exc:
        report['error'] = str(exc)
        raise
    except (OSError, ValueError) as exc:
        report['error'] = str(exc)
        raise NotIntegrable(f'candidate verification could not execute: {exc}') from exc
    finally:
        report_path = out / 'integration.json'
        report['record_path'] = str(report_path.relative_to(root))
        report_path.write_text(json.dumps(report, indent=2) + '\n')
    return report


def reuse_checkpointed_verification(root: Path, work_id: str, task: dict,
                                    candidate: Candidate) -> dict | None:
    """Return an exact retained passing receipt when pre-FF recovery can reuse it."""
    evidence = (task.get('evidence') or {}).get('verification')
    expected_digest = (task.get('evidence') or {}).get('verification_record_digest')
    if not isinstance(evidence, dict) or evidence.get('result') != 'pass':
        return None
    identity = dict(candidate.identity, result_digest=candidate.result_digest)
    if any(evidence.get(key) != value for key, value in identity.items()):
        return None
    record_path = evidence.get('record_path')
    if not isinstance(record_path, str):
        return None
    unresolved_path = root / record_path
    path = unresolved_path.resolve()
    if unresolved_path.is_symlink() or not path.is_relative_to(root.resolve()):
        return None
    try:
        raw = path.read_bytes()
        recorded = json.loads(raw)
    except (OSError, ValueError):
        return None
    if (not isinstance(expected_digest, str) or digest(raw) != expected_digest
            or recorded != evidence):
        return None
    if isinstance(evidence.get('task_verification_report'), dict):
        try:
            from inner_loop.state import load_state
            state = load_state(root, work_id)
            if evidence.get('task_verification_report') != candidate.result.get('verification_report'):
                return None
            _report, row, reference = validate_task_verification_report(
                root, work_id, candidate.identity['task_id'], candidate, state)
            tree_sha = git(root, 'rev-parse', f"{candidate.identity['candidate_sha']}^{{tree}}")
        except (NotIntegrable, OSError, ValueError):
            return None
        task_state = (state.get('tasks') or {}).get(candidate.identity['task_id']) or {}
        recorded_runs = (task_state.get('evidence') or {}).get('traceability_runs') or []
        summary = {key: row[key] for key in ('run_id', 'digest', 'phase', 'task_id',
                                             'candidate_sha', 'spec_digest', 'plan_digest')}
        if (reference != evidence['task_verification_report']
                or row.get('digest') != evidence.get('task_report_digest')
                or evidence.get('traceability_run_ids') != [reference['run_id']]
                or tree_sha != evidence.get('tree_sha') or summary not in recorded_runs):
            return None
        return evidence
    try:
        completion_raw = (root / 'work' / work_id / 'traceability' / 'completion.json').read_bytes()
    except OSError:
        return None
    if digest(completion_raw) != evidence.get('completion_digest'):
        return None
    try:
        tree_sha = git(root, 'rev-parse', f"{candidate.identity['candidate_sha']}^{{tree}}")
    except NotIntegrable:
        return None
    if tree_sha != evidence.get('tree_sha'):
        return None
    if not isinstance(evidence.get('traceability_run_ids'), list):
        return None
    return evidence
