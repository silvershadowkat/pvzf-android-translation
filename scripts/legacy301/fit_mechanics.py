import os
"""Fit the six mechanics explanations inside the existing body rectangle."""
from pathlib import Path
import sys,json,hashlib,gc,UnityPy
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'scripts'))
from polish_android_ui import make_generator,object_map
path=W/'build/data.unity3d';e=UnityPy.load(str(path));e.typetree_generator=make_generator('2022.3.62f1c1',W/'301/types/DummyDll');objects=object_map(e);key=('resources.assets',139416);o=objects[key];t=o.read_typetree(check_read=False);assert t['m_text'].startswith('<color=#720026>Enflamed') and t['m_text'].count('<color=')==6
before={k:hashlib.sha256(v.get_raw_data()).hexdigest() for k,v in objects.items()};t.update(m_enableAutoSizing=1,m_fontSizeMin=2.5,m_fontSizeMax=4.0);o.save_typetree(t)
temporary=path.with_name('mechanics-fit-stage.unity3d');temporary.write_bytes(e.file.save(packer='lz4'));del e,objects;gc.collect();e=UnityPy.load(str(temporary));e.typetree_generator=make_generator('2022.3.62f1c1',W/'301/types/DummyDll')
for o in e.objects:
 k=(o.assets_file.name,o.path_id)
 if k==key:assert o.read_typetree(check_read=False)==t
 else:assert hashlib.sha256(o.get_raw_data()).hexdigest()==before[k],k
del e;gc.collect();temporary.replace(path);p=W/'build/bundle-audit.json';report=json.loads(p.read_text(encoding='utf8'));report['mechanics_body_fit']=dict(file=key[0],id=key[1],minimum_font_size=2.5,maximum_font_size=4,all_six_explanations_preserved=True);report['bundle_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();p.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print('Mechanics body fit, all six explanations preserved')
