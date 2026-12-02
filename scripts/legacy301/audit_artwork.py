import os
from pathlib import Path
import json,sys
from PIL import Image,ImageDraw
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();H=W/'blooms301/PvZ_Fusion_Translator';catalog=json.loads((W/'textures.json').read_text(encoding='utf8'));rows=[]
files=list((H/'Localization/English').rglob('*.png'))
canvas=Image.new('RGB',(1100,((len(files)+3)//4)*180),'#303030');draw=ImageDraw.Draw(canvas)
for i,p in enumerate(files):
 im=Image.open(p);matches=[x for x in catalog if x['name']==p.stem];rows.append(dict(source=str(p.relative_to(H)),size=list(im.size),matches=matches))
 im=im.convert('RGBA');im.thumbnail((265,145));x=(i%4)*275;y=(i//4)*180;canvas.paste(im,(x,y),im);draw.text((x,y+148),p.stem,fill='white')
canvas.save(W/'historical-artwork-contact.png');(W/'artwork-catalog.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
for x in rows:print(Path(x['source']).stem,x['size'],[(y['id'],y['width'],y['height']) for y in x['matches']])
