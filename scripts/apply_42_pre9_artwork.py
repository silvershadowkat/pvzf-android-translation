"""Restore the reviewed English Cherry Bomb lettering in both standalone and atlas paths."""
import argparse,gc,hashlib,json
from pathlib import Path
import UnityPy
from PIL import Image,ImageChops
from apply_pc_texture_translations import expand_sprite_to_full_rect,mean_pixel_error
ROOT=Path(__file__).resolve().parents[1]
EXPECTED={2736:'72816c77c7da17a9c62858cd12c22fabdadb692b22d8cb2d13fd134b6bcd4d29',2837:'d59c35a051b66d6b9d2accf5c543915ecdb776a78a1da047ee21abbf5fdf12b8',4391:'d7bfea731026cf53c9e7aa24ca85d7973165358d479f2c7d2caaebc900b4eb29',18075:'cb9649c69117e5577835118817ee7cdaef08cc71ee86365d3f423425b27a238e'}
def sha(b):return hashlib.sha256(b).hexdigest()
def inventory(e):return {(o.assets_file.name,o.path_id):sha(o.get_raw_data()) for o in e.objects}
def patch_atlas(d,english):
 assert (d.m_Width,d.m_Height,d.m_TextureFormat,d.m_MipCount)==(512,256,50,1)
 old=d.image.convert('RGBA');raw=bytes(d.get_image_data());assert len(raw)==86*43*16
 desired=old.copy();desired.paste(english,(0,56));d.set_image(desired,target_format=50,mipmap_count=1)
 encoded=bytes(d.image_data);assert len(encoded)==len(raw)
 # ASTC 6x6 blocks, bottom-up in Unity. Only the 200x200 effect plus its
 # four-pixel packing gutter may be re-encoded. Every other block is retained.
 merged=bytearray(raw)
 for y in range(34):
  start=y*86*16;merged[start:start+34*16]=encoded[start:start+34*16]
 d.image_data=bytes(merged)
 after=d.image.convert('RGBA');diff=ImageChops.difference(old,after)
 diff.paste((0,0,0,0),(0,52,204,256));assert diff.getbbox(alpha_only=False) is None
 assert mean_pixel_error(english,after.crop((0,56,200,256)))<2
 return old

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('source','output','report'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();im=Image.open(ROOT/'assets/artwork-4.2-pre9/ExplosionPowie.png').convert('RGBA')
 assert im.size==(200,200) and sha(im.tobytes())=='1d953f67e952eae1fe8364867c3f5d4fcd5d777025b9c9eca02707a7eb15e7b6'
 e=UnityPy.load(str(a.source));before=inventory(e);objects={o.path_id:o for o in e.objects if o.assets_file.name=='resources.assets'}
 for ident,h in EXPECTED.items():assert before[('resources.assets',ident)]==h,ident
 atlas=objects[210100].read();sprite=objects[17977].read();assert atlas.m_Name=='CherryBombAtlas' and sprite.m_SpriteAtlas.m_PathID==210100
 entries=[v for k,v in atlas.m_RenderDataMap if k==sprite.m_RenderDataKey];assert len(entries)==1
 entry=entries[0];assert entry.texture.m_PathID==4391 and (entry.textureRect.x,entry.textureRect.y,entry.textureRect.width,entry.textureRect.height)==(0,0,200,200)
 # Retain every neighboring atlas sprite exactly, including decoded pixels.
 neighbors=[]
 for k,v in atlas.m_RenderDataMap:
  if k!=sprite.m_RenderDataKey:
   r=v.textureRect;box=(int(r.x),256-int(r.y+r.height),int(r.x+r.width),256-int(r.y));neighbors.append(box)
 old_atlas=None
 for ident in (2736,2837):
  o=objects[ident];d=o.read();assert d.m_Name=='ExplosionPowie' and (d.m_Width,d.m_Height)==(200,200)
  fmt=d.m_TextureFormat;d.set_image(im,target_format=fmt,mipmap_count=1);assert d.m_TextureFormat==fmt;o.save_typetree(d)
 o=objects[4391];d=o.read();old_atlas=patch_atlas(d,im);o.save_typetree(d)
 o=objects[18075];d=o.read();assert d.m_RD.texture.m_PathID==2837 and d.m_RD.m_VertexData.m_VertexCount==13
 expand_sprite_to_full_rect(d,200,200);o.save_typetree(d)
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_bytes(e.file.save(packer='lz4'));del objects,e;gc.collect()
 e=UnityPy.load(str(a.output));after=inventory(e);changed=sorted(k for k in before if before[k]!=after[k]);assert before.keys()==after.keys();assert changed==[('resources.assets',i) for i in sorted(EXPECTED)]
 objects={o.path_id:o for o in e.objects if o.assets_file.name=='resources.assets'};facts=[]
 for ident in (2736,2837):
  d=objects[ident].read();assert not d.m_StreamData.path;err=mean_pixel_error(im,d.image);assert err<2
  facts.append(dict(id=ident,format=d.m_TextureFormat,mean_pixel_error=err));d.image.save(a.report.parent/(str(ident)+'-after.png'))
 atlas_im=objects[4391].read().image.convert('RGBA')
 for box in neighbors:assert atlas_im.crop(box).tobytes()==old_atlas.crop(box).tobytes()
 for ident in (17977,18075):
  d=objects[ident].read();assert d.m_RD.m_VertexData.m_VertexCount==4
  rendered=d.image.convert('RGBA');assert rendered.size==(200,200) and mean_pixel_error(im,rendered)<2;rendered.save(a.report.parent/(str(ident)+'-sprite-after.png'))
 report=dict(source_sha256=sha(a.source.read_bytes()),output_sha256=sha(a.output.read_bytes()),objects_checked=len(before),changed_objects=changed,textures=facts,atlas_neighbors_preserved=len(neighbors),atlas_map_and_sprite_pointers_unchanged=True,all_other_objects_identical=True,english_source='4.1 EN pre10 reviewed POWIE!! artwork',runtime_overhead_added=False)
 a.report.write_text(json.dumps(report,indent=2)+'\n','utf8');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
