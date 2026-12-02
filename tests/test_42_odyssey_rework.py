import copy,json,re,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from stage_42_odyssey_rework import stage_catalog
class OdysseyRework(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.review=json.loads((ROOT/'assets/odyssey-4.2-rework-review.json').read_text('utf8'))
 def test_complete_source_census_not_only_screenshots(self):
  rows=self.review['modifier_audit'];self.assertEqual(len(rows),525)
  self.assertEqual(len({(x['section'],x['id']) for x in rows}),525)
  self.assertEqual(sum(x['odyssey_family'] for x in self.review['plant_audit']),111)
  self.assertEqual(len(self.review['plant_audit']),762)
 def test_changed_effects_and_names_are_not_old_aliases(self):
  rows={(x['section'],x['id']):x for x in self.review['modifier_audit']}
  sky=rows['ultimateBuffs','2'];self.assertEqual(sky['title'],'Cherry Skystrike');self.assertIn('+200% attack power',sky['english']);self.assertNotIn('explosion damage',sky['english'])
  self.assertEqual(rows['advancedBuffs','1024']['title'],'Megaton Blast');self.assertIn('3 times',rows['advancedBuffs','1024']['english'])
  self.assertIn('taken is halved',rows['advancedBuffs','50']['english'])
  self.assertIn('timer by 0.5',rows['advancedBuffs','51']['english'])
  self.assertIn('Laser Drone production interval is halved',rows['ultimateBuffs','24']['english'])
  self.assertIn('lose 200 armor',rows['ultimateBuffs','25']['english'])
 def test_investment_values_and_conditions_match_current_source(self):
  rows={x['id']:x['english'] for x in self.review['modifier_audit'] if x['section']=='investmentBuffs'}
  for id,terms in {'11':['6 plants','30%'],'1003':['2% HP','3% damage'],'1009':['20% attack power','more than 200'],'1013':['120%','last 50%'],'1012':['random giftbox'],'2005':['100%','or above'],'2011':['each time you reroll']}.items():
   for term in terms:self.assertIn(term,rows[id])
  self.assertNotIn('20k',rows['2006']) # Source gives no exact bounty.
  self.assertNotIn('Plant Giftbox',rows['1012']) # Source does not restrict giftbox type.
 def test_every_current_titled_record_has_full_record_alias(self):
  table=json.loads((ROOT/'assets/prerelease1-4.2-modifier-titles.json').read_text('utf8'));table.update(self.review['modifier_titles'])
  for row in self.review['modifier_audit']:
   if row['section'] in ('advancedBuffs','ultimateBuffs','debuffs'):
    self.assertEqual(table[row['source']],row['title']);self.assertEqual(table[row['english']],row['title'])
    self.assertNotIn(row['source'].split('：')[0],table) # No broad heading-only aliases.
 def test_plant_reworks_preserve_current_damage_and_timing(self):
  rows={x['id']:x['after'] for x in self.review['catalog'] if x['field']=='info'}
  facts={907:['Every 16th','6×','4.5-second'],908:['level-0','±15°'],911:['lose 200 armor'],927:['150000','36×','7 times'],943:['25%','320','7.5','60%','80%'],953:['35s','1s','50%','11 times'],955:['15 seconds','50 ×'],969:['3000 HP','2 energy'],987:['12×','48×'],992:['60 attacks','200 stacks'],5002:['1/16','3.7']}
  for id,terms in facts.items():
   for term in terms:self.assertIn(term,rows[id],(id,term))
  self.assertNotIn('Megaton Blast: +200%',rows[901]);self.assertIn('Cherry Skystrike: +200%',rows[901])
  self.assertIn('Violent Retaliation:',rows[910])
 def test_catalog_update_uses_ids_not_positions_and_preserves_other_fields(self):
  rows=self.review['catalog'];byid={}
  for row in rows:
   plant=byid.setdefault(row['id'],dict(seedType=row['id'],name='existing',info='existing info',cost='existing cost',other=42));plant[row['field']]=row['before']
  tree={'plants':list(reversed(list(byid.values())))};original=copy.deepcopy(tree);stage_catalog(tree,rows)
  for a,b in zip(original['plants'],tree['plants']):self.assertEqual({k:v for k,v in a.items() if k not in ('info','cost')},{k:v for k,v in b.items() if k not in ('info','cost')})
 def test_stale_or_duplicate_plant_record_fails_closed(self):
  row=self.review['catalog'][0]
  with self.assertRaises(AssertionError):stage_catalog({'plants':[dict(seedType=row['id'],**{row['field']:'changed'})]},[row])
  with self.assertRaises(AssertionError):stage_catalog({'plants':[dict(seedType=row['id'],**{row['field']:row['before']})]*2},[row])
 def test_no_untranslated_targets_or_changed_plant_names(self):
  for row in self.review['catalog']:
   self.assertIn(row['field'],('info','cost'));self.assertFalse(re.search('[\u3400-\u9fff]',row['after']));self.assertNotIn('Tangled Debuff',row['after'])
  for row in self.review['metadata_display_corrections']:self.assertFalse(re.search('[\u3400-\u9fff]',row['english']))
 def test_recipe_captions_use_current_ingredients_and_quantities(self):
  costs={x['id']:x['after'] for x in self.review['catalog'] if x['field']=='cost'}
  self.assertIn('Peashooter×4',costs[908]);self.assertIn('Puff-shroom',costs[908]);self.assertNotIn('Gatling Snow',costs[908])
  self.assertIn('Gatling Icicle-shroom',costs[987]);self.assertIn('Peashooter',costs[987])
 def test_shifted_modifier_source_fails_before_writing_metadata(self):
  from unittest.mock import patch
  from types import SimpleNamespace
  from stage_42_odyssey_rework import stage_metadata
  row=dict(self.review['metadata_display_corrections'][0],index=0)
  before=SimpleNamespace(text='changed source',raw=b'changed source');current=SimpleNamespace(text=row['before'],raw=row['before'].encode())
  with patch('stage_42_odyssey_rework.parse_metadata',side_effect=[(None,[before]),(None,[current])]):
   with self.assertRaises(AssertionError):stage_metadata(b'original',b'candidate',[row])

if __name__=='__main__':unittest.main()
