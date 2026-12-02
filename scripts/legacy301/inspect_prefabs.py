import os
from pathlib import Path
import sys,json,gc,hashlib
import UnityPy
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'scripts'))
from polish_android_ui import make_generator,object_map,hierarchy_for_component
for version in ['301','282']:
 e=UnityPy.load(str(W/version/'data.unity3d'));e.typetree_generator=make_generator('2022.3.62f1c1',W/version/'types/DummyDll');objects=object_map(e);rows=[]
 for o in e.objects:
  if o.type.name=='GameObject':
   go=o.read()
   if go.m_Name not in ['GloomShroom','CreatePlant','GameAPP','AbyssManager'] and not any('GloomShroom' in str(x) for x in [o.container]):continue
   row=dict(file=o.assets_file.name,id=o.path_id,name=go.m_Name,active=go.m_IsActive,components=[])
   for c in go.m_Component:
    ref=c.component;obj=objects.get((o.assets_file.name,ref.path_id))
    if not obj:row['components'].append(dict(missing=ref.path_id));continue
    item=dict(type=obj.type.name,id=obj.path_id)
    if obj.type.name=='MonoBehaviour':
     raw=obj.get_raw_data();fid=int.from_bytes(raw[16:20],'little',signed=True);pid=int.from_bytes(raw[20:28],'little',signed=True)
     script=obj.assets_file.externals[fid-1].path if fid else obj.assets_file.name
     script=objects.get((script.split('/')[-1],pid));item['script']=script.read().m_Name if script else str((fid,pid))
     try:item['tree']=obj.read_typetree(check_read=False)
     except Exception as err:item['error']=str(err)
    row['components'].append(item)
   rows.append(row)
  elif o.type.name=='TextAsset':
   a=o.read()
   if a.m_Name in ['plant_data','zombie_data']:
    raw=a.m_Script.encode('utf8','surrogateescape');(W/version/(a.m_Name+'.bin')).write_bytes(raw)
    print(version,a.m_Name,len(raw),raw[:50].hex(),flush=True)
 (W/version/'prefab-audit.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
 print(version,[(r['name'],r['active'],[(c['type'],c.get('script')) for c in r['components']]) for r in rows],flush=True)
 del e,objects;gc.collect()
