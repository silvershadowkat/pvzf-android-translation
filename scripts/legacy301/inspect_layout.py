import os
from pathlib import Path
import json,sys
import UnityPy
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'scripts'))
from polish_android_ui import make_generator,object_map,hierarchy_for_component,transform_for_game_object
e=UnityPy.load(str(W/'build/data.unity3d'));e.typetree_generator=make_generator('2022.3.62f1c1',W/'301/types/DummyDll')
rows=[];allrows=[];objects=object_map(e)
for o in e.objects:
 if o.type.name!='MonoBehaviour':continue
 try:t=o.read_typetree(check_read=False)
 except Exception:continue
 s=t.get('m_text',t.get('m_Text'))
 if not isinstance(s,str):continue
 if 'm_text' in t:
  hierarchy=hierarchy_for_component(objects,o);transform=transform_for_game_object(objects,o.assets_file.name,t['m_GameObject']['m_PathID']);rt=transform.read_typetree() if transform else None
  allrows.append(dict(file=o.assets_file.name,id=o.path_id,text=s,hierarchy=hierarchy,font=t.get('m_fontSize'),auto=t.get('m_enableAutoSizing'),rect=rt,transform_id=transform.path_id if transform else None))
 if any(x in s for x in ['Start Challenge','Go to the Shop','Upgrade Plants','Reset Abyss','Toggle Zombie','Toggle Plant','Previous Loadout']) or s=='Player':
  rows.append(dict(file=o.assets_file.name,id=o.path_id,tree=t))
(W/'layout-candidates.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8');print([(r['id'],r['tree'].get('m_text',r['tree'].get('m_Text'))) for r in rows])
(W/'all-ui-layout.json').write_text(json.dumps(allrows,ensure_ascii=False,indent=2),encoding='utf8')
