"""Add reviewed Parallel Adventure display strings without rewriting Unity records."""
import argparse,hashlib,json,shutil,zipfile,re
from pathlib import Path
from migrate_version_text import same_arguments

PRE1_SHA='0854221f0cd4bf44f7bd371d105e0be334efde36eae4b548652fb34f78b74797'

def pairs(review):
 result={}
 for row in review['records']:
  assert row['namespace']=='NewPVZ'
  allowed={'startPolts','endPolts'} if row['class_name']=='PlotDataAsset' else {'displayName','almanacDescription'} if row['class_name'] in ('PlantDataAsset','ZombieDataAsset') else set()
  assert allowed and set(row['source'])==set(row['english'])==allowed
  for key,source in row['source'].items():
   target=row['english'][key]
   if isinstance(source,list):
    assert isinstance(target,list) and len(source)==len(target)
    items=zip(source,target)
   else:items=[(source,target)]
   for s,t in items:
    assert isinstance(s,str) and isinstance(t,str) and s and t and same_arguments(s,t)
    assert s not in result or result[s]==t,('conflicting display source',s)
    result[s]=t
 return result

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('apk','review','output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--ui-review',type=Path)
 p.add_argument('--metadata-review',type=Path)
 p.add_argument('--original-metadata',type=Path)
 a=p.parse_args()
 with a.apk.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==PRE1_SHA
 review=json.loads(a.review.read_text('utf8'));translations=pairs(review);formats={};ui={}
 out=a.output;(out/'english').mkdir(parents=True,exist_ok=True);(out/'almanac-refresh').mkdir(exist_ok=True)
 with zipfile.ZipFile(a.apk) as z:
  d=json.loads(z.read('assets/english/translations.json'));old=set(d['exact']);d['exact'].update(translations)
  metadata=z.read('assets/bin/Data/Managed/Metadata/global-metadata.dat')
  if a.ui_review:
   ui=json.loads(a.ui_review.read_text('utf8'));assert ui['base_apk_sha256']==PRE1_SHA and ui['metadata_sha256']==hashlib.sha256(metadata).hexdigest()
   from build_metadata_translation import parse_metadata
   from display_template_rules import rule,PAIR
   literals=parse_metadata(metadata)[1]
   assert all(r'([^\r\n]{1,160})' not in entry[0] for entry in d['regex']), 'Reviewed template signature overlaps the base rules'
   for row in ui['records']:
    assert literals[row['index']].text==row['source'] and same_arguments(row['source'],row['english'])
    d['exact'][row['source']]=row['english']
   formats={};weights={}
   for literal in literals:
    target=d['exact'].get(literal.text)
    if not target or re.search('[\u3400-\u9fff]',target):continue
    item=rule(literal.text,target)
    if item:
     assert item[0] not in formats or formats[item[0]]==item[1], ('Ambiguous formatted display template',literal.text,item,formats.get(item[0]))
     formats[item[0]]=item[1]
     from display_template_rules import SLOT
     weights[item[0]]=len(SLOT.sub('',literal.text))
   formats[r'^确认\s*(\d{1,4})/(\d{1,4})$']='Confirm {0}/{1}'
   names=set(d['recipe_names'])
   for row in review['records']:
    if 'displayName' in row['source']:names.update((row['source']['displayName'],row['english']['displayName']))
   d['recipe_names']=sorted(names)
   # Reviewed whole templates take priority over older broad PC patterns.
   d['regex']=[[s,formats[s]] for s in sorted(formats,key=lambda s:-weights.get(s,1000))]+[x for x in d['regex'] if x[0] not in formats]
   print('Added',len(formats),'bounded formatted-display rules.')
  if a.metadata_review:
   assert a.original_metadata, 'Original metadata is required for source-guarded corrections'
   correction=json.loads(a.metadata_review.read_text('utf8'));original=a.original_metadata.read_bytes()
   assert hashlib.sha256(original).hexdigest()==correction['original_metadata_sha256']
   assert hashlib.sha256(metadata).hexdigest()==correction['candidate_metadata_sha256']
   from apply_42_metadata_review import apply
   metadata=apply(original,metadata,correction['metadata_display_corrections'])
   for row in correction['metadata_display_corrections']:d['exact'][row['source']]=row['english']
  (out/'english/translations.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n','utf8')
  (out/'metadata.dat').write_bytes(metadata)
  for name in ('LawnStrings','ZombieStrings','DetailStrings'):(out/'almanac-refresh'/(name+'.json')).write_bytes(z.read('assets/english-almanac/'+name+'.json'))
 (out/'translation-report.json').write_text(json.dumps(dict(previous_keys_retained=old<=d['exact'].keys(),pc_commit=d['pc_commit'],display_only_additions=len(translations),parallel_display_occurrences=94,ui_display_literals=len(ui.get('records',[])),formatted_display_rules=len(formats),runtime_exact=len(d['exact']),runtime_regex=len(d['regex']))),encoding='utf8')
 print('Staged',len(translations),'distinct display strings; managed Almanacs unchanged;',
       'source-guarded metadata corrections applied.' if a.metadata_review else 'metadata unchanged.')
if __name__=='__main__':main()
