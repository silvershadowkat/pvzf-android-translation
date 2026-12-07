import json,re,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class Pre11Review(unittest.TestCase):
 @classmethod
 def setUpClass(cls): cls.r=json.loads((ROOT/'assets/prerelease11-4.2-display-review.json').read_text('utf8'))
 def test_metadata_preserves_format_arguments_and_internal_keys(self):
  ids=[x['index'] for x in self.r['metadata']];self.assertEqual(len(ids),len(set(ids)))
  for x in self.r['metadata']:
   self.assertEqual(sorted(re.findall(r'\{[^{}]+\}',x['source'])),sorted(re.findall(r'\{[^{}]+\}',x['english'])),x['index'])
   self.assertNotRegex(x['english'],'[\u3400-\u9fff]')
  for x in self.r['protected_display_only']:
   self.assertNotIn(x['index'],ids);self.assertIn(x['source'],self.r['exact'])
 def test_blooms_review_uses_identity_and_keeps_newer_android_work(self):
  self.assertEqual(set(x['id'] for x in self.r['catalog']),{11,16,36,41,251,255})
  self.assertTrue(all(x['field']=='info' for x in self.r['catalog']))
  giant=next(x['after'] for x in self.r['catalog'] if x['id']==255)
  self.assertNotIn('kills all',giant.lower());self.assertIn('Wall-nut',giant)
 def test_screenshot_templates_have_complete_display_translations(self):
  byid={x['index']:x['english'] for x in self.r['metadata']}
  self.assertIn('gains {1} {2}',byid[16271]);self.assertIn('All plants',byid[17038])
  self.assertIn('75%',byid[21324]);self.assertIn('50%',byid[17231])
  self.assertIn('PeaMelon-pult',byid[20535]);self.assertIn('1.5x',byid[20308]);self.assertIn('4x',byid[20308])
 def test_display_patterns_do_not_match_resource_keys(self):
  for pattern,target in self.r['regex']:
   regex=re.compile(pattern)
   self.assertIsNone(regex.fullmatch('UI/Prefabs/Plant获得Speed'),pattern)
   self.assertIsNone(regex.fullmatch('asset_全体植物获得50%伤害增幅'),pattern)
if __name__=='__main__':unittest.main()
