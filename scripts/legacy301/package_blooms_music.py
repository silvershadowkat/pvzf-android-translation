"""Build the music-only 3.0.1 pre2 update over immutable English pre1."""
from pathlib import Path
import sys,os,copy,json,zipfile,hashlib,subprocess
import argparse
ap=argparse.ArgumentParser(description=__doc__)
for name in ['base','work','sdk','jdk','secret']:ap.add_argument('--'+name,type=Path,required=True)
args=ap.parse_args()
R=Path(__file__).resolve().parents[2];W=args.work.resolve();sys.path.insert(0,str(R/'scripts'))
from build_performance_candidate import manifest
from package_apk_payload import is_old_signature,copy_entry
SDK=args.sdk;BT=SDK/'build-tools/35.0.0';JDK=args.jdk;S=args.secret
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
base=args.base;assert sha(base)=='79afb481a1b474859483bb72d47bad10c079124dfe90afb42840dfaa9ce47c56';music=json.loads((W/'music-report.json').read_text());assert sha(W/'music.unity3d')==music['bundle_sha256'] and sha(W/'resources.resource')==music['resource_sha256']
with zipfile.ZipFile(base) as z:notice=z.read('assets/english/NOTICE.txt').decode('utf8')
notice+='\n\nBlooms 3.0.1 Android v2 custom music, commit dd998bbd5ed82323afdbc2144aeed4d27f3e68d9.\n'+(W/'inputs/Credits.txt').read_text(encoding='utf8')+'\n'
replacements={'assets/bin/Data/data.unity3d':W/'music.unity3d','assets/bin/Data/resources.resource':W/'resources.resource'}
memory={'assets/english/NOTICE.txt':notice.encode()}
with zipfile.ZipFile(base) as z:memory['AndroidManifest.xml']=manifest(z.read('AndroidManifest.xml'),'com.LanPiaoPiao.PlantsVsZombies30',3010002,'3.0.1-30-pre2')
unsigned=W/'unsigned.apk';aligned=W/'aligned.apk';output=W/'PvZ-Fusion-3.0.1-30-prerelease2.apk'
with zipfile.ZipFile(base) as z,zipfile.ZipFile(unsigned,'w',allowZip64=False) as out:
 for i in z.infolist():
  if is_old_signature(i.filename):continue
  if i.filename in replacements or i.filename in memory:
   data=replacements[i.filename].read_bytes() if i.filename in replacements else memory[i.filename];out.writestr(copy.copy(i),data)
  else:copy_entry(z,out,i)
def run(name,args,env=None):
 with (W/'logs'/(name+'.log')).open('w',encoding='utf8') as f:p=subprocess.run(list(map(str,args)),stdout=f,stderr=subprocess.STDOUT,env=env,timeout=180)
 assert p.returncode==0,name;print(name,'passed',flush=True)
run('zipalign',[BT/'zipalign.exe','-f','-P','16','4',unsigned,aligned])
props={}
for line in (S/'signing.properties').read_text(encoding='utf-8-sig').splitlines():
 if '=' in line and not line.startswith('#'):k,v=line.split('=',1);props[k.strip()]=v.strip()
env=os.environ.copy();env['PVZF_STORE_PASS']=props['storepass'];env['PVZF_KEY_PASS']=props['keypass'];signer=[JDK/'bin/java.exe','-XX:ActiveProcessorCount=2','-Xmx512m','-jar',BT/'lib/apksigner.jar']
run('sign',signer+['sign','--ks',S/'PvZ-Fusion-English-Release.jks','--ks-key-alias',props['alias'],'--ks-pass','env:PVZF_STORE_PASS','--key-pass','env:PVZF_KEY_PASS','--v1-signing-enabled','true','--v2-signing-enabled','true','--v3-signing-enabled','true','--v4-signing-enabled','false','--out',output,aligned],env)
del props,env
run('signature',signer+['verify','--verbose','--print-certs',output]);assert '1f2552cc7dbfbbbee21d2ea7e77edf371a377902cdcb78ba4f3104e387cd7bc6' in (W/'logs/signature.log').read_text()
run('alignment',[BT/'zipalign.exe','-c','-P','16','4',output]);run('manifest',[BT/'aapt2.exe','dump','badging',output]);text=(W/'logs/manifest.log').read_text();assert "versionCode='3010002'" in text and "name='com.LanPiaoPiao.PlantsVsZombies30'" in text and "application-label:'PlantsVsZombiesRH'" in text
changed=[]
with zipfile.ZipFile(base) as z,zipfile.ZipFile(output) as final:
 assert final.testzip() is None;assert len(final.namelist())==len(set(final.namelist()));assert {i for i in z.namelist() if not is_old_signature(i)}=={i for i in final.namelist() if not is_old_signature(i)}
 for i in z.infolist():
  if is_old_signature(i.filename):continue
  assert i.compress_type==final.getinfo(i.filename).compress_type
  if z.read(i)!=final.read(i.filename):changed.append(i.filename)
 assert set(changed)==set(replacements)|set(memory)
report=dict(apk=output.name,sha256=sha(output),bytes=output.stat().st_size,base_sha256=sha(base),package='com.LanPiaoPiao.PlantsVsZombies30',version_code=3010002,version_name='3.0.1-30-pre2',display_name='PlantsVsZombiesRH',changed_zip_entries=changed,all_code_dex_native_metadata_translations_unchanged=True,sound_effect_payloads_preserved=True,music_tracks=music['included'],new_runtime_hooks=0,signature_schemes=['v1','v2','v3'],zip_and_16kb_alignment_pass=True)
(W/'BUILD.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2),flush=True)
