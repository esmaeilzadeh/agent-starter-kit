"""Shared completion behavior, including evidence and semantic-review mutations."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'.agents/band'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from verification.traceability.completion import evaluate_completion
from verification.traceability.contracts import Invalid,POLICY,digest
from verification.traceability.evidence import (record_test_review,review_errors,write_json,
    _validate_early_red_semantic_map)
from inner_loop.recovery import retained_adoption_continuity
from traceability_fixture import Consumer

class EvidenceTests(unittest.TestCase):
    def setUp(self):self.c=Consumer();self.addCleanup(self.c.close)
    def evaluate(self,records=None,review=None,context=None):
        return evaluate_completion(self.c.contracts,review or self.c.record,records or [self.c.red,self.c.green],context or self.c.context())
    def persist(self,report):
        runtime=self.c.root/'work/w/traceability';write_json(runtime/'runs'/report['run_id']/'results.json',report)
        ledger=json.loads((runtime/'executions.json').read_text())
        for entry in ledger:
            if entry['run_id']==report['run_id']:entry['digest']=digest(report)
        write_json(runtime/'executions.json',ledger)
    def passing(self):self.assertEqual(self.evaluate()['status'],'pass')
    def test_early_red_map_allows_reviewed_many_to_one_assertion_mapping(self):
        plan={'tests':[{'id':tid,'criterion_ids':['C1']} for tid in ('CSH-T38','CSH-T39')],
              'task_scopes':[{'task_id':'CSH-10','test_ids':['CSH-T38','CSH-T39']}]}
        spec={'criteria':[{'id':'C1'}]}
        old={'plan':plan,'spec':spec};current={'plan':plan,'spec':spec}
        identities={}
        for tid in ('CSH-T38','CSH-T39'):
            identities[(tid,'old')]={'source_path':'test.py','source_sha256':'old-source',
                'method_ast_sha256':'old-method','assertion_ast_sha256':['old-a','old-b']}
            identities[(tid,'new')]={'source_path':'test.py','source_sha256':'new-source',
                'method_ast_sha256':'new-method','assertion_ast_sha256':['new-a']}
        cases=[]
        for tid in ('CSH-T38','CSH-T39'):
            cases.append({'test_id':tid,'criterion_ids':['C1'],'behavioral_continuity':'same accepted criterion',
                'original_identity':identities[(tid,'old')],
                'current_identity':identities[(tid,'new')],
                'assertion_mappings':[
                    {'original_index':index,'original_assertion_sha256':f'old-{letter}',
                     'current_indexes':[0],'current_assertion_sha256':['new-a'],
                     'assessment':'Both original assertions remain represented by the reviewed stronger assertion.'}
                    for index,letter in enumerate(('a','b'))],
                'additional_current_assertions':[]})
        continuity={'schema':'band-early-red-continuity/v1','work_id':'client-security-hardening',
            'task_id':'CSH-10','run_id':'01ba1187a3584c9184579b9af66fdc07',
            'candidate_sha':'371e4a5741f34afb0b2c37401fc847dc14309664',
            'original_plan_digest':digest(plan),'original_spec_digest':digest(spec),
            'current_plan_digest':digest(plan),'current_spec_digest':digest(spec),
            'adaptations':[{'id':name,'assessment':'Reviewed against the accepted journey contract.'}
                for name in ('versioned-credentials','planning-model','fault-injection','fixture-runtime')],
            'cases':cases}
        decisions={row['test_id']:{'behavioral_continuity':row['behavioral_continuity']} for row in cases}
        with patch('verification.traceability.evidence.assertion_identity',
                   side_effect=lambda _root,candidate,_plan,test_id:
                       identities[(test_id,'old' if candidate==continuity['candidate_sha'] else 'new')]):
            _validate_early_red_semantic_map(Path('.'),continuity['work_id'],old,current,
                'adopted-candidate',continuity,decisions)
            continuity['cases'][0]['assertion_mappings'].pop()
            with self.assertRaisesRegex(Invalid,'omits original assertions'):
                _validate_early_red_semantic_map(Path('.'),continuity['work_id'],old,current,
                    'adopted-candidate',continuity,decisions)
    def test_adoption_continuity_survives_later_checkpoint_descendants(self):
        from inner_loop.checkpoint import read_checkpoint
        continuity={'schema':'band-early-red-continuity/v1'}
        continuity_sha=hashlib.sha256(json.dumps(continuity,sort_keys=True,
            separators=(',',':')).encode()).hexdigest()
        proposal={'schema':'band-recovery-adoption-proposal/v1','work_id':'w','branch':'agent/w',
            'source_head':'source','source_tree':'tree',
            'checkpoint_commit':'prior','observed_revision':0,
            'early_red_continuity':continuity,'early_red_continuity_sha256':continuity_sha}
        proposal_digest=hashlib.sha256(json.dumps(proposal,sort_keys=True,
            separators=(',',':')).encode()).hexdigest()
        review={'schema':'band-recovery-adoption-review/v1','decision':'APPROVED',
            'reviewer':'gpt-6.1-sol (medium)','reviewer_model':'gpt-6.1-sol','reviewer_effort':'medium',
            'recorded_by':'coordinator','scope':'exact-recovery-adoption',
            'proposal_sha256':proposal_digest,'candidate_sha':'source',
            'early_red_continuity_sha256':continuity_sha}
        proposal_raw=json.dumps(proposal).encode();review_raw=json.dumps(review).encode()
        receipt={'schema':'band-recovery-adoption-receipt/v1','proposal_sha256':proposal_digest,
            'review_sha256':hashlib.sha256(review_raw).hexdigest(),
            'proposal_path':'work/w/inner-loop/evidence/proposal.json',
            'review_path':'work/w/inner-loop/evidence/review.json',
            'previous_checkpoint':'prior','observed_revision':0,'resulting_revision':1,
            'source_head':'source','source_tree':'tree',
            'early_red_continuity_sha256':continuity_sha}
        state={'coordinator_sha':'integrated','revision':3,'recovery_adoptions':[receipt]}
        old_state={'coordinator_sha':'source','revision':1,'recovery_adoptions':[receipt]}
        state_path='artifacts/work/w/inner-loop/state.json'
        docs={
            'latest':({'work_id':'w','previous_checkpoint':'adoption','state_path':state_path},
                      {state_path:json.dumps(state).encode()}),
            'adoption':({'work_id':'w','previous_checkpoint':'prior','coordinator_sha':'source',
                         'state_path':state_path},
                        {state_path:json.dumps(old_state).encode(),
                         'artifacts/work/w/inner-loop/evidence/proposal.json':proposal_raw,
                         'artifacts/work/w/inner-loop/evidence/review.json':review_raw}),
        }
        def checkpoint(_root,_work,commit=None):
            name=commit or 'latest';manifest,files=docs[name]
            return name,(state if name=='latest' else old_state),files
        with patch('inner_loop.recovery._is_ancestor',return_value=True), \
             patch('inner_loop.checkpoint.read_checkpoint',side_effect=checkpoint), \
             patch('inner_loop.checkpoint._read_tree',side_effect=lambda _root,sha:docs[sha]):
            context=retained_adoption_continuity(Path('.'),'w',state)
        self.assertIsNotNone(context)
        self.assertEqual(context.checkpoint_commit,'adoption')
        self.assertEqual(context.early_red_continuity_sha256,continuity_sha)
    def test_U04_every_required_outcome_collection_and_case_identity_matters(self):
        self.passing()
        for outcome in ['skipped','expected_failure','unexpected_success','error','failed']:
            green=copy.deepcopy(self.c.green);green['cases'][0]['outcome']=outcome;self.persist(green)
            self.assertEqual(self.evaluate([self.c.red,green])['status'],'fail',outcome)
        for mutate in [lambda r:r.update(cases=[]),lambda r:r['cases'].append(r['cases'][0]),lambda r:r['executions'][0].update(collection_status='error')]:
            green=copy.deepcopy(self.c.green);mutate(green);self.persist(green);self.assertEqual(self.evaluate([self.c.red,green])['status'],'fail')
    def test_U05_setup_failure_and_missing_red_never_satisfy_tdd(self):
        self.passing();red=copy.deepcopy(self.c.red);red['cases'][0]['failure_kind']='setup_or_runtime_error';self.persist(red)
        self.assertEqual(self.evaluate([red,self.c.green])['status'],'fail')
        self.assertEqual(self.evaluate([self.c.green])['status'],'fail')
        c=Consumer(behavior_change=False,change_kind='changed');self.addCleanup(c.close)
        for test in c.review['tests']:
            test['tdd_exemption']={'kind':'documentation-only','reason':'Only explanatory test comment changed; assertions and application behavior are unchanged','reviewer_ack':True,'decision':'APPROVED'}
        c.write('work/w/traceability/review-input.json',c.review)
        record=record_test_review(c.root,'w',c.sha,c.sha,'work/w/traceability/review-input.json','fixture-coordinator')
        result=evaluate_completion(c.contracts,record,[c.green],c.context())
        self.assertEqual(result['status'],'pass',result)
        # A historical collection failure is not TDD evidence; later valid red/green still works.
        bad=copy.deepcopy(self.c.red);bad['run_id']='rejected-historical-attempt'
        bad['cases'].append(dict(bad['cases'][0],test_id=None,case_id='unknown.CollectionError',outcome='error'))
        runtime=self.c.root/'work/w/traceability'
        write_json(runtime/'runs'/bad['run_id']/'results.json',bad)
        ledger=json.loads((runtime/'executions.json').read_text())
        ledger.append({'run_id':bad['run_id'],'digest':digest(bad),'phase':'red','scope':'workstream','task_id':None,'candidate_sha':bad['candidate_sha'],'spec_digest':bad['spec_digest'],'plan_digest':bad['plan_digest']})
        write_json(runtime/'executions.json',ledger)
        # Restore the genuine red after the earlier invalid-red mutation in this test.
        genuine=copy.deepcopy(self.c.red);self.persist(genuine)
        process=self.c.command('verify')
        self.assertEqual(process.returncode,0,process.stderr)
        report=json.loads((runtime/'completion.json').read_text())
        self.assertTrue(any(x['run_id']==bad['run_id'] for x in report['rejected_historical_attempts']))
    def test_U06_blanket_approval_missing_type_and_counterexample_are_rejected(self):
        self.passing()
        for mutate in [lambda r:r.update(criteria=[]),lambda r:r['criteria'][0].update(type_adequacy={}),lambda r:r['tests'][0].update(counterexample=''),lambda r:r['tests'][0].update(decision='REJECTED')]:
            record=copy.deepcopy(self.c.record);mutate(record['review']);record['review_digest']=digest(record['review']);write_json(self.c.root/'work/w/traceability/reviews'/(self.c.sha+'.json'),record)
            self.assertEqual(self.evaluate(review=record)['status'],'fail')
    def test_disconnected_red_source_has_actionable_ancestry_error(self):
        red=copy.deepcopy(self.c.red)
        tree=self.c.git('rev-parse',self.c.red_sha+'^{tree}')
        disconnected=self.c.git('commit-tree',tree,'-m','disconnected duplicate red source')
        red['candidate_sha']=disconnected
        for execution in red['executions']:
            execution['source_sha']=disconnected
        for case in red['cases']:
            case['source_sha']=disconnected
        self.persist(red)
        result=self.evaluate([red,self.c.green])
        self.assertIn('red source commit',result['errors'][0])
        self.assertIn(disconnected,result['errors'][0])
        self.assertIn(self.c.sha,result['errors'][0])
        self.assertNotEqual(result['errors'][0],'')

    def test_U07_mutated_log_source_run_identity_or_revision_is_rejected(self):
        self.passing()
        for field,value in [('run_id','wrong'),('candidate_sha',self.c.red_sha),('plan_digest','wrong')]:
            green=copy.deepcopy(self.c.green);green[field]=value;self.persist(green);self.assertEqual(self.evaluate([self.c.red,green])['status'],'fail')
        path=self.c.root/self.c.green['cases'][0]['output_artifact'];path.write_text('forged output')
        self.assertEqual(self.evaluate()['status'],'fail')
    def test_I03_changed_candidate_invalidates_bound_semantic_review(self):
        self.passing();self.c.write('test_app.py',(self.c.root/'test_app.py').read_text()+'\n# changed reviewed source\n');sha=self.c.commit('change source')
        context=self.c.context();context['candidate_sha']=sha
        self.assertEqual(self.evaluate(context=context)['status'],'fail')
    def test_I04_task_scope_cannot_replace_final_or_narrow_accepted_obligations(self):
        self.passing();green=copy.deepcopy(self.c.green);green.update(scope='task',task_id='partial')
        self.assertEqual(self.evaluate([self.c.red,green])['status'],'fail')
        from verification.traceability.evidence import load_accepted
        self.c.plan['tests']=self.c.plan['tests'][:1];self.c.write('work/w/test-plan.json',self.c.plan);sha=self.c.commit('remove e2e')
        with self.assertRaisesRegex(ValueError,'missing_test_type|accepted obligations'):load_accepted(self.c.root,'w',self.c.sha,sha)
        # Coordinated metadata edits must not replace coordinator authority.
        self.c.plan['obligations'][0]['required_types']=['unit'];self.c.plan['runners'][0]['argv'][-1]='test_app.Cases.test_unit'
        self.c.write('work/w/test-plan.json',self.c.plan);contract_sha=self.c.commit('shrink obligations consistently')
        pin=copy.deepcopy(self.c.contracts['pin']);pin.update(contract_sha=contract_sha,plan_digest=digest(self.c.plan))
        pin['plan_review']['plan_digest']=pin['plan_digest'];pin['plan_review_digest']=digest(pin['plan_review'])
        self.c.write('work/w/traceability-accepted.json',pin);candidate=self.c.commit('candidate replaces authority document')
        with self.assertRaisesRegex(ValueError,'coordinator|accepted obligations'):load_accepted(self.c.root,'w',candidate,candidate)
        # Unit task can pass while another task's E2E in the same runner still fails.
        c=Consumer(tasks='split',split_failure=True);self.addCleanup(c.close)
        from verification.traceability.adapters import run_tests
        task_green=run_tests(c.root,c.contracts,c.sha,scope='task',task_id='a')
        context=c.context();context.update(scope='task',task_id='a')
        result=evaluate_completion(c.contracts,c.record,[c.red,task_green],context)
        self.assertEqual(result['status'],'pass',result)
        self.assertEqual({case['test_id'] for case in task_green['cases']},{'U'})
    def test_I05_task_review_ignores_unavailable_future_test_sources(self):
        c=Consumer(tasks='split');self.addCleanup(c.close)
        contracts=copy.deepcopy(c.contracts)
        plan=contracts['plan']
        future=next(test for test in plan['tests'] if test['id']=='E')
        future['source_paths']=['future/test_cli.py']
        review=copy.deepcopy(c.review)
        review.update(scope='task',task_id='a',test_ids=['U'],criterion_ids=['C1'],plan_digest=digest(plan))
        review['source_digests']={'test_app.py':hashlib.sha256((c.root/'test_app.py').read_bytes()).hexdigest()}
        review['criteria'][0]['type_adequacy']={'unit':{'decision':'APPROVED','assessment':'The assigned unit assertion calls the public render function with a fixed input and expected output.'}}
        review['tests']=[test for test in review['tests'] if test['id']=='U']
        try:
            errors=review_errors(c.root,contracts,review,c.sha)
        except (Invalid,OSError) as exc:
            errors=[f'task review attempted an unavailable future source: {exc}']
        self.assertEqual(errors,[])
    def test_I06_task_review_completes_only_its_task(self):
        from verification.traceability.evidence import source_digests
        from verification.traceability.adapters import run_tests
        c=Consumer(tasks='split',split_failure=True);self.addCleanup(c.close)
        review=copy.deepcopy(c.review)
        review.update(scope='task',task_id='a',test_ids=['U'],criterion_ids=['C1'])
        review['source_digests']=source_digests(c.root,c.sha,c.contracts['plan'],['U'])
        review['criteria'][0]['type_adequacy']={'unit':{'decision':'APPROVED','assessment':'The assigned unit assertion calls the public render function with a fixed input and expected output.'}}
        review['tests']=[test for test in review['tests'] if test['id']=='U']
        c.write('work/w/traceability/review-input.json',review)
        record=record_test_review(c.root,'w',c.sha,c.sha,'work/w/traceability/review-input.json','fixture-coordinator')
        task_green=run_tests(c.root,c.contracts,c.sha,scope='task',task_id='a')
        context=c.context();context.update(scope='task',task_id='a')
        result=evaluate_completion(c.contracts,record,[c.red,task_green],context)
        self.assertEqual(result['status'],'pass',result)
        final=evaluate_completion(c.contracts,record,[c.red,c.green],c.context())
        self.assertEqual(final['status'],'fail')
        self.assertIn('task-scoped semantic review cannot satisfy workstream completion',final['errors'])
    def test_I07_recorded_review_scope_cannot_be_relabelled(self):
        c=Consumer(tasks='split');self.addCleanup(c.close)
        record=copy.deepcopy(c.record)
        record['scope']='task';record['task_id']='a'
        context=c.context()
        context.update(scope='task',task_id='a')
        result=evaluate_completion(c.contracts,record,[c.red,c.green],context)
        self.assertEqual(result['status'],'fail')
        self.assertIn('recorded semantic-review scope differs from reviewed scope',result['errors'])
    def test_I08_workstream_review_includes_review_only_criteria(self):
        contracts=copy.deepcopy(self.c.contracts)
        contracts['spec']['criteria'].append({'id':'R1','given':'A governance-only constraint','when':'The accepted plan is assessed','then':['The constraint is explicitly reviewed'],'verification_mode':'review','reason':'This is reviewed as configuration metadata, without executable behavior.','review_decision':{'decision':'APPROVED','reviewer':'fixture-reviewer','recorded_by':'fixture-coordinator','policy':POLICY}})
        contracts['plan']['spec_digest']=digest(contracts['spec'])
        from verification.traceability.coverage import validate_plan
        self.assertEqual(validate_plan(contracts['spec'],contracts['plan'],contracts['graph']),[])
        review=copy.deepcopy(self.c.review)
        review['spec_digest']=digest(contracts['spec']);review['plan_digest']=digest(contracts['plan'])
        review['criterion_ids'].append('R1')
        review['criteria'].append({'id':'R1','coverage_decision':'APPROVED','assessment':'The governance constraint is explicitly accounted for.','type_adequacy':{}})
        self.assertEqual(review_errors(self.c.root,contracts,review,self.c.sha),[])
        review['criterion_ids'].remove('R1');review['criteria'].pop()
        self.assertIn('missing per-criterion/test semantic review',review_errors(self.c.root,contracts,review,self.c.sha))
    def test_I09_task_review_can_acknowledge_unchanged_baseline_regression(self):
        from verification.traceability.evidence import source_digests
        c=Consumer(tasks='split');self.addCleanup(c.close)
        c.contracts=copy.deepcopy(c.contracts);c.contracts['plan']['task_scoped_baseline_regression_exemptions']={'a':['U']}
        review=copy.deepcopy(c.review)
        review.update(scope='task',task_id='a',test_ids=['U'],criterion_ids=['C1'],plan_digest=digest(c.contracts['plan']))
        review['source_digests']=source_digests(c.root,c.sha,c.contracts['plan'],['U'])
        review['criteria'][0]['type_adequacy']={'unit':{'decision':'APPROVED','assessment':'The assigned unit assertion checks a fixed public-function result.'}}
        review['tests']=[test for test in review['tests'] if test['id']=='U']
        review['tests'][0]['tdd_exemption']={'kind':'baseline-regression','reason':'This accepted test source predates the task baseline and is byte-identical; its green run is regression protection, not newly authored behavior.','reviewer_ack':True,'decision':'APPROVED'}
        self.assertEqual(review_errors(c.root,c.contracts,review,c.sha),[])
        workstream=copy.deepcopy(review);workstream.update(scope='workstream',task_id=None)
        self.assertTrue(any('baseline regression exemption is task-scoped' in error for error in review_errors(c.root,c.contracts,workstream,c.sha)))
    def test_I10_baseline_regression_exemption_rejects_changed_source(self):
        from verification.traceability.evidence import source_digests
        c=Consumer(tasks='split');self.addCleanup(c.close)
        c.contracts=copy.deepcopy(c.contracts);c.contracts['plan']['task_scoped_baseline_regression_exemptions']={'a':['U']}
        review=copy.deepcopy(c.review)
        review.update(scope='task',task_id='a',test_ids=['U'],criterion_ids=['C1'],plan_digest=digest(c.contracts['plan']))
        review['source_digests']=source_digests(c.root,c.sha,c.contracts['plan'],['U'])
        review['criteria'][0]['type_adequacy']={'unit':{'decision':'APPROVED','assessment':'The assigned unit assertion checks a fixed public-function result.'}}
        review['tests']=[test for test in review['tests'] if test['id']=='U']
        review['tests'][0]['tdd_exemption']={'kind':'baseline-regression','reason':'This accepted test source predates the task baseline and is byte-identical; its green run is regression protection, not newly authored behavior.','reviewer_ack':True,'decision':'APPROVED'}
        c.write('test_app.py',(c.root/'test_app.py').read_text()+'\n# changed after accepted baseline\n')
        candidate=c.commit('change baseline regression source')
        self.assertTrue(any('baseline regression exemption is task-scoped and requires sources unchanged from the accepted baseline' in error for error in review_errors(c.root,c.contracts,review,candidate)))

if __name__=='__main__':unittest.main()
