"""Apply reviewed I, Zombie display fields only over a pinned pre9 APK."""
import argparse,copy,gc,hashlib,json,re,zipfile
from pathlib import Path
import UnityPy
ROOT=Path(__file__).resolve().parents[1]
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--edition',choices=['EN','ENAI'],required=True)
 for n in ('base','official-bundle','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();review=json.loads((ROOT/'assets/prerelease10-4.2-iz-review.json').read_text('utf8'));assert sha(a.base)==review['base_edition_sha256'][a.edition];a.output.mkdir(parents=True,exist_ok=True)
 records={x['name']:x for x in review['records']};assert len(records)==92
 e=UnityPy.load(str(a.official_bundle));sources={}
 for o in e.objects:
  if o.type.name=='TextAsset' and o.peek_name() in records:
   t=o.read();sources[t.m_Name]=json.loads(t.m_Script.lstrip('\ufeff'))
 assert set(sources)==set(records)
 for name,row in records.items():assert sources[name]['tips']==row['source'],name
 del e;gc.collect()
 with zipfile.ZipFile(a.base) as z:
  (a.output/'input.unity3d').write_bytes(z.read('assets/bin/Data/data.unity3d'));d=json.loads(z.read('assets/english/translations.json'))
 for row in records.values():d['exact'][row['source']]=row['after']
 for row in reversed(review['footers']):
  assert not any(x[0]==row['pattern'] for x in d['regex']);d['regex'].insert(0,[row['pattern'],row['target']])
 (a.output/'translations.json').write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),'utf8')
 e=UnityPy.load(str(a.output/'input.unity3d'));before={(o.assets_file.name,o.path_id):hashlib.sha256(o.get_raw_data()).hexdigest() for o in e.objects};allowed=set();found=set()
 for o in e.objects:
  if o.type.name!='TextAsset' or o.peek_name() not in records:continue
  t=o.read();row=records[t.m_Name];j=json.loads(t.m_Script.lstrip('\ufeff'));assert o.path_id==row['id'] and j['tips']==row['before'];original=copy.deepcopy(j);j['tips']=row['after'];restored=copy.deepcopy(j);restored['tips']=row['before'];assert restored==original
  # Same-stage gameplay identity, source fields and all non-display values stay intact.
  t.m_Script=json.dumps(j,ensure_ascii=False,separators=(',',':'));t.save();allowed.add((o.assets_file.name,o.path_id));found.add(t.m_Name)
 assert found==set(records);out=a.output/'candidate.unity3d';out.write_bytes(e.file.save(packer='lz4'));del e;gc.collect()
 e=UnityPy.load(str(out));after={(o.assets_file.name,o.path_id):hashlib.sha256(o.get_raw_data()).hexdigest() for o in e.objects};assert before.keys()==after.keys();assert {k for k in before if before[k]!=after[k]}==allowed
 for o in e.objects:
  if o.type.name=='TextAsset' and o.peek_name() in records:
   t=o.read();assert json.loads(t.m_Script)['tips']==records[t.m_Name]['after']
 report=dict(edition=a.edition,base_sha256=sha(a.base),dictionary_sha256=sha(a.output/'translations.json'),blooms_commit=review['blooms_commit'],candidate_bundle_sha256=sha(out),objects_checked=len(before),changed_objects=sorted(allowed),stages_reviewed=92,only_tips_fields_changed=True,internal_names_and_gameplay_preserved=True,footer_patterns=len(review['footers']))
 (a.output/'stage-report.json').write_text(json.dumps(report,indent=2)+'\n','utf8');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
