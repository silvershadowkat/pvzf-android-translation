"""Apply display dictionary changes; game data and parser metadata stay unchanged."""
import argparse,json,zipfile,shutil
from pathlib import Path
from apply_41_prerelease4 import BUNDLE,META,file_sha,write
from protected_metadata import verify_metadata
from build_metadata_translation import parse_metadata,build_metadata
from compact_metadata_tail import compact_metadata_tail
from apply_41_prerelease9 import replace_guarded
def main():
 p=argparse.ArgumentParser()
 for n in ('base','official','review','work'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--variant',choices=('en','ai'),required=True);a=p.parse_args();a.work.mkdir(parents=True,exist_ok=True)
 r=json.loads(a.review.read_text('utf8'));assert file_sha(a.base)==r['base_'+a.variant+'_sha256'];assert file_sha(a.official)==r['official_sha256']
 assert not r['text_assets'] and not r['fields']
 with zipfile.ZipFile(a.official) as z:original=z.read(META)
 with zipfile.ZipFile(a.base) as z:
  raw=z.read(META);layout,literals=parse_metadata(raw);source=parse_metadata(original)[1];data=[x.raw for x in literals]
  for row in r['metadata']:
   i=row['index'];data[i]=replace_guarded(source[i].text,literals[i].text,row).encode()
  metadata=compact_metadata_tail(build_metadata(raw,layout,data));protection=verify_metadata(original,metadata)
  changed=[i for i,(a,b) in enumerate(zip(literals,parse_metadata(metadata)[1])) if a.raw!=b.raw]
  assert sorted(changed)==sorted(x['index'] for x in r['metadata'])
  (a.work/'metadata.dat').write_bytes(metadata)
  with z.open(BUNDLE) as src,(a.work/'data.unity3d').open('wb') as dst:shutil.copyfileobj(src,dst,1024*1024)
  for n in ('LawnStrings','ZombieStrings','DetailStrings'):(a.work/(n+'.json')).write_bytes(z.read('assets/english-almanac/'+n+'.json'))
  d=json.loads(z.read('assets/english/translations.json'))
 old=set(d['exact']);d['exact'].update(r['runtime_exact']);assert old<=d['exact'].keys()
 for row in r['runtime_regex_updates']:
  matches=[entry for entry in d['regex'] if entry[0]==row['pattern']]
  assert len(matches)==1 and matches[0][1]==row['previous'];matches[0][1]=row['english']
 d.update(pc_commit=r['blooms']['commit'],pc_overlay_commit=r['blooms']['commit']);write(a.work/'translations.json',d)
 write(a.work/'translation-report.json',dict(base_sha256=file_sha(a.base),variant=a.variant,counts=r['counts'],blooms_commit=r['blooms']['commit'],bundle_sha256=file_sha(a.work/'data.unity3d'),metadata_sha256=file_sha(a.work/'metadata.dat'),protected_metadata=protection,metadata_slots=changed,all_unity_objects_byte_identical=True,prior_dictionary_keys_retained=True))
 print(a.variant,'dictionary prepared; game bundle retained byte-for-byte; three guarded display literals updated',flush=True)
if __name__=='__main__':main()
