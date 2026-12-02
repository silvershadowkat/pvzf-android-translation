import os
"""Import reviewed 3.0.1 English pixel edits, keeping original atlas packing."""
from pathlib import Path
import sys,json,hashlib,gc,copy
import UnityPy
from PIL import Image
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'scripts'))
from apply_pc_texture_translations import expand_sprite_to_full_rect,mean_pixel_error
art=R/'assets/artwork-3.0.1/reviewed';manifest=json.loads((art/'manifest.json').read_text(encoding='utf8'));ids={r['id'] for r in manifest};whole={r['id'] for r in manifest if r['whole']}|{1434};path=W/'build/data.unity3d';e=UnityPy.load(str(path));before={(o.assets_file.name,o.path_id):hashlib.sha256(o.get_raw_data()).hexdigest() for o in e.objects};allowed=set();review=[]
for o in e.objects:
 if o.assets_file.name!='resources.assets':continue
 if o.type.name=='Texture2D' and o.path_id in ids:
  a=o.read();im=Image.open(art/(str(o.path_id)+'.png')).convert('RGBA');assert im.size==(a.m_Width,a.m_Height)
  a.set_image(im,mipmap_count=a.m_MipCount or 1);o.save_typetree(a);allowed.add((o.assets_file.name,o.path_id));review.append(dict(file=o.assets_file.name,id=o.path_id,kind='Reviewed English artwork',name=a.m_Name,png_sha256=hashlib.sha256((art/(str(o.path_id)+'.png')).read_bytes()).hexdigest()))
 elif o.type.name=='Sprite':
  a=o.read();texture=a.m_RD.texture.path_id
  if texture not in whole and not (texture==183 and a.m_Name in ['1','2','3','4']):continue
  # The same Sprite quad helper used by English particles, with the original
  # packed texture coordinates restored. This retains PPU, pivot and placement.
  keep={k:copy.deepcopy(getattr(a.m_RD,k)) for k in ['textureRect','textureRectOffset','uvTransform']}
  expand_sprite_to_full_rect(a,round(a.m_Rect.width),round(a.m_Rect.height))
  for k,v in keep.items():setattr(a.m_RD,k,v)
  o.save_typetree(a);allowed.add((o.assets_file.name,o.path_id));review.append(dict(file=o.assets_file.name,id=o.path_id,kind='English sprite mesh',name=a.m_Name,texture=texture))
temporary=path.with_name('reviewed-art-stage.unity3d');temporary.write_bytes(e.file.save(packer='lz4'));del e;gc.collect();e=UnityPy.load(str(temporary));assert len(e.objects)==len(before);checked=0
for o in e.objects:
 key=(o.assets_file.name,o.path_id)
 if key not in allowed:assert hashlib.sha256(o.get_raw_data()).hexdigest()==before[key],key
 if o.type.name=='Texture2D' and o.path_id in ids and o.assets_file.name=='resources.assets':
  error=mean_pixel_error(Image.open(art/(str(o.path_id)+'.png')),o.read().image);assert error<10,(o.path_id,error);checked+=1
assert checked==len(ids);del e;gc.collect();temporary.replace(path);p=W/'build/bundle-audit.json';report=json.loads(p.read_text(encoding='utf8'));known={(r['file'],r['id']) for r in report['changes']};report['changes'].extend(r for r in review if (r['file'],r['id']) not in known);report['reviewed_artwork']=review;report['bundle_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();p.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print('Imported',checked,'English textures; reviewed meshes:',len(allowed)-checked)
