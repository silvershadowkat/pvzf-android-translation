import os
"""Keep paragraph fields out of caption sizing, including runtime-filled cards."""
from pathlib import Path
import sys,json,hashlib,gc
import UnityPy
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'scripts'))
from polish_android_ui import make_generator,object_map
report=json.loads((W/'build/bundle-audit.json').read_text(encoding='utf8'));rows=[r for r in report['menu_label_fit'] if r['hierarchy'][0].lower() in ['description','introduce','info','content'] or (r['hierarchy'][0]=='text_1' and len(r['text'])>35)];ids={r['id'] for r in rows};fields=['m_enableAutoSizing','m_fontSizeMin','m_fontSizeMax','m_enableWordWrapping'];original=UnityPy.load(str(W/'301/data.unity3d'));original.typetree_generator=make_generator('2022.3.62f1c1',W/'301/types/DummyDll');settings={}
for o in original.objects:
 if o.type.name=='MonoBehaviour' and o.path_id in ids and o.assets_file.name=='resources.assets':
  t=o.read_typetree(check_read=False);settings[o.path_id]={k:t[k] for k in fields}
assert len(settings)==len(ids);del original;gc.collect();path=W/'build/data.unity3d';e=UnityPy.load(str(path));e.typetree_generator=make_generator('2022.3.62f1c1',W/'301/types/DummyDll');before={};changed=set()
for o in e.objects:
 key=(o.assets_file.name,o.path_id);before[key]=hashlib.sha256(o.get_raw_data()).hexdigest()
 if o.type.name=='MonoBehaviour' and o.path_id in ids and o.assets_file.name=='resources.assets':
  t=o.read_typetree(check_read=False);t.update(settings[o.path_id]);o.save_typetree(t);changed.add(key)
temporary=path.with_name('body-layout-stage.unity3d');temporary.write_bytes(e.file.save(packer='lz4'));del e;gc.collect();e=UnityPy.load(str(temporary))
for o in e.objects:
 key=(o.assets_file.name,o.path_id)
 if key not in changed:assert hashlib.sha256(o.get_raw_data()).hexdigest()==before[key],key
del e;gc.collect();temporary.replace(path);report['menu_label_fit']=[r for r in report['menu_label_fit'] if r['id'] not in ids];report['paragraph_layout_preserved']=sorted(ids);report['bundle_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();(W/'build/bundle-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print('Preserved original paragraph layout:',len(ids))
