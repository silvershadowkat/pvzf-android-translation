import copy,json,re,sys,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from apply_42_review import apply
from migrate_version_text import same_arguments

class Version42Review(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.review=json.loads((R/'assets/prerelease1-4.2-review.json').read_text('utf8'))
  cls.titles=json.loads((R/'assets/prerelease1-4.2-modifier-titles.json').read_text('utf8'))
 def test_pending_display_occurrences_are_complete(self):
  self.assertEqual(len(self.review['pending']),918)
  for row in self.review['pending']:
   target=self.review['exact'][row['source']]
   self.assertTrue(same_arguments(row['source'],target))
 def test_new_records_are_complete_and_named(self):
  new=self.review['new_almanacs'];self.assertEqual(len(new['LawnStrings']),20);self.assertEqual(len(new['ZombieStrings']),4)
  self.assertEqual(new['LawnStrings']['5009']['name'],'Doomise-nut')
  self.assertEqual(new['LawnStrings']['5010']['name'],'Doomise-weed')
  self.assertEqual(new['ZombieStrings']['340']['name'],'Worldwide Carnival Zomboni')
  for group in new.values():
   for fields in group.values():
    self.assertTrue(fields['info']);self.assertFalse(re.search('[\u3400-\u9fff]',fields['name']+fields['info']))
 def test_reviewed_modifiers_keep_scale_and_canonical_names(self):
  rows={r['source_title']:r for r in self.review['manually_reviewed_modifiers']}
  self.assertEqual(len(rows),48)
  competitive=rows['诅咒-争强好胜']['english']
  self.assertIn('300,000,000',competitive);self.assertIn('0.0001%',competitive)
  self.assertNotIn('billion',competitive)
  self.assertIn('Kaledera Eruptor',rows['诅咒-见者有份']['english'])
  self.assertIn('Mag-nut',rows['祝福-千锤百炼']['english'])
 def test_dictionary_additions_preserve_format_arguments(self):
  for source,target in self.review['dictionary_additions'].items():
   self.assertTrue(same_arguments(source,target),(source,target))
 def test_current_metadata_mechanics_replace_stale_pc_values(self):
  rows={r['index']:r for r in self.review['metadata_display_corrections']}
  self.assertGreaterEqual(len(rows),140)
  self.assertIn('-27 to +23',rows[17599]['english'])
  self.assertIn('halved',rows[20185]['english'])
  self.assertNotIn('-3',rows[20185]['english'])
  self.assertIn('streams doubles',rows[21520]['english'])
  self.assertNotIn('×10',rows[21520]['english'])
  self.assertIn('once per 0.02s',rows[19340]['english'])
  self.assertNotIn(17601,rows) # A format notification is not a modifier body.
  for row in rows.values():
   self.assertTrue(same_arguments(row['source'],row['english']))
   self.assertIn('</nobr>：\n',row['english'])
 def test_metadata_review_rejects_changed_inputs(self):
  from apply_42_metadata_review import apply as apply_metadata
  from unittest.mock import patch
  from types import SimpleNamespace
  literal=SimpleNamespace(raw=b'source',text='source')
  with patch('apply_42_metadata_review.parse_metadata',return_value=(None,[literal])):
   with self.assertRaises(AssertionError):
    apply_metadata(b'original',b'candidate',[dict(index=0,source='shifted',before='source',english='English')])
 def test_stable_ids_survive_reordering(self):
  tree={'plants':[{'seedType':2,'info':'second'},{'seedType':1,'info':'source','gameplay':42}]}
  row=dict(asset='LawnStrings',id=1,field='info',source='source')
  apply(tree,row,'English')
  self.assertEqual(tree['plants'][0]['info'],'second');self.assertEqual(tree['plants'][1]['gameplay'],42)
  self.assertEqual(tree['plants'][1]['info'],'English')
 def test_changed_source_fails_closed(self):
  tree={'plants':[{'seedType':1,'info':'shifted'}]};before=copy.deepcopy(tree)
  with self.assertRaises(AssertionError):apply(tree,dict(asset='LawnStrings',id=1,field='info',source='old'),'English')
  self.assertEqual(tree,before)
 def test_reflection_identifier_is_not_a_display_path(self):
  with self.assertRaises(AssertionError):apply({'entries':[{'typeName':'Internal.Type'}]},dict(asset='ShootingAlmanacIndex',field=['entries',0,'typeName'],source='Internal.Type'),'Display')
 def test_title_scope_and_typed_helper(self):
  self.assertGreaterEqual(len(self.titles),1400)
  self.assertTrue(all(0<len(s)<80 and not re.search('[\u3400-\u9fff]',s) for s in self.titles.values()))
  self.assertNotIn('Ascend',self.titles.values())
  self.assertFalse(any('qualitative' in s.lower() for s in self.titles.values()))
  source=(R/'runtime/modifier_display.inc').read_text('utf8')
  self.assertIn('cls("Core","Lawnf")',source)
  self.assertIn('overload(lawn,"Before",{"System.String","System.String"})',source)
  self.assertIn('modifierAlmanacDepth',source)
 def test_42_keeps_stock_grounding(self):
  source=(R/'runtime/english.cpp').read_text('utf8')
  self.assertIn('#ifndef PVZF_GAME_42',source)
  self.assertIn('legacy vertical repair disabled',source)

if __name__=='__main__':unittest.main()
