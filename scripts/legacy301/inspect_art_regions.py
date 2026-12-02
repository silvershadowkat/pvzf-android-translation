import os
from pathlib import Path
import json,UnityPy
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();e=UnityPy.load(str(W/'build/data.unity3d'));targets={183,498,507,1289,2328,134,156,669,528,635,794};rows=[]
for o in e.objects:
 if o.type.name!='Sprite':continue
 a=o.read();texture=a.m_RD.texture.path_id
 if texture in targets:rows.append(dict(id=o.path_id,name=a.m_Name,texture=texture,rect=dict(x=a.m_Rect.x,y=a.m_Rect.y,width=a.m_Rect.width,height=a.m_Rect.height),textureRect=dict(x=a.m_RD.textureRect.x,y=a.m_RD.textureRect.y,width=a.m_RD.textureRect.width,height=a.m_RD.textureRect.height),offset=dict(x=a.m_RD.textureRectOffset.x,y=a.m_RD.textureRectOffset.y)))
(W/'art-regions.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8');print('Selected sprite regions:',len(rows))
