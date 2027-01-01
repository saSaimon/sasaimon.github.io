"""Reconcile every displayed logical design count against published evidence.
This audits source report counts; it never infers extra unique cases from browsers,
HTTP steps, repeat runs, assertions, mutation phases, or hosted job conclusions.
"""
import csv,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
rows={r['title']:r for r in json.loads((ROOT/'assets/evidence-index.json').read_text())}
result=[]
def load(path):
 p=ROOT/path; raw=p.read_bytes();return json.loads(raw),hashlib.sha256(raw).hexdigest()
def check(title,path,extract):
 d,sha=load(path);design,passed,failed,not_run=extract(d)
 assert title in rows,(title,'not listed');assert design==rows[title]['logical_cases'],(title,design,rows[title]['logical_cases']);assert all(isinstance(n,int) and n>=0 for n in (design,passed,failed,not_run));assert design==passed+failed+not_run,(title,design,passed,failed,not_run)
 result.append({'project':title,'logical_cases':design,'primary_evidence_pass':passed,'primary_evidence_fail':failed,'primary_evidence_not_run':not_run,'source':path,'source_sha256':sha,'status':'PASS'})
check('Playwright Python','automation/reports/race-regression/full-python-summary.json',lambda d:(d['total'],d['passed'],d['failed']+d['errors'],d['skipped']))
check('Playwright TypeScript','automation/reports/race-regression/full-typescript-summary.json',lambda d:(d['total'],d['passed'],d['failed']+d['flaky'],d['skipped']))
check('Selenium Grid','automation/reports/selenium-grid-expanded/verification.json',lambda d:(d['unique_design']+d['legacy_or_other'],d['all_pytest']['PASSED'],d['all_pytest']['FAILED'],d['all_pytest']['SKIPPED']))
for title,slug in [('Appium + Selenium','appium-selenium'),('Playwright Mobile Walker','playwright-mobile-walker')]:
 check(title,'automation/reports/native-full-aosp/aggregate.json',lambda d,slug=slug:(lambda x:(x['designed'],x['passed'],x['failed'],x['not_run']))(d['suite_summary'][slug]))
# Separate local browser/API and current corrected hosted native matrix, with exact IDs and artifact digests.
maestro_full,maestro_sha=load('automation/reports/maestro-full-native/full-matrix-summary.json')
maestro_verify,maestro_verify_sha=load('automation/reports/maestro-full-native/verification.json')
assert maestro_full['counts']=={'PASS':198,'FAIL':0,'NOT_RUN':0} and maestro_full['total_expected']==198 and not maestro_full['integrity_errors']
assert maestro_verify['verified_cross_case_ids']==198 and maestro_verify['verified_native_junit_attachments']==216 and maestro_verify['verified_playwright_junit_cases']==198
assert maestro_verify['run_id']==53068296701 and maestro_verify['source_commit']=='0c1ef6dc24e635dbed8472a7ad09c7dc1b973f58' and maestro_verify['aggregate_sha256']==maestro_sha
maestro_rows=list(csv.DictReader((ROOT/'automation/reports/maestro-full-native/full-matrix-results.csv').open()))
assert len(maestro_rows)==198 and {r['id'] for r in maestro_rows}=={f'XM-{i:03}' for i in range(1,199)} and all(r['status']=='PASS' for r in maestro_rows)
assert len(maestro_verify['attachments'])==216 and {a['id'] for a in maestro_verify['attachments']}=={r['id'] for r in maestro_rows}

check('Playwright + Maestro','automation/reports/maestro-subset/matrix-expansion-summary.json',lambda d:(d['total_new_designed'],d['new_passed']+maestro_full['counts']['PASS'],d['new_failed'],d['new_not_executed']-maestro_full['counts']['PASS']))
result[-1].update({'current_hosted_native_run':maestro_verify['run_id'],'current_hosted_native_source':maestro_verify['source_commit'],'current_hosted_native_sha256':maestro_sha,'current_hosted_native_verification_sha256':maestro_verify_sha,'native_junit_attachments':216,'logical_native_pass':198,'separate_web_api_pass':18})
for title,rel in [('REST API automation','api-automation-expanded'),('Postman / Newman','postman-newman-expanded')]:
 check(title,'automation/reports/'+rel+'/report.json',lambda d:(d['summary']['scheduled'],d['summary']['passed'],len(d['cases'])-d['summary']['passed'],d['summary']['scheduled']-len(d['cases'])))
check('k6 Contract & Performance','automation/reports/k6-performance-expanded/contract-local-summary.json',lambda d:(d['declared_cases'],d['case_verdicts']['PASS'],d['case_verdicts']['FAIL']+d['case_verdicts']['INVALID'],d['case_verdicts']['NOT_RUN']))
check('AI Reliability Lab','engineering/lab-evidence/reliability-expanded/matrix.json',lambda d:(lambda x:(x['unique_cases'],x['passed'],x['failed'],0))(d['phases']['clean']))
check('Agentic QA Lab','engineering/lab-evidence/agentic-expanded/report.json',lambda d:(lambda s:(s['scheduled'],s['passed'],s['failed']+s['errors'],s['scheduled']-s['executed']))(d['summary']))
check('Mobility QA Orchestrator','engineering/lab-evidence/mobility-expanded/summary.json',lambda d:(lambda s:(d['case_count'],s['passed'],s['failed']+s['errors'],d['case_count']-s['executed']))(next(s for s in d['runs'] if s['name']=='clean')))
check('Document Intelligence QA','engineering/lab-evidence/document-intelligence-qa/candidate/report.json',lambda d:(lambda s:(s['scheduled'],s['passed'],s['failed'],s['blocked']))(d['summary']))
check('Locator Recovery QA','engineering/lab-evidence/locator-recovery-qa/framework-summary.json',lambda d:(d['expected']+d['unexpected']+d['flaky']+d['skipped'],d['expected'],d['unexpected']+d['flaky'],d['skipped']))
check('SupportOps Quality Lab','engineering/lab-evidence/support-ops-quality-lab/validation.json',lambda d:(d['designed'],d['passed'],d['failed'],d['designed']-d['executed']))
check('Meeting Notes Quality Lab','engineering/lab-evidence/meeting-notes-quality-lab/report.json',lambda d:(lambda s:(s['scheduled'],s['passed'],s['failed']+s['errors'],s['scheduled']-s['executed']))(d['summary']))
check('Secure SaaS Quality Gate','engineering/lab-evidence/secure-saas-quality-gate/verification.json',lambda d:(d['distinct_cases'],d['clean_passed'],d['distinct_cases']-d['clean_passed'],0))
check('Microservice Quality Lab','engineering/lab-evidence/microservice-quality-lab/report.json',lambda d:(lambda s:(s['scheduled'],s['passed'],s['failed']+s['errors'],s['scheduled']-s['executed']))(d['summary']))
# Evaluator agreement is not application PASS. Separate completion/decision counts.
aq,aq_sha=load('engineering/lab-evidence/answer-quality-evaluation/summary.json')
av,_=load('engineering/lab-evidence/answer-quality-evaluation/verification.json')
assert rows['LLM Answer Quality Evaluator']['logical_cases']==aq['unique_cases']==av['unique_cases']==av['actual_local_judgments']==216
assert av['calibration']==72 and av['holdout']==144 and av['group_disjoint'] and av['metrics_recomputed']
h=aq['metrics']['holdout']['local_judge'];c=aq['metrics']['calibration']['local_judge']
assert h['scheduled']==h['decided']==144 and c['scheduled']==c['decided']==72 and h['correct_decisions']==125 and h['false_pass']==16 and h['false_fail']==3
result.append({'project':'LLM Answer Quality Evaluator','logical_cases':216,'judgments_executed':216,'gold_agreement_all':c['correct_decisions']+h['correct_decisions'],'gold_disagreement_all':216-c['correct_decisions']-h['correct_decisions'],'holdout_false_pass':16,'source':'engineering/lab-evidence/answer-quality-evaluation/summary.json','source_sha256':aq_sha,'status':'PASS','scope':'Count reconciliation only, not evaluator quality or application PASS.'})
check('Volume & Pagination QA Lab','engineering/lab-evidence/volume-pagination-qa-lab/evidence/local/summary.json',lambda d:(lambda x:(d['unique_cases'],x['passed'],x['failed']+x['errors'],x['scheduled']-x['executed']))(d['baseline_and_indexed_runs']['indexed']))
vol,_=load('engineering/lab-evidence/volume-pagination-qa-lab/hosted/summary.json')
assert vol['fixture_before']['total']==100003 and vol['read_only_verified'] and all(x['passed']==x['scheduled']==243 for x in vol['baseline_and_indexed_runs'].values())
rag,rag_sha=load('engineering/lab-evidence/rag-retrieval-quality-lab/summary.json')
assert rag['queries']==rows['RAG Retrieval Quality Lab']['logical_cases']==216 and rag['docs']==132 and rag['dense']['status']=='EXECUTED' and rag['dense']['offline'] and rag['metrics']['bm25']['passed']==180 and rag['metrics']['bge']['passed']==192 and rag['metrics']['bge']['failed']==24
result.append({'project':'RAG Retrieval Quality Lab','logical_cases':216,'retrieval_contracts_passed_dense':192,'retrieval_contracts_failed_dense':24,'retrieval_contracts_passed_lexical':180,'source':'engineering/lab-evidence/rag-retrieval-quality-lab/summary.json','source_sha256':rag_sha,'status':'PASS','scope':'Count audit only; 24 dense contract failures, 36 lexical. Not product PASS.'})
for ver in ('3.14','3.15'):
 lex,_=load('engineering/lab-evidence/rag-retrieval-quality-lab/hosted/lexical-'+ver+'-summary.json')
 assert lex['queries']==216 and lex['metrics']['bm25']['passed']==180 and lex['dense']['status']=='NOT_REQUESTED'
check('FlowStudio No-code QA Workflow Lab','engineering/lab-evidence/flowstudio-no-code-quality-lab/report.json',lambda d:(lambda x:(x['unique_cases'],x['passed'],x['failed'],0))(d['summary']))
check('Training Marketplace Quality Lab','engineering/lab-evidence/training-marketplace-quality-lab/expanded/report.json',lambda d:(d['total'],d['passed'],d['failed'],0))
for slug,n,b in [('flowstudio-no-code-quality-lab',211,5),('training-marketplace-quality-lab',229,20)]:
 h,_=load('engineering/lab-evidence/'+slug+'/hosted-verification.json')
 assert h['exact_core_ids_verified']==n and len(h['core_runs'])==2 and all(r['passed']==n==r['case_ids'] and r['failed']==0 for r in h['core_runs']) and h['browser_actual_passed']==b
assert set(rows)=={i['project'] for i in result},(set(rows)-{i['project'] for i in result})
walker,walker_sha=load('automation/reports/walker-retest/reconciliation.json');assert walker['logical_cases']==219 and walker['unique_ids_observed_pass_at_least_once']==219 and walker['initial_verdicts']=={'PASS':110,'NOT_RUN':55,'FAIL':54} and walker['targeted_retest_verdicts']=={'PASS':109} and not walker['source_initial_complete_pass'] and not walker['retest_complete_matrix_pass'];assert len({r['id'] for r in walker['rows']})==219 and all(r['observed_pass_at_least_once'] for r in walker['rows']);
# Deployment evidence scope: same 217 IDs, not new unique cases.
deployment=[]
for folder,mode,expected,calls in [('hosted-compose-full','compose',217,432),('hosted-kind-full','kind',216,432),('hosted-compose-recovery','compose',217,432),('hosted-kind-recovery','kind',217,434)]:
 base='engineering/lab-evidence/microservice-quality-lab/'+folder+'/'
 data,digest=load(base+'report.json');verification,_=load(base+'verification.json');summary=data['summary'];ids={r['id'] for r in data['cases']}
 assert ids=={f'MSQ-{i:03}' for i in range(1,218)} and summary['scheduled']==summary['executed']==217 and summary['passed']==expected and summary['failed']==217-expected and summary['actual_client_http_calls']==calls and summary['not_scheduled_local_mutation_cases']==8 and all(summary['final_cross_service_invariants'].values())
 assert verification['report_sha256']==digest and verification['exact_junit_ids']==217
 deployment.append({'artifact':folder,'mode':mode,'logical_ids':217,'passed':expected,'failed':217-expected,'http_calls':calls,'report_sha256':digest})
print(json.dumps({'deployment_reconciliation':deployment, 'walker_retest_reconciliation':{'source_sha256':walker_sha,'unique_pass_at_least_once':219,'initial_pass':110,'target_pass':109,'note':'Cross-run only; source initial verdicts remain preserved.'},'scope':'Primary copied evidence counts reconcile to the portfolio logical case catalogue; separate hosted browser repetitions, real model holdouts and controlled fault experiments are not summed. Latest AOSP complete native campaign is primary; original full mobile failure counts remain archived, no product diagnosis inferred.','project_counts_reconciled':len(result),'status':'PASS','projects':result},indent=2))
