import sys,re,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from display_template_rules import rule

class DisplayTemplates(unittest.TestCase):
 def test_unlock_variants(self):
  pattern,target=rule('解锁{0}项你喜欢的植物','Unlock {0} plants of your choice')
  for n in (1,2,12):self.assertEqual(re.fullmatch(pattern,f'解锁{n}项你喜欢的植物')[1],str(n))
  self.assertIsNone(re.fullmatch(pattern,'解锁2项你喜欢的植物-extra'))
 def test_formatted_values_are_not_formatted_twice(self):
  pattern,target=rule('攻击+{0:P0}','Attack +{0:P0}')
  self.assertEqual(target,'Attack +{0}');self.assertEqual(re.fullmatch(pattern,'攻击+15%')[1],'15%')
 def test_reordered_and_repeated_arguments(self):
  pattern,target=rule('名称{1} / 数量{0} / 再次{1}','Count {0}; name {1}; repeat {1}')
  self.assertEqual(target,'Count {1}; name {0}; repeat {0}')
  self.assertIsNotNone(re.fullmatch(pattern,'名称Pea / 数量2 / 再次Pea'))
  self.assertIsNone(re.fullmatch(pattern,'名称Pea / 数量2 / 再次Nut'))
 def test_ambiguous_or_unsupported_templates_rejected(self):
  self.assertIsNone(rule('{0}{1}植物','Plants {0}{1}'))
  self.assertIsNone(rule('{{植物}} {0}','{{Plants}} {0}'))
  self.assertIsNone(rule('植物{0}','Plant {1}'))
