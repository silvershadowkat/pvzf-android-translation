"""Stage the source-guarded Odyssey mechanics review over a pinned pre6 APK.

Updates only display literals, complete-record aliases and LawnStrings descriptions and recipe captions.
Does not build, sign, install or publish an APK.
"""
import argparse,collections,copy,gc,hashlib,json,re,zipfile
from pathlib import Path
import UnityPy
from build_metadata_translation import parse_metadata,build_metadata
from compact_metadata_tail import compact_metadata_tail
from protected_metadata import verify_metadata,PROTECTED_METADATA_STRINGS
from migrate_version_text import same_arguments
ROOT=Path(__file__).resolve().parents[1]
META='assets/bin/Data/Managed/Metadata/global-metadata.dat'
def digest(data):return hashlib.sha256(data).hexdigest()
def file_digest(path):
 with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def stage_catalog(tree,rows):
 original=copy.deepcopy(tree)
 for row in rows:
  assert row['asset']=='LawnStrings' and row['group']=='plants' and row['id_field']=='seedType' and row['field'] in ('info','cost')
  hits=[v for v in tree['plants'] if v['seedType']==row['id']]
  assert len(hits)==1 and hits[0][row['field']]==row['before'],('Stale plant',row['id'])
  assert digest(row['source'].encode())==row['source_sha256']
  assert row['after'] and not re.search('[\u3400-\u9fff]',row['after'])
  hits[0][row['field']]=row['after']
 restored=copy.deepcopy(tree)
 for row in rows:next(v for v in restored['plants'] if v['seedType']==row['id'])[row['field']]=row['before']
 assert restored==original,'Non-display plant data changed'
 return tree

def stage_metadata(original,current,rows):
 _,source=parse_metadata(original);layout,literals=parse_metadata(current);raw=[v.raw for v in literals]
 for row in rows:
  i=row['index'];assert source[i].text==row['source'] and literals[i].text==row['before'],('Stale modifier',i)
  assert row['source'] not in PROTECTED_METADATA_STRINGS and row['before'] not in PROTECTED_METADATA_STRINGS
  assert same_arguments(row['source'],row['english'])
  assert not re.search('[\u3400-\u9fff]',row['english'])
  raw[i]=row['english'].encode('utf8')
 result=build_metadata(current,layout,raw)
 result=compact_metadata_tail(result)
 assert [v.raw for v in parse_metadata(result)[1]]==raw
 verify_metadata(original,result)
 return result

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--edition',choices=('EN','ENAI'),required=True)
 for key in ('base','official','output'):p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();review=json.loads((ROOT/'assets/odyssey-4.2-rework-review.json').read_text('utf8'))
 assert file_digest(a.base)==review['base_edition_sha256'][a.edition]
 assert file_digest(a.official)==review['original_android_sha256']
 a.output.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(a.base) as z,zipfile.ZipFile(a.official) as official:
  metadata=stage_metadata(official.read(META),z.read(META),review['metadata_display_corrections'])
  tree=json.loads(z.read('assets/english-almanac/LawnStrings.json'));original_infos=collections.Counter(v['info'] for v in tree['plants']);stage_catalog(tree,review['catalog'])
  dictionary=json.loads(z.read('assets/english/translations.json'))
  for row in review['modifier_audit']:
   dictionary['exact'][row['source']]=row['english']
  for row in review['metadata_display_corrections']:
   dictionary['exact'][row['source']]=row['english']
  for row in review['catalog']:
   if row['field']!='info':continue
   assert original_infos[row['before']]==1
   dictionary['exact'][row['source']]=row['after']
   if re.search('[\u3400-\u9fff]',row['before']):dictionary['exact'][row['before']]=row['after']
  # English fragments are not global aliases: identical old text may describe different sources.
  dictionary['pc_commit']=dictionary['pc_overlay_commit']=review['blooms_commit']
  (a.output/'metadata.dat').write_bytes(metadata)
  (a.output/'translations.json').write_text(json.dumps(dictionary,ensure_ascii=False,separators=(',',':')),'utf8')
  (a.output/'LawnStrings.json').write_text(json.dumps(tree,ensure_ascii=False,separators=(',',':')),'utf8')
  # The base file is kept only for this reproducible staging operation.
  with z.open('assets/bin/Data/data.unity3d') as stream,(a.output/'input.unity3d').open('wb') as target:
   import shutil;shutil.copyfileobj(stream,target,1024*1024)
  bundle_before=file_digest(a.output/'input.unity3d')
 env=UnityPy.load(str(a.output/'input.unity3d'));hashes={(o.assets_file.name,o.path_id):digest(o.get_raw_data()) for o in env.objects};hits=[]
 for o in env.objects:
  if o.type.name=='TextAsset' and o.peek_name()=='LawnStrings':hits.append(o)
 assert len(hits)==1;o=hits[0];value=o.read();actual=json.loads(value.m_Script.lstrip('\ufeff'))
 stage_catalog(actual,review['catalog']);assert actual==tree
 value.m_Script=json.dumps(actual,ensure_ascii=False,separators=(',',':'));value.save();allowed={(o.assets_file.name,o.path_id)}
 (a.output/'candidate.unity3d').write_bytes(env.file.save(packer='lz4'));del env,hits,o,value;gc.collect()
 env=UnityPy.load(str(a.output/'candidate.unity3d'));after={(o.assets_file.name,o.path_id):digest(o.get_raw_data()) for o in env.objects}
 assert hashes.keys()==after.keys() and {k for k in hashes if hashes[k]!=after[k]}==allowed
 record=dict(objects_checked=len(hashes),changed_objects=sorted(allowed),candidate_bundle_sha256=file_digest(a.output/'candidate.unity3d'))
 report=dict(edition=a.edition,base_sha256=file_digest(a.base),base_bundle_sha256=bundle_before,metadata_sha256=digest(metadata),dictionary_sha256=file_digest(a.output/'translations.json'),catalog_sha256=file_digest(a.output/'LawnStrings.json'),plant_fields=len(review['catalog']),modifier_fields=len(review['metadata_display_corrections']),protected_slots_verified=True,blooms_commit=review['blooms_commit'],published=False,installed=False,**record)
 (a.output/'stage-report.json').write_text(json.dumps(report,indent=2)+'\n','utf8');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
