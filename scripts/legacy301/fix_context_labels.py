import os
from pathlib import Path
import sys,json,hashlib,gc,struct
import UnityPy
from UnityPy.helpers import TypeTreeHelper
from UnityPy.streams import EndianBinaryReader
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'scripts'))
from polish_android_ui import make_generator,object_map
path=W/'build/data.unity3d';report=json.loads((W/'build/bundle-audit.json').read_text(encoding='utf8'));e=UnityPy.load(str(path));e.typetree_generator=make_generator('2022.3.62f1c1',W/'301/types/DummyDll');objects=object_map(e)
sources=json.loads((W/'inputs.json').read_text(encoding='utf8'));changed=[];before={k:hashlib.sha256(o.get_raw_data()).hexdigest() for k,o in objects.items()}
for source in sources:
 if source['kind']!='Component':continue
 duplicate_help=source['id'] in [139395,145463] and source['hierarchy'][-1]=='Thanks'
 close=source['text']=='关闭'
 if not duplicate_help and not close:continue
 if close:assert any(name in ['Close','Goback','Quit'] for name in source['hierarchy']),source
 key=(source['file'],source['id']);o=objects[key];tree=o.read_typetree(check_read=False);field=source['path'][-1];old=tree[field]
 target='' if duplicate_help else 'Close'
 if old==target:continue
 if close:assert old=='Disabled',(key,old)
 if duplicate_help:assert old.startswith(('Development Team','Hotkeys:')),(key,old[:80])
 raw=o.get_raw_data();encoded=old.encode('utf8');needle=struct.pack('<I',len(encoded))+encoded;pos=raw.find(needle);assert pos>=0 and raw.find(needle,pos+1)<0
 end=(pos+4+len(encoded)+3)&~3;encoded=target.encode();replacement=struct.pack('<I',len(encoded))+encoded;replacement+=b'\0'*(-len(replacement)%4);raw=raw[:pos]+replacement+raw[end:]
 expected=dict(tree);expected[field]=target;actual=TypeTreeHelper.read_typetree(o._get_typetree_node(),EndianBinaryReader(raw,endian=o.reader.endian),as_dict=True,assetsfile=o.assets_file,byte_size=len(raw),check_read=False);assert actual==expected
 o.set_raw_data(raw);changed.append(key)
temporary=path.with_name('context-stage.unity3d');temporary.write_bytes(e.file.save(packer='lz4'));del e,objects;gc.collect()
e=UnityPy.load(str(temporary));e.typetree_generator=make_generator('2022.3.62f1c1',W/'301/types/DummyDll')
for o in e.objects:
 key=(o.assets_file.name,o.path_id)
 if key not in changed:assert hashlib.sha256(o.get_raw_data()).hexdigest()==before[key]
 else:
  t=o.read_typetree(check_read=False);assert t.get('m_text',t.get('m_Text'))==('' if o.path_id in [139395,145463] else 'Close')
del e;gc.collect();temporary.replace(path)
report['bundle_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();report['contextual_close_labels']=13;report['duplicate_help_overlays_removed']=2
(W/'build/bundle-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print('Context-aware Close labels corrected:',len(changed),flush=True)
