import os
from pathlib import Path
import json,sys,struct,hashlib,gc
import UnityPy
from UnityPy.helpers import TypeTreeHelper
from UnityPy.streams import EndianBinaryReader
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'scripts'))
from polish_android_ui import make_generator,object_map
REPLACEMENTS=str.maketrans({'²':'^2','•':'-','≤':'<=','≥':'>=','≈':'~','—':'-','–':'-'})
def normal(s):return s.translate(REPLACEMENTS)
def values(x):
 if isinstance(x,str):return normal(x)
 if isinstance(x,list):return [values(v) for v in x]
 if isinstance(x,dict):return {k:values(v) for k,v in x.items()}
 return x
d=json.loads((W/'translations.json').read_text(encoding='utf8'));d['exact']={k:normal(v) for k,v in d['exact'].items()};d['regex']=[[a,normal(b)] for a,b in d['regex']]
(W/'translations.json').write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),encoding='utf8')
for name in ['LawnStrings','ZombieStrings']:
 p=W/(name+'-english.json');p.write_text(json.dumps(values(json.loads(p.read_text(encoding='utf8'))),ensure_ascii=False,indent=2),encoding='utf8')
if '--dictionary-only' in sys.argv:sys.exit(0)
path=W/'build/data.unity3d';report=json.loads((W/'build/bundle-audit.json').read_text(encoding='utf8'));e=UnityPy.load(str(path));e.typetree_generator=make_generator('2022.3.62f1c1',W/'301/types/DummyDll');objects=object_map(e);before={k:hashlib.sha256(o.get_raw_data()).hexdigest() for k,o in objects.items()};allowed={(x['file'],x['id']) for x in report['changes']};changed=[]
for key in allowed:
 o=objects[key]
 if o.type.name=='MonoBehaviour':
  tree=o.read_typetree(check_read=False);field=next((s for s in ['m_text','m_Text'] if isinstance(tree.get(s),str)),None)
  if not field:continue
  old=tree[field];target=normal(old)
  if target==old:continue
  raw=o.get_raw_data();encoded=old.encode('utf8');needle=struct.pack('<I',len(encoded))+encoded;pos=raw.find(needle);assert pos>=0 and raw.find(needle,pos+1)<0
  end=(pos+4+len(encoded)+3)&~3;encoded=target.encode();replacement=struct.pack('<I',len(encoded))+encoded;replacement+=b'\0'*(-len(replacement)%4);raw=raw[:pos]+replacement+raw[end:]
  expected=dict(tree);expected[field]=target;actual=TypeTreeHelper.read_typetree(o._get_typetree_node(),EndianBinaryReader(raw,endian=o.reader.endian),as_dict=True,assetsfile=o.assets_file,byte_size=len(raw),check_read=False);assert actual==expected
  o.set_raw_data(raw);changed.append(key)
 elif o.type.name=='TextAsset':
  data=o.read();old=data.m_Script
  try:target=json.dumps(values(json.loads(old)),ensure_ascii=False,separators=(',',':'))
  except ValueError:continue
  if target!=old:data.m_Script=target;o.save_typetree(data);changed.append(key)
temporary=path.with_name('typography-stage.unity3d');temporary.write_bytes(e.file.save(packer='lz4'));del e,objects;gc.collect();e=UnityPy.load(str(temporary))
for o in e.objects:
 key=(o.assets_file.name,o.path_id)
 if key not in changed:assert hashlib.sha256(o.get_raw_data()).hexdigest()==before[key],key
del e;gc.collect();temporary.replace(path);report['bundle_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();report['typography_normalization']=dict(mapping={'²':'^2','•':'-','≤':'<=','≥':'>=','≈':'~','—':'-','–':'-'},changed_objects=len(changed))
(W/'build/bundle-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print('Font-safe typography normalized:',len(changed),'objects',flush=True)
