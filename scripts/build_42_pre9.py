"""Build artwork-only pre9 over hash-pinned matching pre8 editions. Never publish or install."""
from pathlib import Path
import sys,subprocess,json,zipfile,hashlib,copy,os
ROOT=Path(__file__).resolve().parents[1];W=Path(sys.argv[1]).resolve();R=Path('C:/Users/plim/Documents/Codex/Projects/Plants-Vs-Zombies-Fusion/source/pvzf-android-translation');P=R.parents[1];sys.path.insert(0,str(ROOT/'scripts'));from build_performance_candidate import manifest;from package_apk_payload import copy_entry,is_old_signature
SDK=Path('C:/Users/plim/AppData/Local/Android/Sdk');JDK=Path('C:/Program Files/Android/Android Studio/jbr');BT=SDK/'build-tools/35.0.0';PY=R/'.venv/Scripts/python.exe';OUT=P/'releases/4.2-English/prerelease9';OUT.mkdir(exist_ok=True)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(name,args,timeout=180,env=None):
 with (W/(name+'.log')).open('w') as f:r=subprocess.run(list(map(str,args)),stdout=f,stderr=subprocess.STDOUT,timeout=timeout,env=env)
 assert r.returncode==0,name;print(name+' passed',flush=True)
for edition,code in [('EN',4200117),('ENAI',4200118)]:
 ai=edition=='ENAI';tag='ai' if ai else 'en';name='PvZ-Fusion-4.2-English-prerelease9'+('-AI' if ai else '')+'.apk';base=P/'releases/4.2-English/prerelease8'/name.replace('prerelease9','prerelease8');assert sha(base)==('e6ccc48024e2490da3a1998ac226e2ea3e5f4c8746da36ebb09dca53484e8eed' if ai else '1235adb07a40036551ce85251a3ced8599561d3ccf2e0baeae7a6bcc3a83ae60')
 bundle=W/(tag+'.unity3d')
 if not bundle.exists():
  with zipfile.ZipFile(base) as z:(W/(tag+'-base.unity3d')).write_bytes(z.read('assets/bin/Data/data.unity3d'))
  run(tag+'-artwork',[PY,'-X','utf8',R/'scripts/apply_42_pre9_artwork.py','--source',W/(tag+'-base.unity3d'),'--output',bundle,'--report',W/(tag+'-art.json')],240)
 artwork=json.loads((W/(tag+'-art.json')).read_text('utf8'));assert sha(bundle)==artwork['output_sha256'];assert artwork['all_other_objects_identical'] and artwork['atlas_neighbors_preserved']==18
 with zipfile.ZipFile(base) as z:assert hashlib.sha256(z.read('assets/bin/Data/data.unity3d')).hexdigest()==artwork['source_sha256']
 unsigned=W/(tag+'-unsigned.apk')
 with zipfile.ZipFile(base) as z,zipfile.ZipFile(unsigned,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as out:
  for info in z.infolist():
   if is_old_signature(info.filename):continue
   if info.filename=='AndroidManifest.xml':out.writestr(copy.copy(info),manifest(z.read(info.filename),'com.LanPiaoPiao.PlantsVsZombies'+edition,code,'4.2-English-pre9'+('-ENAI' if ai else '')))
   elif info.filename=='assets/bin/Data/data.unity3d':out.write(bundle,info.filename,compress_type=info.compress_type)
   else:copy_entry(z,out,info)
 aligned=W/(tag+'-aligned.apk');run(tag+'-align',[BT/'zipalign.exe','-f','-P','16','4',unsigned,aligned])
 secret=Path('C:/Users/plim/Documents/Codex/Secrets/Plants-Vs-Zombies-Fusion');props={}
 for line in (secret/'signing.properties').read_text('utf-8-sig').splitlines():
  if '=' in line and not line.startswith('#'):k,v=line.split('=',1);props[k.strip()]=v.strip()
 env=os.environ.copy();env['PVZF_STORE_PASS']=props['storepass'];env['PVZF_KEY_PASS']=props['keypass'];signer=[JDK/'bin/java.exe','-XX:ActiveProcessorCount=2','-Xmx512m','-jar',BT/'lib/apksigner.jar'];final=OUT/name
 run(tag+'-sign',signer+['sign','--ks',secret/'PvZ-Fusion-English-Release.jks','--ks-key-alias',props['alias'],'--ks-pass','env:PVZF_STORE_PASS','--key-pass','env:PVZF_KEY_PASS','--v1-signing-enabled','true','--v2-signing-enabled','true','--v3-signing-enabled','true','--v4-signing-enabled','false','--out',final,aligned],180,env);del props,env
 run(tag+'-signature',signer+['verify','--verbose','--print-certs',final]);assert '1f2552cc7dbfbbbee21d2ea7e77edf371a377902cdcb78ba4f3104e387cd7bc6' in (W/(tag+'-signature.log')).read_text()
 run(tag+'-alignment',[BT/'zipalign.exe','-c','-P','16','4',final]);run(tag+'-manifest',[BT/'aapt2.exe','dump','badging',final])
 changed=[]
 with zipfile.ZipFile(base) as b,zipfile.ZipFile(final) as z:
  names={n for n in b.namelist() if not is_old_signature(n)};assert names=={n for n in z.namelist() if not is_old_signature(n)};assert len(z.namelist())==len(set(z.namelist()))
  for n in names:
   assert b.getinfo(n).compress_type==z.getinfo(n).compress_type
   with b.open(n) as f:h1=hashlib.file_digest(f,'sha256').hexdigest()
   with z.open(n) as f:h2=hashlib.file_digest(f,'sha256').hexdigest()
   if h1!=h2:changed.append(n)
 assert set(changed)=={'AndroidManifest.xml','assets/bin/Data/data.unity3d'},changed
 report=dict(certificate_sha256='1f2552cc7dbfbbbee21d2ea7e77edf371a377902cdcb78ba4f3104e387cd7bc6',file=name,apk=str(final),sha256=sha(final),bytes=final.stat().st_size,base_sha256=sha(base),version_code=code,package='com.LanPiaoPiao.PlantsVsZombies'+edition,changed_entries=sorted(changed),all_other_entries_identical=True,compression_preserved=True)
 (W/(tag+'-build.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
