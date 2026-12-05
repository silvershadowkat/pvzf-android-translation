"""Narrow, version-pinned layout follow-up to the calibrated font candidate."""
from pathlib import Path
import sys,json,struct,hashlib,gc,argparse
import UnityPy
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'scripts'))
from polish_android_ui import make_generator,object_map,transform_for_game_object
p=argparse.ArgumentParser(description='Fit Portal-observed captions and link stock almanac name slots')
for name in ['base-bundle','dummy-dlls','work']:p.add_argument('--'+name,type=Path,required=True)
args=p.parse_args();F=args.work;F.mkdir(parents=True,exist_ok=True)
assert hashlib.sha256(args.base_bundle.read_bytes()).hexdigest()=='c77a8c6fb8f6dca0ef40e6da4ab78bf4f3f5ce227cc72a19fedce774abc703f1'
env=UnityPy.load(str(args.base_bundle));gen=make_generator('2022.3.62f1c1',args.dummy_dlls);env.typetree_generator=gen;objects=object_map(env)
before={k:hashlib.sha256(o.get_raw_data()).hexdigest() for k,o in objects.items()};allowed={};review=[]
def save(o,t):o.save_typetree(t);allowed[o.assets_file.name,o.path_id]=t
# Tighten only the two observed Settings captions and their shadow duplicates.
for idx in [143194,143922,147341,149832]:
 o=objects['resources.assets',idx];t=o.read_typetree(check_read=False);original=t['m_text']
 assert original in ['Barley Transformation Tint','Complete All\nAdventure (Normal and Odyssey)']
 if 'Barley'in original:t['m_text']='Barley Transformation\nTint'
 else:t['m_text']='Complete All Adventure\n(Normal and Odyssey)'
 t.update(m_enableAutoSizing=1,m_fontSizeMin=9.0,m_fontSizeMax=min(t['m_fontSize'],16.0),m_enableWordWrapping=1)
 save(o,t);tr=transform_for_game_object(objects,'resources.assets',t['m_GameObject']['m_PathID']);rt=tr.read_typetree();rt['m_SizeDelta'].update(x=112.0,y=36.0);save(tr,rt)
 review.append(dict(id=idx,before=original,after=t['m_text']))
scripts={k:o.read().m_ClassName for k,o in objects.items() if o.type.name=='MonoScript'}
cards=[];texts=set();clone_on_start=[]
for k,o in objects.items():
 if o.type.name!='MonoBehaviour':continue
 raw=o.get_raw_data()
 if len(raw)<28:continue
 f,s=struct.unpack_from('<iq',raw,16);a=k[0] if not f else Path(o.assets_file.externals[f-1].path).name
 if scripts.get((a,s))!='AlmanacCard':continue
 t=o.read_typetree(check_read=False);label=t['textMesh']['m_PathID']
 if not label:
  tr=transform_for_game_object(objects,k[0],t['m_GameObject']['m_PathID']);children=tr.read_typetree()['m_Children']
  for child in children:
   childTr=objects[k[0],child['m_PathID']].read_typetree();go=objects[k[0],childTr['m_GameObject']['m_PathID']].read_typetree()
   if go['m_Name']!='Cost':continue
   for ptr in go['m_Component']:
    c=objects[k[0],ptr['component']['m_PathID']]
    if c.type.name!='MonoBehaviour':continue
    tree=c.read_typetree(check_read=False)
    if 'm_text'in tree:assert not label;label=c.path_id
  if not label:
   clone_on_start.append(dict(file=k[0],card=k[1],seed=t['theSeedType']));continue # Caption cloned on Start from the standard card prefab.
  t['textMesh']={'m_FileID':0,'m_PathID':label};save(o,t)
 texts.add((k[0],label));cards.append(dict(file=k[0],card=k[1],seed=t['theSeedType'],label=label))
for k in texts:
 o=objects[k];t=o.read_typetree(check_read=False)
 t.update(m_fontSize=28.0,m_fontSizeBase=28.0,m_enableAutoSizing=1,m_fontSizeMin=12.0,m_fontSizeMax=28.0,m_enableWordWrapping=1,m_overflowMode=1,m_characterSpacing=0.0,m_wordSpacing=0.0)
 # This older TMP schema uses combined alignment and lower-case material field.
 t['m_textAlignment']=514
 # Use the matching English atlas/material for every caption role.
 t['m_fontAsset']={'m_FileID':0,'m_PathID':138208}
 materialKey='m_sharedMaterial' if 'm_sharedMaterial'in t else 'm_fontSharedMaterial'
 assert materialKey in t,(k,list(t))
 t[materialKey]={'m_FileID':0,'m_PathID':1};save(o,t)
 tr=transform_for_game_object(objects,k[0],t['m_GameObject']['m_PathID']);rt=tr.read_typetree()
 rt['m_LocalScale']={a:0.0735054686665535 for a in ['x','y','z']};rt['m_SizeDelta'].update(x=10.0,y=3.2);rt['m_AnchoredPosition'].update(x=-0.1,y=-0.5084);save(tr,rt)
target=F/'mobile-fonts.unity3d';target.write_bytes(env.file.save(packer='lz4'));del env,objects,o,tr;gc.collect()
check=UnityPy.load(str(target));check.typetree_generator=gen;objects=object_map(check);changed=[]
assert len(objects)==len(before)==157110
for k,o in objects.items():
 if hashlib.sha256(o.get_raw_data()).hexdigest()!=before[k]:
  assert k in allowed,k
  def same(a,b):
   if isinstance(a,float) and isinstance(b,(float,int)):return abs(a-b)<0.00001
   if isinstance(a,dict):return a.keys()==b.keys() and all(same(a[n],b[n]) for n in a)
   if isinstance(a,list):return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
   return a==b
  actual=o.read_typetree(check_read=False)
  assert same(actual,allowed[k]),(k,[(n,actual.get(n),v) for n,v in allowed[k].items() if not same(actual.get(n),v)])
  changed.append(k)
assert ('resources.assets',2537) not in changed
report=dict(base_bundle_sha256=hashlib.sha256(args.base_bundle.read_bytes()).hexdigest(),output_bundle_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),objects_checked=len(objects),changed_objects=changed,cards=cards,caption_count=len(texts),clone_on_start=clone_on_start,settings=review,catalog_and_other_objects_unchanged=True)
(F/'card-layout-audit.json').write_text(json.dumps(report,indent=2),encoding='utf8');print('Verified',len(changed),'layout/link objects;',len(cards),'almanac cards;',len(texts),'captions')
