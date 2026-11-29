"""Apply source-guarded 4.2 display translations without moving gameplay data."""
import argparse,copy,gc,hashlib,json,re
from pathlib import Path
import UnityPy
from migrate_version_text import is_display_asset_field
from polish_android_ui import make_generator,hierarchy_for_component,object_map

def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def apply(tree,row,target):
 asset=row['asset']
 if 'id' in row and asset in ('LawnStrings','ZombieStrings','DetailStrings'):
  group,key={'LawnStrings':('plants','seedType'),'ZombieStrings':('zombies','theZombieType'),'DetailStrings':('details','id')}[asset]
  # DetailStrings uses its display title as the stable identity in the migration.
  candidates=[v for v in tree[group] if v.get(key)==row['id']]
  if not candidates and asset=='DetailStrings':candidates=[v for v in tree[group] if v.get(row['field'])==row['source']]
  assert len(candidates)==1,(asset,row['id'])
  record=candidates[0];field=row['field'];assert record[field]==row['source'],(asset,row['id'],field)
  record[field]=target
 else:
  path=row['field'];assert is_display_asset_field(asset,tuple(path))
  node=tree
  for k in path[:-1]:node=node[k]
  assert node[path[-1]]==row['source'],(asset,path)
  node[path[-1]]=target

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('base','review','payload','output','report'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--dlls',type=Path,required=True)
 a=p.parse_args();review=json.loads(a.review.read_text('utf8'));env=UnityPy.load(str(a.base))
 before={(o.assets_file.name,o.path_id):hashlib.sha256(o.get_raw_data()).hexdigest() for o in env.objects}
 objects={};catalogs={}
 for o in env.objects:
  if o.type.name!='TextAsset':continue
  d=o.read()
  try:t=json.loads(d.m_Script.lstrip('\ufeff'))
  except (ValueError,AttributeError):continue
  assert d.m_Name not in objects,d.m_Name
  objects[d.m_Name]=(o,d);catalogs[d.m_Name]=t
 original=copy.deepcopy(catalogs);count=0
 for row in review['pending']:
  apply(catalogs[row['asset']],row,review['exact'][row['source']]);count+=1
 for name,items in review['new_almanacs'].items():
  group,key=('plants','seedType') if name=='LawnStrings' else ('zombies','theZombieType')
  byid={str(r[key]):r for r in catalogs[name][group]}
  for ident,fields in items.items():
   for field,target in fields.items():byid[ident][field]=target
 changed=[];ui_changes=[]
 env.typetree_generator=make_generator('2022.3.62f1',a.dlls);bykey=object_map(env)
 for row in review.get('ui_fields',[]):
  o=bykey[(row['file'],row['id'])];tree=o.read_typetree(check_read=False)
  assert 'AlmanacBuffMenu' in hierarchy_for_component(bykey,o)
  assert tree['m_text']==row['source_text'] and tree['m_fontSize']==row['expected_size']
  original_raw=o.get_raw_data();o.save_typetree(tree);assert o.get_raw_data()==original_raw,'Unsafe UI round-trip'
  tree['m_fontSize']=tree['m_fontSizeBase']=row['font_size']
  if row.get('font'):
   old=bykey[(row['file'],tree['m_fontAsset']['m_PathID'])];assert old.peek_name()==row['expected_font']
   reference=bykey[(row['file'],row['font_source_component'])].read_typetree(check_read=False)
   assert reference['m_text']==row['font_source_text']
   new=bykey[(row['file'],reference['m_fontAsset']['m_PathID'])];assert new.peek_name()==row['font']
   font=new.read_typetree(check_read=False)
   assert 'm_AtlasTextures' in font
   tree['m_fontAsset']={'m_FileID':0,'m_PathID':new.path_id};tree['m_sharedMaterial']=font['material']
  o.save_typetree(tree);changed.append((o.assets_file.name,o.path_id));ui_changes.append(row)
 for name,t in catalogs.items():
  if t==original[name]:continue
  o,d=objects[name];d.m_Script=json.dumps(t,ensure_ascii=False,separators=(',',':'));d.save();changed.append((o.assets_file.name,o.path_id))
 for name in ('LawnStrings','ZombieStrings','DetailStrings'):
  (a.payload/'almanac-refresh'/(name+'.json')).write_text(json.dumps(catalogs[name],ensure_ascii=False,indent=2)+'\n','utf8')
 a.output.write_bytes(env.file.save(packer='lz4'));del env,objects;gc.collect()
 env=UnityPy.load(str(a.output));after={(o.assets_file.name,o.path_id):hashlib.sha256(o.get_raw_data()).hexdigest() for o in env.objects}
 assert before.keys()==after.keys()
 assert set(k for k in before if before[k]!=after[k])==set(changed)
 a.report.write_text(json.dumps(dict(base_sha256=sha(a.base),sha256=sha(a.output),verified_objects=len(before),pending_occurrences_applied=count,changed_display_objects=changed,ui_fields=ui_changes,only_reviewed_display_objects_changed=True),indent=2),'utf8')
 print('Verified',len(before),'objects;',len(changed),'reviewed display objects updated.',flush=True)
if __name__=='__main__':main()
