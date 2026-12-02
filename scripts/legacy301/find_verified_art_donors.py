import os
"""Find 4.2 English art only where its Chinese source pixels match 3.0.1."""
from pathlib import Path
import UnityPy,json,hashlib,gc,zipfile
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();T=W.parent.parent;P=Path(__file__).resolve().parents[4]
def key(a):
 try:return (a.m_Name,a.m_Width,a.m_Height,int(a.m_TextureFormat),hashlib.sha256(a.get_image_data()).hexdigest())
 except (ValueError,OSError):return None
e=UnityPy.load(str(W/'301/data.unity3d'));old={}
for o in e.objects:
 if o.type.name=='Texture2D':old.setdefault(key(o.read()),[]).append((o.assets_file.name,o.path_id))
del e;gc.collect();e=UnityPy.load(str(T/'work/upgrade42/android42/data.unity3d'));matches={}
for o in e.objects:
 if o.type.name!='Texture2D':continue
 a=o.read();k=key(a)
 if k and k in old:matches[(o.assets_file.name,o.path_id)]=dict(original=k,targets=old[k])
del e;gc.collect();print('Identical original textures across editions:',len(matches),flush=True)
donor=W/'reference42-pre5.unity3d'
if not donor.exists():
 with zipfile.ZipFile(P/'releases/4.2-English/prerelease5/PvZ-Fusion-4.2-English-prerelease5.apk') as z:donor.write_bytes(z.read('assets/bin/Data/data.unity3d'))
e=UnityPy.load(str(donor));out=W/'verified-art-donors';out.mkdir(exist_ok=True);review=[]
for o in e.objects:
 row=matches.get((o.assets_file.name,o.path_id))
 if not row or o.type.name!='Texture2D':continue
 a=o.read();k=key(a)
 if k==row['original']:continue
 if k[1:3]!=row['original'][1:3]:continue
 p=out/(str(o.path_id)+'.png');a.image.save(p);review.append(dict(row,name=a.m_Name,donor_file=o.assets_file.name,donor_id=o.path_id,png=str(p)))
(W/'verified-art-donors.json').write_text(json.dumps(review,ensure_ascii=False,indent=2),encoding='utf8');print('Changed English donor candidates:',[(r['name'],r['targets']) for r in review],flush=True)
