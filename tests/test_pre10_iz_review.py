import json,re,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def words(text):
 text=text.replace('|<--------Lumos Angler Attraction Range-------->|','Lumos Angler Attraction Range').replace('|<---------┴--------->|','').replace('Blindspot for Attracted Zombies┐','Blindspot for Attracted Zombies')
 text=re.sub(r'i{3,}','',text);text=re.sub(r'-{3,}','',text)
 text=text.replace(chr(0x2014),'-');text=re.sub(r'<alpha=#00>i+(?=<)','',text)
 text=re.sub(r'<[^>]*>','',text)
 lines=[]
 for line in text.splitlines():
  line=line.strip()
  if line=='awa' or (line and set(line)=={'i'}) or (line and all(c in '╭╮╰╯─- ' for c in line)):continue
  lines.append(line.replace('┃',''))
 return re.sub(r'\s+','',''.join(lines))
class IZombieReviewTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.review=json.loads((ROOT/'assets/prerelease10-4.2-iz-review.json').read_text('utf8'))
 def test_every_stage_retains_all_reviewed_words_numbers_and_hints(self):
  for row in self.review['records']:
   reference=row['english_reference']
   with self.subTest(stage=row['name']):self.assertEqual(words(reference),words(row['after']))
 def test_all_stages_are_unique_and_spacer_blocks_are_removed(self):
  rows=self.review['records'];self.assertEqual(len(rows),92);self.assertEqual(len({x['name'] for x in rows}),92)
  for row in rows:
   self.assertNotRegex(row['after'],r'\n{3}|<size=(?:[3-9]\d|\d{3})>');self.assertNotIn(chr(0x2014),row['after'])
 def test_footer_rules_cannot_match_internal_resource_keys(self):
  for row in self.review['footers']:
   self.assertIsNone(re.fullmatch(row['pattern'],'101CustomIZ'+row['source']+', Recommended Difficulty: 0'))
   self.assertIsNotNone(re.fullmatch(row['pattern'],row['source']+', Recommended Difficulty: 0'))
if __name__=='__main__':unittest.main()
