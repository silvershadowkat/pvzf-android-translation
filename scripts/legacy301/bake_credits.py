import os
"""Import generated English credits without resampling its pixels."""
from pathlib import Path
import sys,json,hashlib,gc
from PIL import Image
import UnityPy
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'scripts'))
from apply_pc_texture_translations import expand_sprite_to_full_rect,mean_pixel_error
path=W/'build/data.unity3d';report=json.loads((W/'build/bundle-audit.json').read_text(encoding='utf8'));e=UnityPy.load(str(path));image=Image.open(R/'assets/artwork-3.0.1/thanks-english.png').convert('RGBA')
textures=[o for o in e.objects if o.type.name=='Texture2D' and o.read().m_Name=='thanks'];sprites=[o for o in e.objects if o.type.name=='Sprite' and o.read().m_Name=='thanks'];assert len(textures)==1 and len(sprites)==1
o=textures[0];t=o.read();oldwidth=t.m_Width;s=sprites[0];sprite=s.read();assert sprite.m_RD.texture.path_id==o.path_id
# The model returns a larger, almost identical aspect ratio. Keep all generated
# pixels and adjust the Unity import geometry, preserving original screen width.
sprite.m_PixelsToUnits*=image.width/oldwidth;sprite.m_Rect.width=image.width;sprite.m_Rect.height=image.height
expand_sprite_to_full_rect(sprite,*image.size);s.save_typetree(sprite);t.image=image;o.save_typetree(t)
allowed={(x.assets_file.name,x.path_id) for x in [o,s]};before={(x.assets_file.name,x.path_id):hashlib.sha256(x.get_raw_data()).hexdigest() for x in e.objects}
temporary=path.with_name('credits-stage.unity3d');temporary.write_bytes(e.file.save(packer='lz4'));del e,textures,sprites,o,t,s,sprite;gc.collect()
c=UnityPy.load(str(temporary));assert len(c.objects)==len(before)
for x in c.objects:
 key=(x.assets_file.name,x.path_id)
 if key not in allowed:assert hashlib.sha256(x.get_raw_data()).hexdigest()==before[key],key
 if x.type.name=='Texture2D' and x.read().m_Name=='thanks':assert mean_pixel_error(image,x.read().image)<10
del c;gc.collect();temporary.replace(path)
for file,id in allowed:
 if not any(x['file']==file and x['id']==id for x in report['changes']):report['changes'].append(dict(file=file,id=id,kind='English credits geometry'))
report['changed_objects']=len({(x['file'],x['id']) for x in report['changes']});report['bundle_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();report['credits']=dict(source='assets/artwork-3.0.1/thanks-english.png',pixels=list(image.size),original_screen_width_preserved=True)
(W/'build/bundle-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print('English credits imported and unrelated objects verified',flush=True)
