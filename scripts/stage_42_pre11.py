"""Stage reviewed pre11 translation changes; legacy-mode integration is a separate gate."""
from pathlib import Path
import argparse,json,copy,gc,hashlib,re,sys,zipfile
import UnityPy
r=Path(__file__).resolve().parents[1];sys.path.insert(0,str(r/'scripts'))
from stage_42_odyssey_rework import stage_metadata
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--edition',choices=['EN','ENAI'],required=True)
for name in ('base','official-apk','output'):p.add_argument('--'+name,type=Path,required=True)
args=p.parse_args();w=args.output;w.mkdir(parents=True,exist_ok=True);a=w
review=json.loads((r/'assets/prerelease11-4.2-display-review.json').read_text('utf8'));base=args.base
sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
assert sha(base)==review['base_edition_sha256'][args.edition]
with zipfile.ZipFile(base) as z,zipfile.ZipFile(args.official_apk) as source:
 meta='assets/bin/Data/Managed/Metadata/global-metadata.dat';metadata=stage_metadata(source.read(meta),z.read(meta),review['metadata']);(a/'metadata.dat').write_bytes(metadata)
 d=json.loads(z.read('assets/english/translations.json'));d['exact'].update(review['exact']);d['pc_commit']=d['pc_overlay_commit']=review['blooms_commit']
 d['regex']=review.get('regex',[])+d['regex']
 # A complete, scoped display sentence only; never partial identifier replacement.
 pattern=r'^([^\r\n]{1,128})速度转伤害的比例提高75%$';d['regex']=[x for x in d['regex'] if x[0]!=pattern];d['regex'].insert(0,[pattern,'{0} speed-to-damage conversion ratio increases by 75%'])
 for row in review['catalog']:d['exact'][row['source']]=row['after']
 (a/'translations.json').write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),'utf8')
 tree=json.loads(z.read('assets/english-almanac/LawnStrings.json'));before=copy.deepcopy(tree)
 for row in review['catalog']:
  hit=next(x for x in tree['plants'] if x['seedType']==row['id']);assert hit[row['field']]==row['before'];hit[row['field']]=row['after']
 restored=copy.deepcopy(tree)
 for row in review['catalog']:next(x for x in restored['plants'] if x['seedType']==row['id'])[row['field']]=row['before']
 assert restored==before
 (a/'LawnStrings.json').write_text(json.dumps(tree,ensure_ascii=False,separators=(',',':')),'utf8')
with zipfile.ZipFile(base) as z:(w/'input.unity3d').write_bytes(z.read('assets/bin/Data/data.unity3d'))
env=UnityPy.load(str(w/'input.unity3d'));before={(o.assets_file.name,o.path_id):hashlib.sha256(o.get_raw_data()).hexdigest() for o in env.objects};changed=[]
for o in env.objects:
 if o.type.name=='TextAsset' and o.peek_name()=='LawnStrings':
  v=o.read();assert json.loads(v.m_Script.lstrip('\ufeff'))==restored;v.m_Script=json.dumps(tree,ensure_ascii=False,separators=(',',':'));v.save();changed.append((o.assets_file.name,o.path_id))
assert len(changed)==1;(a/'candidate.unity3d').write_bytes(env.file.save(packer='lz4'));del env,o;gc.collect();env=UnityPy.load(str(a/'candidate.unity3d'));after={(o.assets_file.name,o.path_id):hashlib.sha256(o.get_raw_data()).hexdigest() for o in env.objects};assert before.keys()==after.keys() and {k for k in before if before[k]!=after[k]}==set(changed)
report=dict(edition=args.edition,base_sha256=sha(base),metadata_sha256=sha(a/'metadata.dat'),dictionary_sha256=sha(a/'translations.json'),candidate_bundle_sha256=sha(a/'candidate.unity3d'),blooms_commit=review['blooms_commit'],objects_checked=len(before),changed_objects=changed,catalog_fields=len(review['catalog']),metadata_fields=len(review['metadata']),only_display_fields_changed=True,legacy_integration_complete=False)
(a/'stage-report.json').write_text(json.dumps(report,indent=2),'utf8');print(json.dumps(report),flush=True)
