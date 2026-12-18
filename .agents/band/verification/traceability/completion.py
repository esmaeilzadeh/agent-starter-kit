"""One policy evaluator for Verify, integration, acceptance and result recording."""
from __future__ import annotations
from .schema_ids import schema_matches
from pathlib import Path
import json
import subprocess
from . import CAPABILITY
from .adapters import adapter_digest
from .contracts import policy_digest, Invalid, POLICY, digest, file_digest, load, slug, text
from .coverage import scoped_tests, validate_plan
from .evidence import (file_digest_bytes, git, policy_digest_at, read_at, review_errors,
                       runtime_digest_at, source_changes,
                       source_digests,load_accepted,load_historical_accepted,
                       validate_historical_continuity)


def _require_red_source_ancestor(root, red_sha, candidate_sha):
    command=['git','merge-base','--is-ancestor',red_sha,candidate_sha]
    result=subprocess.run(command,cwd=root,capture_output=True,text=True)
    if result.returncode==0:return
    if result.returncode==1:
        raise Invalid(f'red source commit {red_sha} is not an ancestor of final candidate {candidate_sha}')
    detail=result.stderr.strip() or f"{' '.join(command)} failed with exit code {result.returncode}"
    raise Invalid(detail)


def evidence_state(error):
    """Distinguish absent local evidence from present but invalid evidence."""
    cause=error
    while cause is not None:
        if isinstance(cause,FileNotFoundError):return 'unavailable'
        cause=cause.__cause__
    if str(error)=='migration_required: missing coordinator accepted-tests ref':return 'unavailable'
    return 'invalid'


def evaluate_completion(contracts, review, executions, trusted_context):
    root=Path(trusted_context['root']).resolve();sha=trusted_context['candidate_sha']
    scope=trusted_context.get('scope','workstream');task_id=trusted_context.get('task_id')
    errors=[];missing=[];rows=[];artifacts=[]
    spec=contracts['spec'];plan=contracts['plan'];pin=contracts['pin'];work_id=spec['work_id']
    report={'schema':'band-completion/v1','status':'fail','scope':scope,'task_id':task_id,'candidate_sha':sha,
            'input_digests':{'spec':digest(spec),'plan':digest(plan),'accepted':digest(pin),'review':digest(review),'executions':digest(executions)},
            'criterion_evidence':rows,'missing_evidence':missing,'errors':errors,'execution_artifacts':artifacts}
    try:
        authoritative=load_accepted(root,work_id,sha,sha)
        if authoritative['pin']!=pin:errors.append('contracts differ from coordinator authority')
        selected=scoped_tests(plan,scope,task_id)
        if validate_plan(spec,plan,contracts['graph']):errors.append('invalid accepted plan')
        # Runtime evidence does not exempt changes to candidate source/contracts.
        historical=trusted_context.get('historical_candidate',False)
        if not trusted_context.get('detached_candidate') and not historical:
            if git(root,'rev-parse','HEAD')!=sha:errors.append('candidate is not current HEAD')
            if source_changes(root,work_id):errors.append('dirty candidate source')
        retained_review=load(root/'work'/work_id/'traceability'/'reviews'/(sha+'.json'))
        if retained_review!=review:errors.append('review differs from coordinator record')
        selected=scoped_tests(plan,scope,task_id)
        selected_ids=[t['id'] for t in selected]
        sources=source_digests(root,sha,plan,None if scope=='workstream' else selected_ids)
        if (not isinstance(review,dict) or not schema_matches(review.get('schema'), 'band-recorded-test-review/v1')
            or review.get('candidate_sha')!=sha or review.get('contract_digest')!=digest(pin)
            or review.get('policy')!=POLICY or review.get('policy_digest')!=pin['policy_digest']
            or review.get('review_digest')!=digest(review.get('review'))
            or not text(review.get('recorded_by'))
            or review.get('recorded_by')==(review.get('review') or {}).get('reviewer')):
            errors.append('missing or stale coordinator-recorded semantic review')
        semantic=(review or {}).get('review') or {}
        review_scope=semantic.get('scope','workstream')
        review_task=semantic.get('task_id')
        if review.get('scope')!=review_scope or review.get('task_id')!=review_task:
            errors.append('recorded semantic-review scope differs from reviewed scope')
        if scope=='workstream' and (review_scope!='workstream' or review_task is not None):errors.append('task-scoped semantic review cannot satisfy workstream completion')
        if scope=='task' and review_scope not in {'workstream','task'}:errors.append('semantic review scope does not cover task completion')
        if scope=='task' and review_scope=='task' and review_task!=task_id:errors.append('semantic review belongs to another task')
        errors.extend(review_errors(root,contracts,semantic,sha))
        current_policy_digest=policy_digest_at(root,sha) if historical else policy_digest(root)
        if current_policy_digest!=pin['policy_digest']:errors.append('changed policy artifact')
        finals={};reds={};seen_runs=set()
        runners={r['id']:r for r in plan['runners']};test_map={t['id']:t for t in plan['tests']}
        for execution_report in executions:
            run_id=execution_report.get('run_id')
            if not slug(run_id) or run_id in seen_runs:
                errors.append('invalid or duplicate run identity');continue
            seen_runs.add(run_id)
            report_task_id=execution_report.get('task_id')
            adoption_context=trusted_context.get('adoption_context')
            adopted_map=(json.loads(adoption_context.early_red_continuity)
                         if adoption_context is not None and adoption_context.early_red_continuity
                         else None)
            adopted_early_red=(
                isinstance(adopted_map,dict)
                and adopted_map.get('run_id')==run_id
                and adopted_map.get('candidate_sha')==execution_report.get('candidate_sha')
                and adopted_map.get('task_id')==report_task_id
            )
            historical_decisions=[d for d in plan.get('historical_red_continuity', [])
                                  if isinstance(d,dict) and d.get('work_id')==work_id
                                  and d.get('task_id')==report_task_id and d.get('run_id')==run_id
                                  and d.get('candidate_sha')==execution_report.get('candidate_sha')
                                  and d.get('original_plan_digest')==execution_report.get('plan_digest')]
            historical_decisions_by_test={d.get('test_id'):d for d in historical_decisions
                                          if isinstance(d.get('test_id'),str)}
            historical_decision=historical_decisions[0] if historical_decisions else None
            if adopted_early_red and not historical_decision:
                historical_decision=adopted_map
                historical_decisions=[adopted_map]
            retained=load(root/'work'/work_id/'traceability'/'runs'/run_id/'results.json')
            if retained!=execution_report:errors.append(f'{run_id}: report differs from coordinator execution record')
            def runner_hash(name):
                if historical:
                    path='.agents/band/verification/traceability/'+name
                    return runtime_digest_at(root,sha,path,Path(__file__).with_name(name))
                return file_digest(Path(__file__).with_name(name))

            report_adapter=adapter_digest({run.get('adapter') for run in execution_report.get('executions',[])},
                                          runner_hash)
            if historical_decision:
                original=load_historical_accepted(root,work_id,execution_report['candidate_sha'])
                try:
                    ledger_rows=json.loads((root/'work'/work_id/'traceability'/'executions.json').read_text())
                except OSError as exc:
                    raise Invalid('no coordinator-executed case evidence') from exc
                except ValueError as exc:
                    raise Invalid('invalid coordinator-executed case evidence') from exc
                if not isinstance(ledger_rows,list) or any(not isinstance(entry,dict) for entry in ledger_rows):
                    raise Invalid('invalid coordinator-executed case evidence')
                original_rows=[entry for entry in ledger_rows if entry.get('run_id')==run_id]
                if len(original_rows)!=1:
                    errors.append(f'{run_id}: original ledger identity is missing or duplicated')
                else:
                    validate_historical_continuity(root,work_id,original,contracts,execution_report,
                                                   original_rows[0],historical_decisions,sha,
                                                   adoption_context=adoption_context if adopted_early_red else None)
                report_adapter=file_digest_bytes(read_at(root,execution_report['candidate_sha'],
                    '.agents/band/verification/traceability/unittest_runner.py'))
            if (not schema_matches(execution_report.get('schema'), 'band-test-results/v1')
                or (not historical_decision and (execution_report.get('spec_digest')!=digest(spec)
                    or execution_report.get('plan_digest')!=digest(plan)))
                or execution_report.get('runner_identity')!={'capability':CAPABILITY,'adapter_digest':report_adapter}):errors.append(f'{run_id}: stale contracts or runner')
            processes={};cases_by_execution={}
            for run in execution_report.get('executions',[]):
                eid=run.get('id');runner=runners.get(run.get('runner_id'))
                if not text(eid) or eid in processes:errors.append(f'{run_id}: duplicate/missing execution identity')
                processes[eid]=run
                if not runner or run.get('argv')!=runner['argv'] or run.get('adapter')!=runner['adapter']:errors.append(f'{run_id}: runner identity mismatch')
                if type(run.get('exit_code')) is not int or run.get('collection_status')!='ok':errors.append(f'{run_id}: collection failed or zero cases')
                if run.get('source_sha')!=execution_report.get('candidate_sha'):errors.append(f'{run_id}: execution revision mismatch')
                artifact=(root/run['output_artifact']).resolve()
                if not artifact.is_relative_to((root/'work'/work_id/'traceability'/'runs'/run_id).resolve()) or file_digest(artifact)!=run.get('output_digest'):errors.append(f'{run_id}: changed/missing execution log')
                artifacts.append(run['output_artifact'])
                cases_by_execution[eid]=[]
            seen_cases=set()
            for case in execution_report.get('cases',[]):
                tid=case.get('test_id');test=test_map.get(tid);run=processes.get(case.get('execution_id'))
                if historical_decision and tid not in historical_decisions_by_test:
                    continue
                identity=(case.get('runner_id'),case.get('case_id'))
                if identity in seen_cases:errors.append(f'{run_id}: duplicate case {tid}')
                seen_cases.add(identity)
                if (not test or not run or case.get('case_id')!=test['case_id']
                    or case.get('runner_id')!=test['runner_id'] or case.get('runner_id')!=run.get('runner_id')):
                    errors.append(f'{run_id}: unknown or mismatched case {tid}');continue
                cases_by_execution[run['id']].append(case['case_id'])
                if (case.get('source_sha')!=run.get('source_sha') or case.get('phase')!=run.get('phase')
                    or case.get('output_artifact')!=run.get('output_artifact') or case.get('output_digest')!=run.get('output_digest')):
                    errors.append(f'{tid}: case execution binding mismatch')
                expected_sources={name:file_digest_bytes(read_at(root,case['source_sha'],name)) for name in test['source_paths']}
                if case.get('source_digests')!=expected_sources:errors.append(f'{tid}: stale test source digests')
                if case.get('phase')=='final_green':
                    if execution_report.get('scope')!=scope or execution_report.get('task_id')!=task_id:errors.append(f'{tid}: final scope mismatch')
                    if case['source_sha']!=sha or execution_report.get('candidate_sha')!=sha:errors.append(f'{tid}: stale final candidate')
                    if tid in finals:errors.append(f'{tid}: duplicate final case')
                    finals[tid]=case
                    if case['outcome']!='passed' or run['exit_code']!=0:errors.append(f'{tid}: required case did not pass')
                    if any(case['source_digests'].get(n)!=sources[n] for n in test['source_paths']):errors.append(f'{tid}: changed final test source')
                elif case.get('phase')=='red':
                    if case['outcome']=='failed' and case.get('failure_kind')=='behavior_assertion' and run['exit_code']!=0:
                        _require_red_source_ancestor(root,case['source_sha'],sha)
                        if case['source_sha']==sha:errors.append(f'{tid}: red equals final candidate')
                        reds.setdefault(tid,[]).append(case)
                else:errors.append(f'{tid}: unknown test phase')
            for eid,run in processes.items():
                expected={t['case_id'] for t in scoped_tests(plan,execution_report['scope'],execution_report['task_id']) if t['runner_id']==run['runner_id']}
                if run.get('phase')!='red' and set(cases_by_execution[eid])!=expected:errors.append(f'{run_id}: missing/unplanned collected cases for {run["runner_id"]}')
        static=trusted_context.get('static_checks') or {}
        if static.get('result')!='pass' or static.get('candidate_sha')!=sha:errors.append('mandatory static checks missing/failed/stale')
        semantic_tests={t['id']:t for t in semantic.get('tests',[]) if isinstance(t,dict) and 'id' in t}
        semantic_criteria={c['id']:c for c in semantic.get('criteria',[]) if isinstance(c,dict) and 'id' in c}
        historical_exceptions={item['test_id']:item for item in plan.get('historical_red_exceptions', [])
                               if isinstance(item,dict)}
        obligations={o['criterion_id']:o['required_types'] for o in plan['obligations']}
        for criterion in spec['criteria']:
            cid=criterion['id'];tests=[t for t in selected if cid in t['criterion_ids']]
            if scope=='task' and not tests and criterion['verification_mode']=='tests':continue
            evidence=[]
            for test in tests:
                tid=test['id'];green=finals.get(tid);red=reds.get(tid,[])
                exemption=semantic_tests.get(tid,{}).get('tdd_exemption')
                if exemption and red:errors.append(f'{tid}: exemption and TDD history are mutually exclusive')
                historical_exception=historical_exceptions.get(tid)
                if historical_exception and red:
                    errors.append(f'{tid}: historical-Red exception conflicts with retained Red')
                if historical_exception and test['change_kind']!='new':
                    errors.append(f'{tid}: historical-Red exception applies only to a new test')
                if historical_exception and exemption:
                    errors.append(f'{tid}: historical-Red exception cannot be combined with a semantic TDD exemption')
                tdd=('exception:historical-red-unavailable' if historical_exception and green
                     else 'exempt:'+exemption['kind'] if exemption and green
                     else 'regression' if test['change_kind']=='regression'
                     else 'red_green' if red and green else 'missing')
                if not green or green.get('outcome')!='passed':missing.append({'criterion_id':cid,'required_type':test['type'],'test_id':tid,'reason':'final passing execution missing'})
                if tdd=='missing':missing.append({'criterion_id':cid,'test_id':tid,'reason':'recognized behavior red and final green required'})
                evidence.append({'test_id':tid,'case_id':test['case_id'],'type':test['type'],'tdd':tdd,
                                 'historical_red_status':'historical Red unavailable / approved exception' if historical_exception else None,
                                 'red':red,'final_execution':green})
            rows.append({'criterion_id':cid,'verification_mode':criterion['verification_mode'],'required_types':obligations.get(cid,[]),'review':semantic_criteria.get(cid),'tests':evidence})
        if not errors and not missing:report['status']='pass'
    except (Invalid,OSError,KeyError,TypeError,ValueError,AttributeError) as exc:
        errors.append(str(exc))
        report['evidence_state']=evidence_state(exc)
    return report
