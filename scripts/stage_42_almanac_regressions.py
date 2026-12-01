"""Stage guarded 4.2 Almanac regressions; never publish or install."""
from pathlib import Path
import argparse,json,hashlib,gc,zipfile,re,copy
import UnityPy
from PIL import Image
from polish_android_ui import make_generator,object_map,hierarchy_for_component
from build_metadata_translation import parse_metadata,build_metadata
from protected_metadata import verify_metadata
from migrate_version_text import same_arguments
ROOT=Path(__file__).resolve().parents[1]
def digest(b):return hashlib.sha256(b).hexdigest()

def file_digest(path):
 with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--source-apk',type=Path,required=True);p.add_argument('--dlls',type=Path,required=True);p.add_argument('--work',type=Path,required=True);a=p.parse_args();a.work.mkdir(exist_ok=True,parents=True)
 review=json.loads((ROOT/'assets/prerelease4-4.2-regression-review.json').read_text('utf8'));e=UnityPy.load(str(a.base));e.typetree_generator=make_generator('2022.3.62f1',a.dlls);obs=object_map(e);before={k:digest(o.get_raw_data()) for k,o in obs.items()};allowed=set()
 for r in review['ui']:
  k=(r['file'],r['id']);o=obs[k];assert o.type.name==r['type'];t=o.read_typetree(check_read=False)
  if r['hierarchy']:assert list(hierarchy_for_component(obs,o))==r['hierarchy']
  assert {v:t[v] for v in r['before']}==r['before'],r['id']
  raw=o.get_raw_data();o.save_typetree(t);assert o.get_raw_data()==raw,('Unsafe round trip',k)
  t.update(r['after']);o.save_typetree(t);allowed.add(k)
 for r in review.get('artwork',[]):
  k=(r['file'],r['id']);o=obs[k];assert o.type.name=='Texture2D';d=o.read();assert d.m_Name==r['name'] and [d.m_Width,d.m_Height]==r['size']
  assert digest(d.image.convert('RGBA').tobytes())==r['source_pixel_sha256'];image=ROOT/r['image'];assert digest(image.read_bytes())==r['image_sha256'];im=Image.open(image).convert('RGBA');assert list(im.size)==r['size']
  fmt=d.m_TextureFormat;mips=d.m_MipCount or 1;d.set_image(im,target_format=fmt,mipmap_count=mips);o.save_typetree(d);assert d.m_TextureFormat==fmt and not d.m_StreamData.path;allowed.add(k)
 catalogs={}
 for o in e.objects:
  if o.type.name!='TextAsset':continue
  name=o.peek_name()
  if name in ('LawnStrings','ZombieStrings','DetailStrings'):catalogs[name]=(o,o.read())
 for asset in sorted({r['asset'] for r in review.get('catalog',[])}):
  o,d=catalogs[asset];tree=json.loads(d.m_Script.lstrip('\ufeff'));original=copy.deepcopy(tree)
  for r in review['catalog']:
   if r['asset']!=asset:continue
   hits=[v for v in tree[r['group']] if v[r['id_field']]==r['id']];assert len(hits)==1;v=hits[0];assert v[r['field']]==r['before'];assert re.findall(r'\d+(?:\.\d+)?',r['before'])==re.findall(r'\d+(?:\.\d+)?',r['after']);assert re.findall(r'</?[^>]+>',r['before'])==re.findall(r'</?[^>]+>',r['after']);v[r['field']]=r['after']
  allowed_rows={(r['group'],r['id_field'],r['id'],r['field']) for r in review['catalog'] if r['asset']==asset}
  restored=copy.deepcopy(tree)
  for group,idfield,ident,field in allowed_rows:
   target=next(v for v in restored[group] if v[idfield]==ident);target[field]=next(v for v in original[group] if v[idfield]==ident)[field]
  assert restored==original
  d.m_Script=json.dumps(tree,ensure_ascii=False,separators=(',',':'));d.save();allowed.add((o.assets_file.name,o.path_id))
 refresh=a.work/'almanac-refresh';refresh.mkdir(exist_ok=True)
 for name in {r['asset'] for r in review.get('catalog',[])}:
  (refresh/(name+'.json')).write_text(catalogs[name][1].m_Script,'utf8')
 target=a.work/'candidate.unity3d';target.write_bytes(e.file.save(packer='lz4'));del e,obs;gc.collect();e=UnityPy.load(str(target));after={(o.assets_file.name,o.path_id):digest(o.get_raw_data()) for o in e.objects};assert before.keys()==after.keys();changed={k for k in before if before[k]!=after[k]};assert changed==allowed
 apk=a.source_apk
 with zipfile.ZipFile(apk) as z:meta=z.read('assets/bin/Data/Managed/Metadata/global-metadata.dat');dictionary=json.loads(z.read('assets/english/translations.json'))
 layout,literals=parse_metadata(meta);raw=[v.raw for v in literals];matches=[]
 for source,target_text in review['metadata_exact'].items():
  assert same_arguments(source,target_text);hits=[i for i,v in enumerate(literals) if v.text==source];assert len(hits)==1,(source,hits);i=hits[0];raw[i]=target_text.encode('utf8');matches.append(dict(index=i,source=source,target=target_text))
 newmeta=build_metadata(meta,layout,raw);assert [v.raw for v in parse_metadata(newmeta)[1]]==raw;protection=verify_metadata(meta,newmeta);(a.work/'metadata.dat').write_bytes(newmeta)
 for source,target_text in review['exact'].items():assert dictionary['exact'].get(source)==review['exact_before'][source];dictionary['exact'][source]=target_text
 (a.work/'translations.json').write_text(json.dumps(dictionary,ensure_ascii=False,separators=(',',':')),'utf8')
 report=dict(objects_checked=len(before),changed_objects=sorted(changed),metadata_display_corrections=matches,protected_metadata=protection,source_apk_sha256=file_digest(apk),dictionary_sha256=digest((a.work/'translations.json').read_bytes()),dictionary_corrections=review['exact'],base_sha256=file_digest(a.base),bundle_sha256=file_digest(a.work/'candidate.unity3d'),published=False,installed=False)
 (a.work/'stage-report.json').write_text(json.dumps(report,indent=2)+'\n','utf8');print(json.dumps({k:v for k,v in report.items() if k not in ('protected_metadata','metadata_display_corrections','dictionary_corrections','changed_objects')}),flush=True)
if __name__=='__main__':main()


