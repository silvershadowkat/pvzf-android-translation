import copy,json,sys,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from stage_parallel_display import pairs

class ParallelDisplay(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.review=json.loads((R/'assets/parallel-adventure-4.2-review.json').read_text('utf8'))
 def test_complete_reviewed_fields(self):
  self.assertEqual(len(self.review['records']),43)
  self.assertEqual(sum(len(v) if isinstance(v,list) else 1 for r in self.review['records'] for v in r['source'].values()),94)
  self.assertEqual(pairs(self.review)['这里是植物大战僵尸融合版的平行时空'],'Welcome to the parallel timeline of Plants vs. Zombies Fusion.')
 def test_gameplay_fields_rejected(self):
  r=copy.deepcopy(self.review);r['records'][3]['source']['cost']=100;r['records'][3]['english']['cost']=1
  with self.assertRaises(AssertionError):pairs(r)
 def test_truncated_plot_rejected(self):
  r=copy.deepcopy(self.review);r['records'][0]['english']['startPolts'].pop()
  with self.assertRaises(AssertionError):pairs(r)
 def test_source_example_retained_without_changing_recipe(self):
  p=pairs(self.review)
  self.assertTrue(any('Sunflower and Wall-nut' in v for v in p.values()))
  self.assertTrue(any('both Sunflower and Cherry Bomb' in v for v in p.values()))
 def test_reviewed_ui_keeps_format_arguments(self):
  from migrate_version_text import same_arguments
  ui=json.loads((R/'assets/prerelease2-4.2-ui-review.json').read_text('utf8'))
  self.assertGreaterEqual(len(ui['records']),580)
  for row in ui['records']:self.assertTrue(same_arguments(row['source'],row['english']))
 def test_obsolete_brush_placeholders_have_source_reviews(self):
  from migrate_version_text import same_arguments
  review=json.loads((R/'assets/prerelease2-4.2-metadata-review.json').read_text('utf8'))
  rows=review['metadata_display_corrections']
  self.assertEqual({r['index'] for r in rows},{16736,19715,19993,21082})
  for row in rows:
   self.assertTrue(same_arguments(row['source'],row['english']))
   self.assertNotIn('Untranslated',row['english'])
