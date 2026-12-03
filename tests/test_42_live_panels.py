import importlib.util,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('live_panels',ROOT/'scripts/audit_42_live_panels.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
class LivePanelAuditTests(unittest.TestCase):
 def setUp(self):
  self.config=dict(id=1035,attack_damage=20,attack_interval=1.5,produce_interval=0)
  self.case=dict(id=1035,profile=0,exception=False,raw='攻击力：20\n攻击间隔：1.5秒\n属性计数：0',rendered='Attack Power: 20\nAttack Interval: 1.5s\nAttribute Count: 0')
 def test_current_config_matches(self):audit.verify_case(self.case,self.config)
 def test_old_interval_rejected(self):
  self.case['raw']=self.case['raw'].replace('1.5','2.25')
  with self.assertRaises(AssertionError):audit.verify_case(self.case,self.config)
 def test_swapped_damage_rejected(self):
  self.case['raw']=self.case['raw'].replace('：20','：30')
  with self.assertRaises(AssertionError):audit.verify_case(self.case,self.config)
 def test_missing_row_rejected(self):
  self.case['raw']='属性计数：0'
  with self.assertRaises(AssertionError):audit.verify_case(self.case,self.config)
 def test_zero_stats_are_omitted(self):
  self.case.update(profile=2,raw='属性计数：0',rendered='Attribute Count: 0');audit.verify_case(self.case,self.config)
  self.case['raw']+='\n攻击力：0'
  with self.assertRaises(AssertionError):audit.verify_case(self.case,self.config)
 def test_managed_exception_rejected(self):
  self.case['exception']=True
  with self.assertRaises(AssertionError):audit.verify_case(self.case,self.config)
 def test_chinese_render_output_rejected(self):
  self.case['rendered']=self.case['raw']
  with self.assertRaises(AssertionError):audit.verify_case(self.case,self.config)
 def test_scoped_keys_do_not_replace_source_labels(self):
  rows=json.loads((ROOT/'assets/prerelease8-4.2-live-panel-review.json').read_text('utf8'))['labels']
  self.assertEqual(len({x['source'] for x in rows}),len(rows))
  for row in rows:self.assertTrue(row['key'].endswith('_plantstats'));self.assertNotEqual(row['source'],row['key'])
if __name__=='__main__':unittest.main()
