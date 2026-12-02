"""Stage the source-guarded pre7 catalog update over a pinned pre6 APK. Never publish/install."""
import argparse,collections,copy,gc,hashlib,json,re,shutil,zipfile
from pathlib import Path
import UnityPy
from stage_42_odyssey_rework import stage_metadata
ROOT=Path(__file__).resolve().parents[1];META='assets/bin/Data/Managed/Metadata/global-metadata.dat'
def digest(data):return hashlib.sha256(data).hexdigest()
def file_digest(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def select(tree,row,source=None):
 group=tree[row['group']]
 if row['id_field']:
  hits=[x for x in group if x[row['id_field']]==row['id']];assert len(hits)==1,('ID missing/duplicated',row['asset'],row['id']);return hits[0]
 assert source is not None
 indexes=[i for i,x in enumerate(source[row['group']]) if x['title']==row['id']];assert len(indexes)==1
 return group[indexes[0]]
def stage_catalog(tree,source,rows):
 original=copy.deepcopy(tree);seen=set()
 for row in rows:
  key=(row['id'],row['field']);assert key not in seen;seen.add(key)
  assert row['field'] in ('info','cost','text','title','description','condition')
  src=select(source,row,source);dst=select(tree,row,source)
  assert src[row['field']]==row['source'] and digest(row['source'].encode())==row['source_sha256'],('Source shifted',key)
  assert dst[row['field']]==row['before'],('English shifted',key)
  assert isinstance(row['after'],str) and (row['after'] or row['field']=='cost')
  assert not re.search('[\u3400-\u9fff]',row['after'])
  dst[row['field']]=row['after']
 restored=copy.deepcopy(tree)
 for row in rows:select(restored,row,source)[row['field']]=row['before']
 assert restored==original,'Non-display fields changed'
 return tree

def updated_dictionary(base,prior,review):
 d=copy.deepcopy(base)
 for row in prior['modifier_audit']:d['exact'][row['source']]=row['english']
 for row in prior['metadata_display_corrections']:d['exact'][row['source']]=row['english']
 for row in review['metadata']:d['exact'][row['source']]=row['english']
 targets=collections.defaultdict(set)
 for row in review['catalog']:
  targets[row['source']].add(row['after'])
 for row in review['catalog']:
  if not row['source'] or len(targets[row['source']])!=1:continue
  # Only complete, nonempty source records are aliases; never bare prices or empty captions.
  d['exact'][row['source']]=row['after']
  if re.search('[\u3400-\u9fff]',row['before']):d['exact'][row['before']]=row['after']
 for row in review['abyss']:
  d['exact'][row['source']]=row['after']
  if '{value}' in row['source']:
   assert row['source'].count('{value}')==row['after'].count('{value}')==1
   pattern='^'+re.escape(row['source']).replace(re.escape('{value}'),r'(-?\d+(?:\.\d+)?)')+'$'
   d['regex']=[x for x in d['regex'] if x[0]!=pattern];d['regex'].insert(0,[pattern,row['after'].replace('{value}','{0}')])
 d['pc_commit']=d['pc_overlay_commit']=review['blooms_commit'];return d

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--edition',choices=['EN','ENAI'],required=True)
 for n in ['base','official','output']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();review=json.loads((ROOT/'assets/prerelease7-4.2-full-catalog-review.json').read_text('utf8'));prior_path=ROOT/'assets/odyssey-4.2-rework-review.json';assert file_digest(prior_path)==review['prior_odyssey_review_sha256'];prior=json.loads(prior_path.read_text('utf8'))
 assert file_digest(a.base)==review['base_edition_sha256'][a.edition];assert file_digest(a.official)==review['original_android_sha256'];a.output.mkdir(parents=True,exist_ok=True)
 byasset=collections.defaultdict(list)
 for row in review['catalog']:byasset[row['asset']].append(row)
 with zipfile.ZipFile(a.official) as z:
  with z.open('assets/bin/Data/data.unity3d') as src,(a.output/'official.unity3d').open('wb') as dst:shutil.copyfileobj(src,dst,1024*1024)
  original_metadata=z.read(META)
 env=UnityPy.load(str(a.output/'official.unity3d'));sources={}
 for o in env.objects:
  if o.type.name=='TextAsset' and o.peek_name() in byasset:
   v=o.read();assert v.m_Name not in sources;sources[v.m_Name]=json.loads(v.m_Script.lstrip('\ufeff'))
 assert set(sources)==set(byasset);del env,o,v;gc.collect()
 with zipfile.ZipFile(a.base) as z:
  rows={x['index']:x for x in prior['metadata_display_corrections']};rows.update({x['index']:x for x in review['metadata']})
  metadata=stage_metadata(original_metadata,z.read(META),list(rows.values()))
  dictionary=updated_dictionary(json.loads(z.read('assets/english/translations.json')),prior,review)
  targets={}
  for name in byasset:
   if name=='ShootingAlmanacIndex':continue
   tree=json.loads(z.read('assets/english-almanac/'+name+'.json'));targets[name]=stage_catalog(tree,sources[name],byasset[name])
   (a.output/(name+'.json')).write_text(json.dumps(targets[name],ensure_ascii=False,separators=(',',':')),'utf8')
  with z.open('assets/bin/Data/data.unity3d') as src,(a.output/'input.unity3d').open('wb') as dst:shutil.copyfileobj(src,dst,1024*1024)
 (a.output/'metadata.dat').write_bytes(metadata);(a.output/'translations.json').write_text(json.dumps(dictionary,ensure_ascii=False,separators=(',',':')),'utf8')
 env=UnityPy.load(str(a.output/'input.unity3d'));before={(o.assets_file.name,o.path_id):digest(o.get_raw_data()) for o in env.objects};allowed=set();found=set()
 for o in env.objects:
  if o.type.name!='TextAsset' or o.peek_name() not in byasset:continue
  value=o.read();name=value.m_Name;assert name not in found;found.add(name);tree=json.loads(value.m_Script.lstrip('\ufeff'));stage_catalog(tree,sources[name],byasset[name])
  if name in targets:assert tree==targets[name]
  targets[name]=tree;value.m_Script=json.dumps(tree,ensure_ascii=False,separators=(',',':'));value.save();allowed.add((o.assets_file.name,o.path_id))
 assert found==set(byasset);(a.output/'candidate.unity3d').write_bytes(env.file.save(packer='lz4'));del env,o,value;gc.collect()
 env=UnityPy.load(str(a.output/'candidate.unity3d'));after={(o.assets_file.name,o.path_id):digest(o.get_raw_data()) for o in env.objects};assert before.keys()==after.keys() and {k for k in before if before[k]!=after[k]}==allowed
 report=dict(edition=a.edition,base_sha256=file_digest(a.base),metadata_sha256=digest(metadata),dictionary_sha256=file_digest(a.output/'translations.json'),candidate_bundle_sha256=file_digest(a.output/'candidate.unity3d'),catalog_sha256={name:digest(json.dumps(tree,ensure_ascii=False,separators=(',',':')).encode()) for name,tree in targets.items()},catalog_fields=len(review['catalog']),metadata_fields=len(rows),objects_checked=len(before),changed_objects=sorted(allowed),protected_slots_verified=True,blooms_commit=review['blooms_commit'])
 (a.output/'stage-report.json').write_text(json.dumps(report,indent=2)+'\n','utf8');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
