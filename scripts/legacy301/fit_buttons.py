import os
"""Bound reviewed narrow button captions to their existing text rectangles."""
from pathlib import Path
import json,sys,struct,hashlib,gc
import UnityPy
from UnityPy.helpers import TypeTreeHelper
from UnityPy.streams import EndianBinaryReader
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'scripts'))
from polish_android_ui import make_generator,object_map
path=W/'build/data.unity3d';e=UnityPy.load(str(path));e.typetree_generator=make_generator('2022.3.62f1c1',W/'301/types/DummyDll');objects=object_map(e)
before={k:hashlib.sha256(o.get_raw_data()).hexdigest() for k,o in objects.items()};changed=[]
captions={'Select Previous Loadout':'Previous Loadout','Go to the Shop':'Shop','Reset Abyss Challenge':'Reset Abyss','Toggle Zombie HP':'Zombie HP','Toggle Plant HP (Q)':'Plant HP'}
for row in json.loads((W/'layout-candidates.json').read_text(encoding='utf8')):
 if 'm_text' not in row['tree']:continue
 key=(row['file'],row['id']);o=objects[key];t=o.read_typetree(check_read=False);expected=dict(t);raw=o.get_raw_data();old=t['m_text'];target=captions.get(old,old)
 if old!=target:
  enc=old.encode();needle=struct.pack('<I',len(enc))+enc;pos=raw.find(needle);assert pos>=0 and raw.find(needle,pos+1)<0
  end=(pos+4+len(enc)+3)&~3;enc=target.encode();replacement=struct.pack('<I',len(enc))+enc;replacement+=b'\0'*(-len(replacement)%4);raw=raw[:pos]+replacement+raw[end:];expected['m_text']=target
 size=t['m_fontSize'];needle=struct.pack('<ffiiff',size,t['m_fontSizeBase'],t['m_fontWeight'],t['m_enableAutoSizing'],t['m_fontSizeMin'],t['m_fontSizeMax']);pos=raw.find(needle);assert pos>=0 and raw.find(needle,pos+1)<0,key
 replacement=struct.pack('<ffiiff',size,t['m_fontSizeBase'],t['m_fontWeight'],1,size*.5,size);raw=raw[:pos]+replacement+raw[pos+len(needle):]
 expected.update(m_enableAutoSizing=1,m_fontSizeMin=size*.5,m_fontSizeMax=size)
 parsed=TypeTreeHelper.read_typetree(o._get_typetree_node(),EndianBinaryReader(raw,endian=o.reader.endian),as_dict=True,assetsfile=o.assets_file,byte_size=len(raw),check_read=False);assert parsed==expected,key
 o.set_raw_data(raw);changed.append(key)
temporary=path.with_name('button-stage.unity3d');temporary.write_bytes(e.file.save(packer='lz4'));del e,objects;gc.collect();e=UnityPy.load(str(temporary))
for o in e.objects:
 key=(o.assets_file.name,o.path_id)
 if key not in changed:assert hashlib.sha256(o.get_raw_data()).hexdigest()==before[key],key
del e;gc.collect();temporary.replace(path);p=W/'build/bundle-audit.json';report=json.loads(p.read_text(encoding='utf8'));report['bundle_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();report['fitted_buttons']=changed;p.write_text(json.dumps(report,indent=2),encoding='utf8');print('Fitted button captions:',len(changed))
