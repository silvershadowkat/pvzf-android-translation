import os
"""Compare every serialized object with the pinned unmodified 3.0.1 source."""
from pathlib import Path
import json,sys,hashlib,gc,collections
import UnityPy
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'scripts'))
from polish_android_ui import make_generator,object_map
sha=lambda b:hashlib.sha256(b).hexdigest()
e=UnityPy.load(str(W/'301/data.unity3d'));original={}
for o in e.objects:original[(o.assets_file.name,o.path_id)]=(o.type.name,sha(o.get_raw_data()))
del e;gc.collect();e=UnityPy.load(str(W/'build/data.unity3d'));changed={}
for o in e.objects:
 key=(o.assets_file.name,o.path_id);assert key in original
 if sha(o.get_raw_data())!=original[key][1]:changed[key]=dict(type=o.type.name)
assert len(e.objects)==len(original);del e;gc.collect()
old=UnityPy.load(str(W/'301/data.unity3d'));old.typetree_generator=make_generator('2022.3.62f1c1',W/'301/types/DummyDll');oldobjects=object_map(old);sources={}
for key,row in changed.items():
 o=oldobjects[key]
 if row['type'] in ['MonoBehaviour','RectTransform']:sources[key]=o.read_typetree(check_read=False)
 elif row['type'] in ['TextAsset','Texture2D','Sprite']:sources[key]=o.read_typetree()
 else:raise AssertionError(('Unexpected changed object',key,row))
del old,oldobjects;gc.collect();e=UnityPy.load(str(W/'build/data.unity3d'));e.typetree_generator=make_generator('2022.3.62f1c1',W/'301/types/DummyDll');objects=object_map(e)
def differences(a,b,path=()):
 assert type(a)==type(b),(path,type(a),type(b))
 if isinstance(a,dict):
  assert a.keys()==b.keys(),path
  for k in a:yield from differences(a[k],b[k],path+(k,))
 elif isinstance(a,list):
  if len(a)!=len(b):yield path
  else:
   for n,(x,y) in enumerate(zip(a,b)):yield from differences(x,y,path+(n,))
 elif a!=b:yield path
mono_allowed={'m_text','m_Text','m_enableAutoSizing','m_fontSizeMin','m_fontSizeMax','m_enableWordWrapping'}
for key,row in changed.items():
 o=objects[key];a=sources[key];b=o.read_typetree(check_read=False) if row['type']=='MonoBehaviour' else o.read_typetree();paths=list(differences(a,b));row['fields']=sorted({str(p[0]) for p in paths})
 if row['type']=='MonoBehaviour':assert set(row['fields'])<=mono_allowed,(key,row)
 elif row['type']=='RectTransform':assert paths==[('m_SizeDelta','x')] and b['m_SizeDelta']['x'] in [60,1100],(key,paths)
 elif row['type']=='Sprite':assert set(row['fields'])<={'m_RD','m_PixelsToUnits','m_Rect'},(key,row)
 elif row['type']=='Texture2D':
  assert a['m_TextureFormat']==b['m_TextureFormat'],key
  if a['m_Name']!='thanks':assert (a['m_Width'],a['m_Height'])==(b['m_Width'],b['m_Height']),key
 elif row['type']=='TextAsset':
  assert row['fields']==['m_Script'],(key,row)
  left=json.loads(a['m_Script']);right=json.loads(b['m_Script'])
  for p in differences(left,right):
   x=left;y=right
   for k in p:x=x[k];y=y[k]
   assert isinstance(x,str) and isinstance(y,str),(key,p)
   assert not any(0x3400<=ord(c)<=0x9fff for c in y),(key,p,y)
report=dict(objects=len(original),unchanged_objects=len(original)-len(changed),changed_objects=len(changed),changed_types=dict(collections.Counter(r['type'] for r in changed.values())),only_reviewed_display_fields_changed=True,gameplay_object_data_unchanged=True,bundle_sha256=hashlib.sha256((W/'build/data.unity3d').read_bytes()).hexdigest(),changes=[dict(file=k[0],id=k[1],**v) for k,v in changed.items()])
(W/'final-bundle-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in report.items() if k!='changes'},indent=2))
