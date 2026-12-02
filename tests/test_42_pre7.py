import copy,json,re,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from stage_42_pre7 import stage_catalog,updated_dictionary
class FullCatalogPre7(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.review=json.loads((ROOT/'assets/prerelease7-4.2-full-catalog-review.json').read_text('utf8'));cls.prior=json.loads((ROOT/'assets/odyssey-4.2-rework-review.json').read_text('utf8'));cls.rows={(x['asset'],x['id'],x['field']):x for x in cls.review['catalog']}
 def text(self,asset,id,field='info'):return self.rows[asset,id,field]['after']
 def test_full_scope_and_candidate_dispositions(self):
  self.assertEqual(len(self.review['candidate_triage']),333)
  for x in self.review['candidate_triage']:self.assertIn(x['status'],('source_aligned_correction','retained_equivalent_current_description'));self.assertTrue(x['rationale'])
  self.assertEqual(self.review['coverage']['LawnStrings']['records'],762);self.assertEqual(self.review['coverage']['ZombieStrings']['records'],242)
 def test_normal_ranges_and_cooldowns(self):
  for id,facts in {2:['1.5-tile'],4:['0.74-tile','one lane','elapsed arming'],7:['4.5 tiles']}.items():
   for s in facts:self.assertIn(s,self.text('LawnStrings',id))
  for id,s in {15:'30s',233:'30s',240:'70s',242:'90s',300:'50s'}.items():self.assertIn(s,self.text('LawnStrings',id,'cost'))
 def test_reworked_plant_mechanics(self):
  for id,terms in {235:['40/3s','0.2×','0.7×'],210:['25×2/20s','90s'],230:['120s','150 energy'],310:['non-defensive','multiplied by 10'],355:['5×4/3.8s','four fume pulses'],362:['4.5 tiles'],368:['does not make it burrow']}.items():
   for term in terms:self.assertIn(term,self.text('LawnStrings',id))
 def test_corrected_zombie_health_and_non_bite_damage(self):
  for id,value in {44:45000,46:45000,235:12000}.items():self.assertIn('HP: '+str(value),self.text('ZombieStrings',id))
  self.assertIn('Damage: 1000 (non-biting)',self.text('ZombieStrings',332))
  for s in ['invulnerable','Freeze buildup','holding']:self.assertIn(s,self.text('ZombieStrings',15))
 def test_curse_and_squad_conditions(self):
  self.assertIn('NOT zero',self.text('ZombieStrings',72));self.assertIn('Every 1s',self.text('ZombieStrings',72))
  self.assertIn('lane count × 5',self.text('ZombieStrings',243));self.assertIn('all squad members',self.text('ZombieStrings',243))
  self.assertIn('distinct other leader type',self.text('ZombieStrings',235))
 def test_colored_sections_balanced_and_no_chinese_or_em_dash(self):
  for row in self.review['catalog']:
   text=row['after'];self.assertFalse(re.search('[\u3400-\u9fff\u2014]',text));depth=0
   for m in re.finditer('<color=[^>]+>|</color>',text):
    depth+=1 if m[0].startswith('<color=') else -1;self.assertGreaterEqual(depth,0,(row['id'],row['field']))
   self.assertEqual(depth,0,(row['id'],row['field']));self.assertNotIn('Tangled Debuff:',text)
 def test_recipes_and_empty_costs_are_not_global_aliases(self):
  d=updated_dictionary(dict(exact={},regex=[],recipe_names=[]),self.prior,self.review)
  self.assertNotIn('',d['exact']);self.assertNotIn('1000',d['exact'])
  for row in self.review['catalog']:
   if row['field']=='cost' and row['after']=='':self.assertEqual(row['source'],'')
 def test_dynamic_abyss_templates(self):
  d=updated_dictionary(dict(exact={},regex=[],recipe_names=[]),self.prior,self.review)
  source='词条刷新次数-{value}，但偶数关可以多选1个';self.assertIn('even-numbered',d['exact'][source]);self.assertNotIn('odd-numbered',d['exact'][source])
  self.assertEqual(len(self.review['abyss']),4)
  rendered=[target for pattern,target in d['regex'] if re.fullmatch(pattern,source.replace('{value}','3'))];self.assertEqual(len(rendered),1);self.assertIn('{0}',rendered[0])
 def test_duplicate_modifier_display_paths_agree(self):
  r=self.review;meta={x['index']:x for x in r['metadata']}
  self.assertIn('30%',meta[19513]['english']);self.assertIn('30%',meta[19516]['english']);self.assertNotIn('10%',meta[19516]['english'])
  self.assertIn('instantly kills',meta[20282]['english']);self.assertIn('instantly kills',meta[20283]['english'])
  self.assertIn('you own',meta[19961]['english']);self.assertIn('you own',meta[19962]['english'])
 def test_id_and_source_guards_reject_shifted_records(self):
  row=next(x for x in self.review['catalog'] if x['asset']=='ZombieStrings');src={'zombies':[dict(theZombieType=row['id'],info=row['source'])]};tree={'zombies':[dict(theZombieType=row['id'],name='existing',info=row['before'],other=7)]};old=copy.deepcopy(tree)
  stage_catalog(tree,src,[row]);self.assertEqual(tree['zombies'][0]['other'],7);self.assertEqual(tree['zombies'][0]['name'],'existing')
  with self.assertRaises(AssertionError):stage_catalog(copy.deepcopy(old),src,[dict(row,source='shifted')])
  with self.assertRaises(AssertionError):stage_catalog({'zombies':old['zombies']*2},src,[row])
  with self.assertRaises(AssertionError):stage_catalog(copy.deepcopy(old),src,[row,row])
 def test_mechanics_source_meaning(self):
  texts=[x['after'] for x in self.review['catalog'] if x['asset']=='DetailStrings']
  self.assertTrue(any('share the same cooldown' in x for x in texts));self.assertTrue(any('forward and one upward' in x and 'one left and one right' in x for x in texts));self.assertTrue(any('Drenched' in x and '5s' in x for x in texts))
if __name__=='__main__':unittest.main()
