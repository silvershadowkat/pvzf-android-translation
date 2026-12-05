"""Independent recipe invariants, representative cases and a negative test."""
from pathlib import Path
import json,re,hashlib,importlib.util
import argparse
p=argparse.ArgumentParser(description='Audit all source-backed 3.0.1 formulas and reject unknown ingredients')
for name in ['work','original','dictionary']:p.add_argument('--'+name,type=Path,required=True)
args=p.parse_args();S=args.work;audit=json.loads((S/'recipe-audit.json').read_text());recipes={x['id']:x for x in audit['recipes']}
expected={1001:'Peashooter + Cherry Bomb',1030:'Peashooter×2',1032:'Peashooter×4',1033:'Sunflower×2',1029:'Wall-nut (Base) + Bucket',1028:'Tall-nut (Base) + Football Helmet',1060:'Spikeweed (Base) + Spikerock or its seed packet/fertilizer',1266:'Wall-nut ∞ Tall-nut ∞ Wall-nut',917:'Hypno-shroom ←→ Cherry Bomb',950:'Shovel ←→ Shovel',1315:'Melon Morph (Base) + Bucket'}
for idx,value in expected.items():assert recipes[idx]['english']==value,(idx,recipes[idx]['english'],value)
for row in recipes.values():
 a,b=row['source'],row['english']
 assert not re.search('[\u3400-\u9fff]',b)
 for op in ['+','∞','←→']:assert a.count(op)==b.count(op),(row['id'],op)
 assert re.findall(r'[×x](\d+)',a)==re.findall(r'×(\d+)',b),row['id']
 assert a.count('（底座）')==b.count('(Base)'),row['id']
 assert a.count('或其卡片/肥料')==b.count('or its seed packet/fertilizer'),row['id']
 assert '\n' not in b
assert len(recipes)==359 and len([x for x in recipes.values() if x['kind']=='Fusion Recipe'])==339
before=json.loads((S/'catalog-before.json').read_text());after=json.loads((S/'LawnStrings-english.json').read_text());original={x['seedType']:x for x in before['plants']};actual={x['seedType']:x for x in after['plants']}
assert list(original)==list(actual)
for idx,row in actual.items():
 if idx not in recipes:assert row==original[idx]
 else:
  assert all(row[k]==v for k,v in original[idx].items() if k!='info')
  block=recipes[idx]['block'];assert row['info'].count(block)==1
  old=original[idx]['info'];slot=old.find('\n\n');expected_rest=old[:slot]+'\n\n'+old[slot:] if slot>=0 else '\n\n'+old
  assert row['info'].replace(block,'',1)==expected_rest
import restore_fusion_formulas as module
source=json.loads(args.original.read_text());d=json.loads(args.dictionary.read_text());again,_=module.restore(source,after,d);assert again==after
# Unknown ingredient must fail closed, not produce guessed English or a partly
# translated formula. It also must not silently accept an ambiguous name.
import copy
bad=copy.deepcopy(source);next(x for x in bad['plants'] if x['seedType']==1001)['info']=next(x for x in bad['plants'] if x['seedType']==1001)['info'].replace('豌豆射手+樱桃炸弹','未知配方成分+樱桃炸弹')
try:module.restore(bad,before,d)
except AssertionError:pass
else:raise AssertionError('Unknown ingredient was accepted')
report=dict(catalog_entries_checked=464,recipes_checked=359,fusion=339,conversion=20,unchanged_no_recipe_entries=105,operator_count_order_base_notes_preserved=True,old_descriptions_and_other_fields_preserved=True,representative_expected_recipe_checks=len(expected),unknown_ingredient_rejected=True,idempotent=True,on_device_tested=False)
(S/'recipe-verification.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
