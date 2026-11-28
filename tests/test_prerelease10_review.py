import hashlib,json,re,sys,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'scripts'))
from migrate_version_text import same_arguments
class ModifierTitleReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.review=json.loads((R/'assets/prerelease10-4.1-review.json').read_text('utf8'))
        cls.titles=json.loads((R/'assets/prerelease10-modifier-titles.json').read_text('utf8'))
    def test_no_parser_or_game_data_edits(self):
        for key in ('fields','text_assets'):self.assertEqual(self.review[key],[])
        self.assertEqual(sorted(x['index'] for x in self.review['metadata']),[1725,17317,20048])
        for row in self.review['context']:
            self.assertEqual(hashlib.sha256(row['source'].encode()).hexdigest(),row['source_sha256'])
            self.assertTrue(same_arguments(row['source'],row['english']))
    def test_temporal_dilation_retains_both_plants_and_numbers(self):
        row=next(x for x in self.review['context'] if x['index']==16341)
        for token in ('Cosmo-pult','Astro-nut','2%','every second','twice'):self.assertIn(token,row['english'])
        self.assertEqual(self.titles[row['source']],'Temporal Dilation')
    def test_header_only_and_achievement_fragments_excluded(self):
        for key in ('狂战-铁卫','融合召唤：获得究极·','大富翁：攒到30000金币'):self.assertNotIn(key,self.titles)
        self.assertTrue(all(not re.search('[\u3400-\u9fff]',v) for v in self.titles.values()))
    def test_new_blooms_wording_and_canonical_names(self):
        self.assertEqual(self.review['blooms']['commit'],'ccd24ec9d7d86da4e15967cecbbd7f7b26f6a41d')
        self.assertIn('Fast Points',set(self.titles.values()))
        self.assertIn('Hidden Plants',set(self.titles.values()))
        self.assertEqual(self.review['runtime_regex_updates'][0]['english'],'Whims of Fate: Received {0} points of Luck!')
    def test_native_unknown_description_fallback_has_its_own_title(self):
        row=self.review['native_fallbacks'][0]
        self.assertEqual((row['pc_section'],row['pc_id']),('ultimateBuffs','52'))
        self.assertEqual(self.titles[row['source']],'Obsidian Formation')
        source=(R/'runtime/modifier_display.inc').read_text('utf8')
        self.assertIn('modifierTitles::obsidianFormationSource.data()',source)
