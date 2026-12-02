import os
from pathlib import Path
import json,sys,re,collections,hashlib
import UnityPy
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'scripts'))
from polish_android_ui import make_generator,object_map,hierarchy_for_component
from build_metadata_translation import parse_metadata
def walk(x,path=()):
 if isinstance(x,str):
  if re.search('[\u3400-\u9fff]',x):yield dict(path=list(path),text=x)
 elif isinstance(x,dict):
  for k,v in x.items():yield from walk(v,path+(k,))
 elif isinstance(x,list):
  for n,v in enumerate(x):yield from walk(v,path+(n,))
e=UnityPy.load(str(W/'301/data.unity3d'));e.typetree_generator=make_generator('2022.3.62f1c1',W/'301/types/DummyDll');objects=object_map(e)
inputs=[];texts=[];failures=[];textures=[];names=[];count=collections.Counter()
for o in e.objects:
 count[o.type.name]+=1
 if o.type.name=='TextAsset':
  a=o.read();folder=W/'301/textassets';folder.mkdir(exist_ok=True);payload=a.m_Script
  binary=payload.encode('utf8','surrogateescape')
  encoding='utf8'
  try:payload=binary.decode('utf-8-sig')
  except UnicodeDecodeError:
   if binary.startswith((b'\xff\xfe',b'\xfe\xff')):
    try:payload=binary.decode('utf16');encoding='utf16'
    except UnicodeError:payload=None
   else:payload=None
  if payload is None:
   texts.append(dict(name=a.m_Name,file=o.assets_file.name,id=o.path_id,bytes=len(binary),encoding='binary',cjk_fields=None));continue
  (folder/(a.m_Name+'.txt')).write_text(payload,encoding='utf8')
  try:tree=json.loads(payload.lstrip('\ufeff'))
  except Exception:tree=payload
  fields=list(walk(tree));texts.append(dict(name=a.m_Name,file=o.assets_file.name,id=o.path_id,bytes=len(payload),cjk_fields=len(fields)))
  inputs.extend(dict(kind='TextAsset',asset=a.m_Name,file=o.assets_file.name,id=o.path_id,**v) for v in fields)
 elif o.type.name=='MonoBehaviour':
  try:tree=o.read_typetree(check_read=False)
  except Exception as err:
   raw=o.get_raw_data();failures.append(dict(file=o.assets_file.name,id=o.path_id,error=str(err),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()));continue
  fields=list(walk(tree))
  if fields:
   try:hierarchy=list(hierarchy_for_component(objects,o))
   except Exception:hierarchy=[]
   inputs.extend(dict(kind='Component',file=o.assets_file.name,id=o.path_id,hierarchy=hierarchy,**v) for v in fields)
 elif o.type.name=='Texture2D':
  a=o.read();textures.append(dict(file=o.assets_file.name,id=o.path_id,name=a.m_Name,width=a.m_Width,height=a.m_Height,format=int(a.m_TextureFormat)))
 elif o.type.name=='GameObject':
  a=o.read()
  if any(k in a.m_Name.lower() for k in ['gloom','ghost','abyss']):names.append(dict(file=o.assets_file.name,id=o.path_id,name=a.m_Name))
for i,r in enumerate(parse_metadata((W/'301/global-metadata.dat').read_bytes())[1]):
 if re.search('[\u3400-\u9fff]',r.text):inputs.append(dict(kind='Metadata',index=i,text=r.text))
for name,data in [('inputs.json',inputs),('textassets.json',texts),('textures.json',textures),('decode-failures.json',failures),('ghost-objects.json',names),('inventory-summary.json',dict(objects=dict(count),cjk_inputs=len(inputs),failed_components=len(failures)))]:
 (W/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps(dict(count),indent=2));print('CJK inputs',len(inputs),'failed components',len(failures));print('TextAssets:',[(t['name'],t['cjk_fields']) for t in texts]);print('Ghost objects:',names[:25])
