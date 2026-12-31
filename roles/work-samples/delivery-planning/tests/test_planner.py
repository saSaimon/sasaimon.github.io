import copy,json,tempfile,unittest
from pathlib import Path
import planner
from dashboard import render
class ForecastTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config=json.loads((planner.ROOT/'data/plan.json').read_text())
        cls.baseline=planner.schedule(cls.config);cls.change=planner.schedule(cls.config,True)
    def test_baseline_reconciles(self):self.assertTrue(planner.validate(self.baseline,self.config))
    def test_change_reconciles(self):self.assertTrue(planner.validate(self.change,self.config))
    def test_known_baseline_release_target(self):
        self.assertEqual(self.baseline['release_forecast'],'2027-03-12');self.assertEqual(self.baseline['variance_business_days'],0)
    def test_change_adds_effort_and_shifts_target(self):
        self.assertEqual(self.change['total_effort_pd']-self.baseline['total_effort_pd'],11)
        self.assertEqual(self.change['release_forecast'],'2027-03-24');self.assertEqual(self.change['variance_business_days'],8)
    def test_baseline_has_no_role_overcommit(self):
        self.assertTrue(all(r['target_demand_overage_pd']==0 for r in self.baseline['capacity']))
        self.assertTrue(all(r['spillover_outside_target_pd']==0 for r in self.baseline['capacity']))
    def test_scenario_overcommit_and_spillover_explicit(self):
        row=next(r for r in self.change['capacity'] if r['sprint']=='S2' and r['role']=='Backend Engineer')
        self.assertEqual(row['capacity_pd'],8);self.assertEqual(row['targeted_effort_pd'],12);self.assertEqual(row['target_demand_overage_pd'],4)
        self.assertEqual(row['spillover_outside_target_pd'],4)
        self.assertTrue(any(r['sprint']=='OVERFLOW' and r['scheduled_pd']>0 for r in self.change['capacity']))
    def test_dependency_only_chain_is_tight(self):
        for report in [self.baseline,self.change]:
            chain=report['dependency_cpm']['tight_critical_chain'];tasks={r['id']:r for r in report['tasks']}
            self.assertEqual(chain[-1],'D28')
            for a,b in zip(chain,chain[1:]):
                self.assertIn(a,tasks[b]['deps']);self.assertTrue(tasks[a]['critical_dependency_only']);self.assertEqual(tasks[a]['float_days'],0)
    def test_reject_cycle(self):
        bad=copy.deepcopy(self.config);bad['tasks'][0]['deps']=['D28']
        with self.assertRaisesRegex(ValueError,'cycle'):planner.schedule(bad)
    def test_reject_invalid_dependency(self):
        bad=copy.deepcopy(self.config);bad['tasks'][0]['deps']=['NOT-A-TASK']
        with self.assertRaisesRegex(ValueError,'Invalid dependency'):planner.schedule(bad)
    def test_reject_duplicate_id(self):
        bad=copy.deepcopy(self.config);bad['tasks'].append(copy.deepcopy(bad['tasks'][0]))
        with self.assertRaisesRegex(ValueError,'Duplicate'):planner.schedule(bad)
    def test_deterministic_no_input_modification(self):
        original=copy.deepcopy(self.config)
        self.assertEqual(self.baseline,planner.schedule(self.config));planner.schedule(self.config,True)
        self.assertEqual(original,self.config)
    def test_actual_status_not_fabricated(self):
        for r in [self.baseline,self.change]:
            self.assertIsNone(r['actual_completion']);self.assertIsNone(r['actual_throughput'])
        readiness=planner.read_csv('readiness.csv')
        self.assertTrue(all(r['baseline_status']=='NOT VERIFIED' for r in readiness))
    def test_generated_artifact_reconciles(self):
        result=json.loads((planner.ROOT/'output/forecast.json').read_text())
        self.assertEqual(result['baseline'],self.baseline);self.assertEqual(result['change'],self.change)
        with tempfile.TemporaryDirectory() as tmp:
            render(result,Path(tmp));content=(Path(tmp)/'index.html').read_text()
            self.assertIn('Not authorized for release',content);self.assertIn('2027-03-24',content)
if __name__=='__main__':unittest.main()
