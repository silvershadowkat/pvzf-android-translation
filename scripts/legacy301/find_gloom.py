import os
from pathlib import Path
import sys,json,gc
import UnityPy
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'scripts'))
from polish_android_ui import make_generator,object_map,hierarchy_for_component
for version in ['301','282']:
 e=UnityPy.load(str(W/version/'data.unity3d'));e.typetree_generator=make_generator('2022.3.62f1c1',W/version/'types/DummyDll');objects=object_map(e);rows=[]
 scripts={k:o.read().m_Name for k,o in objects.items() if o.type.name=='MonoScript'}
 for o in e.objects:
  if o.type.name!='MonoBehaviour':continue
  raw=o.get_raw_data();fid=int.from_bytes(raw[16:20],'little',signed=True);pid=int.from_bytes(raw[20:28],'little',signed=True)
  if not 0<=fid<=len(o.assets_file.externals):continue
  file=o.assets_file.externals[fid-1].path.split('/')[-1] if fid else o.assets_file.name;name=scripts.get((file,pid),'')
  if name not in ['GloomShroom','AbyssManager','PrefabManager']:continue
  tree=o.read_typetree(check_read=False);row=dict(file=o.assets_file.name,id=o.path_id,script=name,hierarchy=hierarchy_for_component(objects,o),tree=tree);rows.append(row)
  print(version,name,o.path_id,row['hierarchy'],flush=True)
 (W/version/'gloom-components.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8');del e,objects;gc.collect()
