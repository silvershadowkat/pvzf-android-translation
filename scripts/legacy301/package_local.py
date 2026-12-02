import os
"""Package and audit a local 3.0.1 candidate; no device or publishing actions."""
from pathlib import Path
import sys,copy,json,hashlib,zipfile,subprocess,os,struct
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();P=Path(__file__).resolve().parents[4];R=Path(__file__).resolve().parents[2];SDK=Path(os.environ.get('ANDROID_HOME',Path.home()/'AppData/Local/Android/Sdk'));JDK=Path(os.environ.get('PVZF301_JAVA_HOME','C:/Program Files/Android/Android Studio/jbr'));S=Path(os.environ.get('PVZF301_SECRETS',str(P.parents[1]/'Secrets/Plants-Vs-Zombies-Fusion')))
sys.path.insert(0,str(R/'scripts'))
import runtime_apk
from package_apk_payload import copy_entry,is_old_signature
runtime_apk.NEW='com.LanPiaoPiao.PlantsVsZombies30'
source=P/'artifacts/original-chinese/OtherVersion_3.0.1.apk';build=W/'build';bt=SDK/'build-tools/35.0.0';logs=build/'logs';logs.mkdir(exist_ok=True)
diagnostics=[]
for abi in ['arm64-v8a','armeabi-v7a']:
 cache=(build/('native-'+abi)/'CMakeCache.txt').read_text(encoding='utf8')
 diagnostics.append('PVZF301_DIAGNOSTICS:BOOL=ON' in cache)
assert len(set(diagnostics))==1,'ABI diagnostic configuration differs'
diagnostic=diagnostics[0]
assert not diagnostic or '--diagnostics' in sys.argv,'Diagnostic native payload requires an explicit local diagnostic package'
output=build/('PvZ-Fusion-3.0.1-30-diagnostic.apk' if diagnostic else 'PvZ-Fusion-3.0.1-30-prerelease1-local.apk')
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert sha(source)=='346ba354488f0c12dc73b066813b4a237a62c149c7d80de9e1ee7308366ed428'
runtime_build=json.loads((build/'runtime-build.json').read_text(encoding='utf8'))
current_sources={str(p.relative_to(R)):sha(p) for p in sorted((R/'runtime301').rglob('*')) if p.is_file()}
assert runtime_build['source_sha256']==current_sources,'Runtime must be rebuilt after source changes'
assert runtime_build['diagnostics']==('--diagnostics' in sys.argv),'Diagnostic mode differs from compiled runtime'
assert runtime_build['dex_sha256']==sha(build/'dex/classes.dex')
for abi,digest in runtime_build['native_sha256'].items():assert sha(build/('native-'+abi)/'libpvzfenglish-stripped.so')==digest
if '--diagnostics' not in sys.argv:
 object_audit=json.loads((W/'final-bundle-audit.json').read_text(encoding='utf8'));assert object_audit['bundle_sha256']==sha(build/'data.unity3d')
 census=json.loads((W/'display-census.json').read_text(encoding='utf8'));assert census['dictionary_sha256']==sha(W/'translations.json') and census['remaining_ui_fields']==0
 java_sources=[R/'runtime301/java/com/silvershadow/pvzf'/(name+'.java') for name in ['EnglishActivity','EnglishApplication','BoundedTextCache','RegexPrefix']]+[R/'runtime301/tests/PayloadTranslationTest.java']
 assert hashlib.sha256(b''.join(p.read_bytes() for p in java_sources)).hexdigest()==census['java_source_sha256'],'Run the display census after translator changes'
def run(name,args,timeout=120,env=None):
 with (logs/(name+'.log')).open('w',encoding='utf8') as f:p=subprocess.run([str(x) for x in args],stdout=f,stderr=subprocess.STDOUT,timeout=timeout,env=env)
 if p.returncode:raise RuntimeError(name+' failed; see '+str(logs/(name+'.log')))
 print(name+' passed',flush=True)
def manifest(data):
 data=runtime_apk.manifest(data,3010001,'3.0.1-30-pre1');parts=list(runtime_apk.chunks(data));out=bytearray(data[:8])
 for _,kind,_,chunk in parts:
  if kind==1:
   pool=runtime_apk.Pool(chunk);assert pool.strings.count('PvZ Fusion English')==1;pool.strings[pool.strings.index('PvZ Fusion English')]='PlantsVsZombiesRH';chunk=pool.encode()
  out+=chunk
 struct.pack_into('<I',out,4,len(out));return bytes(out)
replacements={'assets/bin/Data/data.unity3d':build/'data.unity3d','classes2.dex':build/'dex/classes.dex','assets/english/translations.json':W/'translations.json'}
for abi in ['arm64-v8a','armeabi-v7a']:replacements['lib/'+abi+'/libpvzfenglish.so']=build/('native-'+abi)/'libpvzfenglish-stripped.so'
notice=build/'NOTICE.txt';notice.write_text('PvZ Fusion 3.0.1 English translation\nHistorical Blooms translation: Teyliu/PVZF-Translation, commit dd998bbd5ed82323afdbc2144aeed4d27f3e68d9\nhttps://github.com/Teyliu/PVZF-Translation\n\n'+(W/'blooms301/LICENSE').read_text(encoding='utf8')+'\n\nDobby: https://github.com/jmpews/Dobby\n'+(Path(os.environ['PVZF301_DOBBY_SOURCE'])/'LICENSE').read_text(encoding='utf8'),encoding='utf8');replacements['assets/english/NOTICE.txt']=notice
memory={}
with zipfile.ZipFile(source) as base,zipfile.ZipFile(build/'unsigned.apk','w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as out:
 assert 'classes2.dex' not in base.namelist()
 for info in base.infolist():
  if is_old_signature(info.filename):continue
  name=info.filename
  if name=='AndroidManifest.xml':memory[name]=manifest(base.read(info))
  elif name=='resources.arsc':memory[name]=runtime_apk.resources(base.read(info))
  elif name=='classes.dex':memory[name]=runtime_apk.dex_application_id(base.read(info))
  if name in memory:out.writestr(copy.copy(info),memory[name])
  elif name in replacements:out.write(replacements[name],name,compress_type=info.compress_type)
  else:copy_entry(base,out,info)
 for name,path in replacements.items():
  if name not in base.namelist():out.write(path,name,compress_type=zipfile.ZIP_STORED if name.startswith('lib/') else zipfile.ZIP_DEFLATED)
run('301-align',[bt/'zipalign.exe','-f','-P','16','4',build/'unsigned.apk',build/'aligned.apk'])
props={}
for line in (S/'signing.properties').read_text(encoding='utf-8-sig').splitlines():
 if '=' in line and not line.startswith('#'):
  a,b=line.split('=',1);props[a.strip()]=b.strip()
env=os.environ.copy();env['PVZF_BUILD_STORE_PASS']=props['storepass'];env['PVZF_BUILD_KEY_PASS']=props['keypass'];signer=[JDK/'bin/java.exe','-jar',bt/'lib/apksigner.jar']
run('301-sign',signer+['sign','--ks',S/'PvZ-Fusion-English-Release.jks','--ks-key-alias',props['alias'],'--ks-pass','env:PVZF_BUILD_STORE_PASS','--key-pass','env:PVZF_BUILD_KEY_PASS','--v1-signing-enabled','true','--v2-signing-enabled','true','--v3-signing-enabled','true','--v4-signing-enabled','false','--out',output,build/'aligned.apk'],env=env)
env.pop('PVZF_BUILD_STORE_PASS');env.pop('PVZF_BUILD_KEY_PASS')
run('301-signature',signer+['verify','--verbose','--print-certs',output],60)
cert='1f2552cc7dbfbbbee21d2ea7e77edf371a377902cdcb78ba4f3104e387cd7bc6';assert cert in (logs/'301-signature.log').read_text()
run('301-alignment',[bt/'zipalign.exe','-c','-P','16','4',output],60)
run('301-manifest',[bt/'aapt2.exe','dump','badging',output],30)
text=(logs/'301-manifest.log').read_text(encoding='utf8');assert "name='com.LanPiaoPiao.PlantsVsZombies30'" in text and "application-label:'PlantsVsZombiesRH'" in text
changed=[]
with zipfile.ZipFile(source) as base,zipfile.ZipFile(output) as final:
 assert final.testzip() is None and len(final.namelist())==len(set(final.namelist()))
 for info in base.infolist():
  name=info.filename
  if is_old_signature(name):continue
  a=base.read(name);b=final.read(name)
  assert info.compress_type==final.getinfo(name).compress_type,(name,'compression changed')
  if a!=b:changed.append(name)
  if name.startswith('lib/') or name.endswith('global-metadata.dat'):assert a==b,(name,'original code changed')
 assert set(changed)==set(memory)|{'assets/bin/Data/data.unity3d'}
 added=[n for n in set(final.namelist())-set(base.namelist()) if not is_old_signature(n)];assert set(added)==set(replacements)-set(base.namelist())
report=dict(status='Audited production candidate; scoped Abyss repair implemented. Final-byte device verification recorded separately.',apk=str(output),sha256=sha(output),bytes=output.stat().st_size,package=runtime_apk.NEW,display_name='PlantsVsZombiesRH',version_code=3010001,version_name='3.0.1-30-pre1',certificate_sha256=cert,changed_entries=changed,added_entries=sorted(added),all_original_native_libraries_unchanged=True,original_metadata_unchanged=True,diagnostics=diagnostic,device_tested=False,published=False,runtime_source_sha256={str(p.relative_to(R)):sha(p) for p in sorted((R/'runtime301').rglob('*')) if p.is_file()})
(build/'build.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2),flush=True)
