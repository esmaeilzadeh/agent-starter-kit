"""Disposable consumer with real domain and separate-process CLI assertions."""
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from verification.traceability.adapters import run_tests
from verification.traceability.contracts import POLICY,digest
from verification.traceability.evidence import accept_plan,inventory,load_accepted,record_test_review,source_digests,write_json
from traceability_support import seed_model

SOURCE=Path(__file__).resolve().parents[2]
class Consumer:
    def __init__(self,omit_e2e=False,tasks=False,behavior_change=True,change_kind="new",split_failure=False,start_task_before_candidate=False,node=False,local_kit=False):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.local_kit=local_kit
        self.git('init','-q','-b','agent/w');self.git('config','user.email','test@example.com');self.git('config','user.name','Test')
        self.write('.gitignore','__pycache__/\nverification-result.json\nwork/w/traceability/\nwork/w/inner-loop/state.*\nwork/w/inner-loop/results/\nwork/w/inner-loop/evidence/\n')
        if local_kit:
            subprocess.run([str(SOURCE/'band'),'install','--skip-prepare',str(self.root)],check=True,
                           stdout=subprocess.DEVNULL)
        else:
            shutil.copytree(SOURCE/'.agents/band/verification',self.root/'.agents/band/verification',ignore=shutil.ignore_patterns('__pycache__'))
            shutil.copytree(SOURCE/'.agents/band/stages',self.root/'.agents/band/stages',ignore=shutil.ignore_patterns('__pycache__'))
            shutil.copytree(SOURCE/'_band/scripts',self.root/'_band/scripts',ignore=shutil.ignore_patterns('__pycache__'))
            shutil.copytree(SOURCE/'.agents/band/bindings',self.root/'.agents/band/bindings',ignore=shutil.ignore_patterns('__pycache__'))
            shutil.copytree(SOURCE/'_band/bindings',self.root/'_band/bindings',ignore=shutil.ignore_patterns('__pycache__'))
            shutil.copy2(SOURCE/'band',self.root/'band')
            self.write(POLICY,(SOURCE/POLICY).read_text())
        self.write('.agents/verification.yaml',"schema: band-checkplan/v1\nno_production_datastore: true\nchecks:\n  - id: syntax\n    tier: mandatory\n    command: python3 -c 'import app'\n")
        self.write('app.py',"import sys\ndef render(value): return value\nif __name__=='__main__': print(render(sys.argv[1]))\n")
        if not behavior_change:self.write('app.py',"import sys\ndef render(value): return value.upper()\nif __name__=='__main__': print(render(sys.argv[1]))\n")
        self.write('test_app.py',"import subprocess,sys,unittest\nfrom app import render\nclass Cases(unittest.TestCase):\n def test_unit(self): self.assertEqual(render('hello'),'HELLO')\n def test_cli(self):\n  p=subprocess.run([sys.executable,'app.py','hello'],capture_output=True,text=True)\n  self.assertEqual(p.returncode,0)\n  self.assertEqual(p.stdout.strip(),'HELLO')\n")
        self.spec={'schema':'band-spec/v1','work_id':'w','revision':1,'criteria':[{'id':'C1','given':'lowercase text','when':'rendered through domain or CLI','then':['uppercase text is returned'],'verification_mode':'tests'}]}
        self.plan={'schema':'band-test-plan/v1','work_id':'w','spec_digest':digest(self.spec),'obligations':[{'criterion_id':'C1','required_types':['unit','e2e']}],
                   'runners':[{'id':'r','adapter':'unittest','argv':['python3','-m','unittest','test_app']}],'task_scopes':[],
                   'tests':[{'id':name,'criterion_ids':['C1'],'type':kind,'change_kind':change_kind,'scenario':{'given':'hello','when':'rendered '+kind,'then':['HELLO']},'expected_assertions':[{'criterion_id':'C1','checks':['Exact HELLO output']}],'runner_id':'r','case_id':'test_app.Cases.test_'+method,'source_paths':['test_app.py']} for name,kind,method in [('U','unit','unit'),('E','e2e','cli')]]}
        if node:
            self.write('app.cjs', "module.exports = value => value\n")
            self.write('test_app.cjs', """const { test } = require('node:test')
const assert = require('node:assert/strict')
const { execFileSync } = require('node:child_process')
test('unit (uppercase)', () => assert.equal(require('./app.cjs')('hello'), 'HELLO'))
test('cli', () => assert.equal(
  execFileSync(process.execPath, ['-p', "require('./app.cjs')('hello')"], { encoding: 'utf8' }).trim(),
  'HELLO'
))
""")
            self.write('.agents/verification.yaml', """schema: band-checkplan/v1
no_production_datastore: true
checks:
  - id: syntax
    tier: mandatory
    command: node --check app.cjs
""")
            self.plan['runners']=[{'id':'r','adapter':'node-test','argv':['node','--test','test_app.cjs']}]
            for test,name in zip(self.plan['tests'], ('unit (uppercase)', 'cli')):
                test.update(case_id='test_app.cjs::'+name,source_paths=['test_app.cjs'])
        if omit_e2e: self.plan['runners'][0]['argv'][-1]='test_app.Cases.test_unit'
        if tasks:
            self.write('work/w/inner-loop/tasks.yaml','schema: band-inner-loop-tasks/v1\nwork_id: w\ntasks:\n  - id: a\n    depends_on: []\n    owned_paths: [app.py]\n')
            self.plan['task_scopes']=[{'task_id':'a','test_ids':['U','E']}]
            if tasks=='split':
                self.write('work/w/inner-loop/tasks.yaml','schema: band-inner-loop-tasks/v1\nwork_id: w\ntasks:\n  - id: a\n    depends_on: []\n    owned_paths: [app.py]\n  - id: b\n    depends_on: [a]\n    owned_paths: [app.py]\n')
                self.plan['task_scopes']=[{'task_id':'a','test_ids':['U']},{'task_id':'b','test_ids':['E']}]
        if node and tasks:
            graph='work/w/inner-loop/tasks.yaml'
            self.write(graph,(self.root/graph).read_text().replace('app.py','app.cjs'))
        self.write('work/w/plan.md','# Plan\nExecute explicit unit and separate-process CLI cases.\n')
        self.write('specs/current/w.json',self.spec);self.write('specs/current/w.md','# Workstream specification\n');self.write('work/w/test-plan.json',self.plan)
        seed_model(self.root, 'w')
        self.red_sha=self.commit('faulty implementation with behavior assertions')
        decision={'decision':'APPROVED','reviewer':'fixture-independent','spec_digest':digest(self.spec),'plan_digest':digest(self.plan)}
        self.write('work/w/traceability/plan-review.json',decision)
        accept_plan(self.root,'w',self.red_sha,'fixture-independent','fixture-coordinator','work/w/traceability/plan-review.json')
        self.commit('pin accepted obligations')
        if start_task_before_candidate:
            started=self.command('inner-loop','run','w')
            if started.returncode:
                raise AssertionError(started.stdout+started.stderr)
        self.contracts=load_accepted(self.root,'w','HEAD')
        self.red=run_tests(self.root,self.contracts,self.red_sha,phase='red')
        self.write('app.py',"import sys\ndef render(value): return value.upper()\nif __name__=='__main__': print(render(sys.argv[1]))\n")
        if split_failure:self.write('app.py',"import sys\ndef render(value): return value.upper()\nif __name__=='__main__': print(sys.argv[1])\n")
        if not behavior_change:self.write('test_app.py',(self.root/'test_app.py').read_text()+'\n# Explain unchanged uppercase assertion.\n')
        if node:self.write('app.cjs', "module.exports = value => value.toUpperCase()\n")
        self.sha=self.commit('implement uppercase behavior');self.contracts=load_accepted(self.root,'w',self.sha,self.sha)
        self.review=self.make_review()
        self.write('work/w/traceability/review-input.json',self.review)
        self.record=record_test_review(self.root,'w',self.sha,self.sha,'work/w/traceability/review-input.json','fixture-coordinator')
        self.green=run_tests(self.root,self.contracts,self.sha)
    def git(self,*args):return subprocess.check_output(['git',*args],cwd=self.root,text=True,stderr=subprocess.PIPE).strip()
    def write(self,name,doc):
        path=self.root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(doc,indent=2)+'\n' if isinstance(doc,dict) else doc)
    def commit(self,msg):self.git('add','.');self.git('commit','-qm',msg);return self.git('rev-parse','HEAD')
    def close(self):self.tmp.cleanup()
    def make_review(self):
        plan=self.contracts['plan'];base=self.contracts['pin']['contract_sha']
        inv=inventory(self.root,base,self.sha,plan)
        test_ids=[t['id'] for t in plan['tests']];criterion_ids=sorted({cid for t in plan['tests'] for cid in t['criterion_ids']})
        return {'schema':'band-test-review/v2','reviewer':'fixture-independent','candidate_sha':self.sha,'base_sha':base,'spec_digest':digest(self.spec),'plan_digest':digest(plan),
                'scope':'workstream','task_id':None,'test_ids':test_ids,'criterion_ids':criterion_ids,'source_digests':source_digests(self.root,self.sha,plan),
                'inspected_sources':inv['inspected_sources'],'changed_cases':inv['changed_cases'],'inventory_exclusions':{},
                'criteria':[{'id':'C1','coverage_decision':'APPROVED','assessment':'Exact uppercase output checked at domain and public CLI','type_adequacy':{kind:{'decision':'APPROVED','assessment':assessment} for kind,assessment in [('unit','Calls public render with known literal result'),('e2e','Separate app process checks documented stdout and exit status')]}}],
                'tests':[{'id':t['id'],'decision':'APPROVED','assertion_assessment':'Checks literal HELLO, not output derived from render','counterexample':'Returning the input unchanged fails exact output comparison','tdd_continuity_assessment':'Same test source and exact output assertions in red and green'} for t in plan['tests']]}
    def context(self):return {'root':self.root,'candidate_sha':self.sha,'scope':'workstream','task_id':None,'static_checks':{'result':'pass','candidate_sha':self.sha}}
    def command(self,*args):
        env={k:v for k,v in os.environ.items() if not k.startswith(('BAND_TRACEABILITY_','VERIFY_')) and k not in {'BAND_ROOT','BAND_RUNTIME','BAND_WORK_ID'}}
        launcher=self.root/'band'
        if self.local_kit:
            launcher=SOURCE/'band'
            env.update(BAND_ROOT=str(self.root),BAND_RUNTIME=str(SOURCE))
        return subprocess.run([str(launcher),*args],cwd=self.root,text=True,capture_output=True,env=dict(env,PYTHONDONTWRITEBYTECODE='1'))
