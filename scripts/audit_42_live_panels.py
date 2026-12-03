"""Verify per-configuration native live-panel captures without substituting Almanac values.

The diagnostic calls the original GetPlantInfo on controlled field objects, not
spawned combat plants. It checks the formatter/render data path for every ID;
it does not claim to exercise every plant's Awake, upgrades or combat lifecycle.
"""
import argparse,hashlib,json,math,re
from pathlib import Path
def load(p):return json.loads(Path(p).read_text('utf8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def fields(text):
 rows=[]
 for line in text.splitlines():
  assert '：' in line,line
  key,value=line.split('：',1);rows.append((key,value))
 assert len(dict(rows))==len(rows)
 return dict(rows)
def verify_case(case,config):
 assert not case['exception'],case
 actual=fields(case['raw']);profile=case['profile']
 expected={'属性计数':'0'}
 if profile==0:
  for source,key in [('攻击力','attack_damage'),('攻击间隔','attack_interval'),('生产间隔','produce_interval')]:
   value=config[key]
   if value>0:
    assert source in actual,(config['id'],source,actual)
    assert math.isclose(float(actual[source].removesuffix('秒')),value,rel_tol=1e-6,abs_tol=1e-7)
    expected[source]=actual[source]
 elif profile==1:
  expected={'护盾量':'543','攻击力':'137','诅咒任务':'3','攻击间隔':'0.375秒','攻速加成':'-25%','生产间隔':'12.5秒','属性计数':'7','属性倒计时':'3.1秒','属性倒计速率':'125%','磁力数量':'9','光照等级':'2'}
 else:assert profile==2
 assert actual==expected,(config['id'],profile,expected,actual)
 assert not re.search('[\u3400-\u9fff]',case['rendered'])
 assert len(case['rendered'].splitlines())==len(actual)
 return actual
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for key in ['configs','captures','catalog','dictionary','labels','literal-results','output']:p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();configs=load(a.configs)['plants'];catalog={x['seedType']:x for x in load(a.catalog)['plants']};dictionary=load(a.dictionary);labels=load(a.labels)['labels'];label_map={x['source']:x['english'] for x in labels}
 rows=[json.loads(line) for line in a.captures.read_text('utf8').splitlines()];assert rows[-1]=={'complete':True,'configurations':len(configs)};cases=rows[:-1];assert len(cases)==3*len(configs)
 bykey={(x['id'],x['profile']):x for x in cases};assert len(bykey)==len(cases);assert len({x['id'] for x in configs})==len(configs);assert set(catalog)<={x['id'] for x in configs}
 records=[]
 for config in sorted(configs,key=lambda x:x['id']):
  verified=[]
  for profile in range(3):
   case=bykey[(config['id'],profile)];actual=verify_case(case,config)
   rendered='\n'.join(label_map.get(k,dictionary['exact'].get(k,k))+': '+v.replace('秒','s') for k,v in actual.items())
   assert rendered==case['rendered'],(config['id'],profile,rendered,case['rendered'])
   if config['id'] in catalog:assert case['name']==catalog[config['id']]['name']
   assert not re.search('[\u3400-\u9fff]',case['name'])
   verified.append(case)
  records.append(dict(id=config['id'],type=config['type'],name=verified[0]['name'],almanac_entry=config['id'] in catalog,configuration=config,controlled_native_cases=verified,status='formatter_and_render_data_path_verified'))
 literal_results=load(a.literal_results);assert all(not re.search('[\u3400-\u9fff]',x['english']) for x in literal_results)
 proof=dict(schema=1,method='Original 4.2 native GetPlantInfo invoked on Portal for each configuration using isolated controlled field objects; parsed labels translated through the production JNI/Java path. No combat plants spawned.',limits='Does not certify individual prefab Awake/upgrade/combat lifecycle or screenshot every panel. Dynamic game fields and protected parser templates remain original.',counts=dict(plant_configurations=len(configs),almanac_plants=len(catalog),internal_configurations=len(configs)-len(catalog),native_cases=len(cases),secondary_literal_cases=len(literal_results),managed_exceptions=0,remaining_chinese_in_names_or_rendered_cases=0),inputs={key:sha(getattr(a,key)) for key in ['configs','captures','catalog','dictionary','labels']},records=records,secondary_literal_results=literal_results)
 a.output.write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n','utf8');print(json.dumps(proof['counts']))
if __name__=='__main__':main()
