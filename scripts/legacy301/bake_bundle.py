import os
from pathlib import Path
import json,sys,re,struct,hashlib,base64,gc
import UnityPy
from UnityPy.helpers import TypeTreeHelper
from UnityPy.streams import EndianBinaryReader
from PIL import Image
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();R=Path(__file__).resolve().parents[2];H=W/'blooms301/PvZ_Fusion_Translator'
sys.path.insert(0,str(R/'scripts'))
from polish_android_ui import make_generator,object_map
from apply_pc_texture_translations import expand_sprite_to_full_rect,mean_pixel_error
inputs=json.loads((W/'inputs.json').read_text(encoding='utf8'));rendered=[base64.b64decode(x).decode() for x in (W/'display-tests/rendered.tsv').read_text().splitlines()]
assert len(inputs)==len(rendered)
translations={x['text']:v for x,v in zip(inputs,rendered) if x['text']!=v}
e=UnityPy.load(str(W/'301/data.unity3d'));e.typetree_generator=make_generator('2022.3.62f1c1',W/'301/types/DummyDll');objects=object_map(e)
sha=lambda b:hashlib.sha256(b).hexdigest()
originals={k:sha(o.get_raw_data()) for k,o in objects.items()};allowed=set();report=[]
def change(o,kind,**kw):
 allowed.add((o.assets_file.name,o.path_id));report.append(dict(file=o.assets_file.name,id=o.path_id,kind=kind,**kw))
bycomponent={}
for x,v in zip(inputs,rendered):
 if x['kind']=='Component' and x['path'][-1] in ['m_text','m_Text'] and x['text']!=v:bycomponent.setdefault((x['file'],x['id']),[]).append((x['text'],v,x['path']))
for key,fields in bycomponent.items():
 o=objects[key];before=o.read_typetree(check_read=False);raw=o.get_raw_data()
 for source,target,path in fields:
  old=source.encode('utf8');needle=struct.pack('<I',len(old))+old;pos=raw.find(needle)
  assert pos>=0 and raw.find(needle,pos+1)<0,(key,'ambiguous string location')
  start=pos+4;end=start+len(old);aligned=(end+3)&~3
  new=target.encode('utf8');replacement=struct.pack('<I',len(new))+new;replacement+=b'\0'*(-len(replacement)%4)
  assert pos%4==0,(key,pos,'unaligned string')
  raw=raw[:pos]+replacement+raw[aligned:]
  cursor=before
  for part in path[:-1]:cursor=cursor[part]
  cursor[path[-1]]=target
 o.set_raw_data(raw)
 after=TypeTreeHelper.read_typetree(o._get_typetree_node(),EndianBinaryReader(raw,endian=o.reader.endian),as_dict=True,assetsfile=o.assets_file,byte_size=len(raw),check_read=False)
 if after!=before:
  (W/'roundtrip-diff.json').write_text(json.dumps(dict(key=key,before=before,after=after),ensure_ascii=False,indent=2),encoding='utf8')
  raise AssertionError((key,'non-display fields changed'))
 change(o,'UI text',fields=len(fields))
for o in e.objects:
 if o.type.name!='TextAsset':continue
 a=o.read()
 if a.m_Name in ['LawnStrings','ZombieStrings']:
  data=json.loads((W/(a.m_Name+'-english.json')).read_text(encoding='utf8'))
  # Names of absent Ducky Tube entries are still real catalog names, not warnings.
  if a.m_Name=='ZombieStrings':
   for row in data['zombies']:
    if row['theZombieType'] in [11,12,13]:row['name']={11:'Ducky Tube Zombie',12:'Conehead Ducky Tube Zombie',13:'Buckethead Ducky Tube Zombie'}[row['theZombieType']]
  assert not re.search('[\u3400-\u9fff]',json.dumps(data,ensure_ascii=False))
  a.m_Script=json.dumps(data,ensure_ascii=False,separators=(',',':'));o.save_typetree(a);change(o,'Almanac',name=a.m_Name)
 else:
  try:data=json.loads(a.m_Script)
  except Exception:continue
  changes=[]
  def walk(x,path=()):
   if isinstance(x,dict):return {k:walk(v,path+(k,)) for k,v in x.items()}
   if isinstance(x,list):return [walk(v,path+(i,)) for i,v in enumerate(x)]
   if isinstance(x,str) and x in translations:changes.append(list(path));return translations[x]
   return x
  out=walk(data)
  if changes:a.m_Script=json.dumps(out,ensure_ascii=False,separators=(',',':'));o.save_typetree(a);change(o,'Level display',name=a.m_Name,paths=changes)
textures={};sprites={}
for o in e.objects:
 if o.type.name in ['Texture2D','Sprite']:
  a=o.read();(textures if o.type.name=='Texture2D' else sprites).setdefault(a.m_Name,[]).append(o)
pngs={}
for p in (H/'Localization/English').rglob('*.png'):
 if p.stem in pngs:assert Image.open(p).convert('RGBA').tobytes()==Image.open(pngs[p.stem]).convert('RGBA').tobytes(),p
 pngs[p.stem]=p
art=[]
for name,p in pngs.items():
 if name=='LogoSnow_old':continue
 targets=textures.get(name,[]);assert len(targets)==1,(name,len(targets));o=targets[0];a=o.read();im=Image.open(p).convert('RGBA');assert im.size==(a.m_Width,a.m_Height)
 a.image=im;o.save_typetree(a);change(o,'English artwork',name=name,source_sha256=sha(p.read_bytes()));art.append((name,im.copy()))
 if '/Sprites/' in p.as_posix():
  matches=sprites.get(name,[]);assert len(matches)==1,(name,len(matches));s=matches[0];a=s.read();assert a.m_RD.texture.path_id==o.path_id
  expand_sprite_to_full_rect(a,*im.size);s.save_typetree(a);change(s,'English particle mesh',name=name)
changes={k for k,o in objects.items() if originals[k]!=sha(o.data if o.data is not None else o.get_raw_data())};assert changes==allowed,(len(changes),len(allowed),changes^allowed)
output=W/'build/data.unity3d';output.parent.mkdir(exist_ok=True);output.write_bytes(e.file.save(packer='lz4'))
del e,objects,textures,sprites;gc.collect()
check=UnityPy.load(str(output));check.typetree_generator=make_generator('2022.3.62f1c1',W/'301/types/DummyDll');reopened=object_map(check);assert len(reopened)==len(originals)
for k,o in reopened.items():
 if k not in allowed:assert sha(o.get_raw_data())==originals[k],('unreviewed object changed',k)
images={}
for o in check.objects:
 if o.type.name=='Texture2D':
  a=o.read()
  if a.m_Name in pngs:images[a.m_Name]=a.image
for name,im in art:assert mean_pixel_error(im,images[name])<10,(name,'artwork error')
summary=dict(objects=len(reopened),changed_objects=len(allowed),only_reviewed_display_objects_changed=True,original_native_code_changed=False,bundle_sha256=sha(output.read_bytes()),changes=report)
(W/'build/bundle-audit.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
print('Reopened bundle verified:',len(reopened),'objects;',len(allowed),'reviewed display changes;',len(art),'English images',flush=True)
