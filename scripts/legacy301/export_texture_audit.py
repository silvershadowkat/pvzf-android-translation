import os
"""Export texture pixels for read-only OCR review, without changing game assets."""
from pathlib import Path
import UnityPy,json
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();out=W/'texture-audit';out.mkdir(exist_ok=True);e=UnityPy.load(str(W/'build/data.unity3d'));rows=[]
for o in e.objects:
 if o.type.name!='Texture2D':continue
 a=o.read()
 if a.m_Width<32 or a.m_Height<16:continue
 if 'SDF Atlas' in a.m_Name:continue
 name=o.assets_file.name+'-'+str(o.path_id)+'.png';p=out/name
 if not p.exists():a.image.save(p)
 rows.append(dict(file=o.assets_file.name,id=o.path_id,name=a.m_Name,path=str(p),width=a.m_Width,height=a.m_Height))
(W/'texture-audit.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8');print('Texture review candidates:',len(rows))
