"""Apply the three hash-gated pre3 artwork textures; preserve sprite geometry and every other object."""
import argparse,gc,hashlib,json
from pathlib import Path
import UnityPy
from PIL import Image,ImageChops,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def inventory(e):return {(o.assets_file.name,o.path_id):sha(o.get_raw_data()) for o in e.objects}
def main():
 p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
 area=ROOT/'assets/artwork-4.2-pre3';review=json.loads((area/'review.json').read_text('utf8'));spec={(r['file'],r['path_id']):r for r in review['textures']}
 e=UnityPy.load(str(a.source));before=inventory(e);facts=[]
 for o in e.objects:
  key=(o.assets_file.name,o.path_id)
  if key not in spec:continue
  r=spec[key];assert o.type.name=='Texture2D';d=o.read();assert d.m_Name==r['name'] and [d.m_Width,d.m_Height]==r['size']
  old=d.image.convert('RGBA');assert sha(old.tobytes())==r['source_pixels'];f=area/r['image'];assert sha(f.read_bytes())==r['image_sha256'];im=Image.open(f).convert('RGBA')
  assert im.size==old.size and im.getchannel('A').tobytes()==old.getchannel('A').tobytes()
  mask=Image.new('L',im.size);draw=ImageDraw.Draw(mask)
  for x,y,w,h in r['patch_rectangles']:draw.rectangle((x,y,x+w-1,y+h-1),fill=255)
  diff=ImageChops.difference(old,im).convert('RGB');diff.paste((0,0,0),(0,0),mask);assert diff.getbbox() is None,'pixels outside approved label regions changed'
  fmt=d.m_TextureFormat;mips=d.m_MipCount or 1;d.set_image(im,target_format=fmt,mipmap_count=mips);o.save_typetree(d)
  assert d.m_TextureFormat==fmt and not d.m_StreamData.path
  facts.append(dict(file=key[0],path_id=key[1],format=fmt,mips=mips,size=r['size'],alpha_preserved=True,outside_label_pixels_preserved=True))
 assert len(facts)==3;a.output.write_bytes(e.file.save(packer='lz4'));del e;gc.collect()
 e=UnityPy.load(str(a.output));after=inventory(e);assert before.keys()==after.keys();changed=sorted(k for k in before if before[k]!=after[k]);assert changed==sorted(spec),changed
 for o in e.objects:
  if (o.assets_file.name,o.path_id) in spec:
   d=o.read();assert d.image.size==tuple(spec[(o.assets_file.name,o.path_id)]['size']);assert not d.m_StreamData.path
 report=dict(source_sha256=sha(a.source.read_bytes()),output_sha256=sha(a.output.read_bytes()),objects_checked=len(before),changed_objects=changed,textures=facts,sprite_geometry_unchanged=True,all_other_objects_identical=True)
 a.report.write_text(json.dumps(report,indent=2)+'\n','utf8');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
