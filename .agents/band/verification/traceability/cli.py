"""Structured traceability commands; shell dispatchers supply arguments only."""
from __future__ import annotations
import argparse
from contextlib import nullcontext
import json
import os
from pathlib import Path
import subprocess
import sys
from .adapters import git,run_tests
from .contracts import Invalid,load,slug
from .evidence import (accept_plan,contracts_at,load_accepted,record_test_review,source_changes,write_json)
from .service import check_completion
from verification.run import workflow_context


def main(argv=None):
    p=argparse.ArgumentParser(description='Spec-to-test provenance and completion')
    p.add_argument('--root',type=Path,default=Path(os.environ.get('BAND_ROOT','.')))
    sub=p.add_subparsers(dest='command',required=True)
    for name in ['validate-plan','accept-plan','record-review','run','check-completion','check-acceptance','migrate','record-result']:
        q=sub.add_parser(name);q.add_argument('work_id');q.add_argument('--candidate-sha');q.add_argument('--anchor-sha');q.add_argument('--revision',default='HEAD')
        if name=='accept-plan':
            q.add_argument('--reviewer',required=True);q.add_argument('--recorded-by',required=True);q.add_argument('--evidence',required=True)
            q.add_argument('--replace-unstarted',action='store_true')
        if name=='record-review':
            q.add_argument('--recorded-by',required=True);q.add_argument('--evidence',required=True)
            q.add_argument('--scope',choices=['task','workstream'],default='workstream');q.add_argument('--task-id')
        if name in {'run','check-completion'}:
            q.add_argument('--scope',choices=['task','workstream'],default='workstream');q.add_argument('--task-id')
        if name=='run':q.add_argument('--phase',choices=['red','final_green'],default='final_green')
        if name=='record-result':q.add_argument('--result',required=True);q.add_argument('--notes',default='')
    args=p.parse_args(argv);root=args.root.resolve();document=None
    try:
        if not slug(args.work_id):raise Invalid('invalid work_id')
        managed=args.command not in {'validate-plan','record-result'} or (args.command=='record-result' and args.result=='pass')
        delivery_task_id=None
        if args.command=='record-review':
            # Refuse invalid adopted definitions before reporting an input
            # scope mismatch, but do not publish a workflow generation until
            # the actual review target has been resolved.
            scripts=Path(os.environ.get('BAND_RUNTIME') or root)/'_band/scripts'
            if scripts.is_dir():sys.path.insert(0,str(scripts))
            try:
                from engineering_model.workflow import adopted
                from engineering_model.admission import validate_current
            except ModuleNotFoundError as exc:
                if exc.name not in {'engineering_model','engineering_model.workflow','engineering_model.admission'}:raise
            else:
                if adopted(root,args.work_id):
                    _snapshot, diagnostics=validate_current(root,args.work_id)
                    if diagnostics:
                        first=diagnostics[0]
                        failure=Invalid(first['code'], '; '.join(
                            item['code']+': '+item.get('message','document admission refused')
                            for item in diagnostics))
                        failure.diagnostic=first;failure.diagnostics=diagnostics
                        raise failure
            review=load(root/args.evidence)
            body_scope=review.get('scope','workstream') if isinstance(review,dict) else None
            body_task=review.get('task_id') if isinstance(review,dict) else None
            if body_scope not in {'task','workstream'} or body_scope!=args.scope or (body_scope=='task' and (not isinstance(body_task,str) or body_task!=args.task_id)):
                raise Invalid('CLI review scope/task must match the review body')
            args._review_document=review
            if body_scope=='task':
                delivery_task_id=body_task
        if getattr(args,'scope',None)=='task':
            if not getattr(args,'task_id',None):raise Invalid('task-scoped operation requires --task-id')
            if args.command!='record-review':
                delivery_task_id=args.task_id
        with workflow_context(root,args.work_id,delivery_task_id=delivery_task_id) if managed else nullcontext():
            document,status=execute(args,root)
        print(json.dumps(document,indent=2))
        return status
    except (Invalid,OSError,ValueError,KeyError,TypeError) as exc:
        diagnostic=getattr(exc,'diagnostic',None)
        failure={'status':'fail','error':str(exc)}
        if diagnostic:failure['diagnostics']=getattr(exc,'diagnostics',[diagnostic])
        if diagnostic and document is not None and args.command=='record-result' and document.get('result')=='pass':
            write_json(root/'work'/args.work_id/'result.json',
                       dict(document,result='fail',notes=diagnostic['code']+': '+str(exc)))
        print(json.dumps(failure),file=sys.stderr);return 1


def execute(args,root):
    sha=git(root,'rev-parse','--verify',(args.candidate_sha or 'HEAD')+'^{commit}')
    anchor=git(root,'rev-parse','--verify',(args.anchor_sha or 'HEAD')+'^{commit}')
    if os.environ.get('BAND_INNER_LOOP_ROLE')=='worker' and args.command in {'accept-plan','record-review','record-result'}:raise Invalid('coordinator operation cannot be performed by worker')
    if args.command=='validate-plan':doc=contracts_at(root,args.work_id,args.revision)
    elif args.command=='accept-plan':
        doc=accept_plan(root,args.work_id,args.revision,args.reviewer,args.recorded_by,args.evidence,
                        replace_unstarted=args.replace_unstarted)
    elif args.command=='record-review':
        review=getattr(args,'_review_document',None)
        if review is None:review=load(root/args.evidence)
        body_scope=review.get('scope','workstream') if isinstance(review,dict) else None
        body_task=review.get('task_id') if isinstance(review,dict) else None
        if body_scope!=args.scope or (args.scope=='task' and body_task!=args.task_id):
            raise Invalid('CLI review scope/task must match the review body')
        doc=record_test_review(root,args.work_id,sha,anchor,args.evidence,args.recorded_by,
                               delivery_task_id=body_task if body_scope=='task' else None,
                               review_document=review)
    elif args.command=='run':
        contracts=load_accepted(root,args.work_id,anchor)
        if args.phase=='final_green':load_accepted(root,args.work_id,anchor,sha)
        doc=run_tests(root,contracts,sha,args.scope,args.task_id,args.phase)
        runtime=Path(os.environ.get('BAND_TRACEABILITY_RUNTIME_ROOT') or root).resolve()
        state=root/'work'/args.work_id/'inner-loop/state.json'
        retained=subprocess.run(
            ['git','rev-parse','--verify',f'refs/band/inner-loop/{args.work_id}'],
            cwd=root,capture_output=True,text=True,
        )
        if (args.scope=='task' and args.task_id and runtime==root
                and os.environ.get('BAND_INNER_LOOP_ROLE','coordinator')!='worker'
                and (state.exists() or state.is_symlink() or retained.returncode==0)):
            scripts=Path(os.environ.get('BAND_RUNTIME') or root)/'_band'/'scripts'
            env=dict(os.environ)
            env['PYTHONPATH']=os.pathsep.join(
                part for part in (str(scripts),env.get('PYTHONPATH','')) if part
            )
            finalized=subprocess.run(
                [sys.executable,'-m','inner_loop','--root',str(root),'checkpoint-run',
                 args.work_id,args.task_id,'--run-id',doc['run_id']],
                cwd=root,env=env,capture_output=True,text=True,
            )
            if finalized.returncode:
                raise Invalid('coordinator could not checkpoint traceability run: '+
                              (finalized.stderr.strip() or finalized.stdout.strip()))
            try:doc['coordinator_finalization']=json.loads(finalized.stdout)
            except ValueError:raise Invalid('coordinator returned malformed run-finalization evidence')
        expected=[t for t in contracts['plan']['tests'] if args.scope=='workstream' or t['id'] in next(s['test_ids'] for s in contracts['plan']['task_scopes'] if s['task_id']==args.task_id)]
        expected_ids={test['id'] for test in expected}
        case_ids=[case.get('test_id') for case in doc['cases'] if isinstance(case,dict)]
        red_cases_valid=(
            len(doc['cases'])==len(expected)
            and len(case_ids)==len(expected)
            and set(case_ids)==expected_ids
            and all(
                case.get('outcome')=='passed'
                or (case.get('outcome')=='failed'
                    and case.get('failure_kind')=='behavior_assertion')
                or (case.get('outcome')=='error'
                    and case.get('failure_kind')=='setup_or_runtime_error')
                for case in doc['cases']
            )
        )
        if (any(r['collection_status']!='ok' for r in doc['executions'])
            or (args.phase=='red' and not red_cases_valid)
            or (args.phase=='final_green' and len(doc['cases'])!=len(expected))
            or (args.phase=='final_green' and (any(r['exit_code']!=0 for r in doc['executions']) or any(c['outcome']!='passed' for c in doc['cases'])))
            or (args.phase=='red' and not any(c.get('outcome')=='failed' and c.get('failure_kind')=='behavior_assertion' for c in doc['cases']))):
            return doc,1
    elif args.command=='record-result':
        if args.result=='pass':
            doc=check_completion(root,args.work_id,sha,anchor)
            if doc['status']!='pass':return doc,1
        doc={'work_id':args.work_id,'commit_sha':sha,'result':args.result,'notes':args.notes}
        write_json(root/'work'/args.work_id/'result.json',doc)
    elif args.command=='migrate':
        spec=root/'specs/current'/f'{args.work_id}.json';plan=root/'work'/args.work_id/'test-plan.json'
        if not spec.exists():
            write_json(spec,{'schema':'band-spec/v1','work_id':args.work_id,'revision':1,'criteria':[]})
        if not plan.exists():write_json(plan,{'schema':'band-test-plan/v1','work_id':args.work_id,'spec_digest':'REQUIRES_REVIEW','obligations':[],'tests':[],'runners':[],'task_scopes':[]})
        doc={'status':'migration_required','reason':'Fill canonical criteria/test obligations, independently review, commit, then accept-plan. Historical reports and consumer YAML preserved.'}
    else:doc=check_completion(root,args.work_id,sha,anchor,getattr(args,'scope','workstream'),getattr(args,'task_id',None))
    return doc,1 if doc.get('status') in {'fail','migration_required'} else 0
if __name__=='__main__':raise SystemExit(main())
