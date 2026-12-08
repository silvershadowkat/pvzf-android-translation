"""Build EN/ENAI pre11 with reviewed display updates and optional isolated Season 1.

This command builds and verifies only. Publishing and device deployment are separate.
"""
import argparse,hashlib,json,os,shutil,subprocess,zipfile
from pathlib import Path
from season1_payload import ABIS,SOURCE_SHA,sha,legacy_manifest,legacy_host,native_descriptor,append_legacy
from package_apk_payload import is_old_signature
from build_performance_candidate import loaded_sections
from protected_metadata import verify_metadata
from dobby_safety import prepare_dobby
ROOT=Path(__file__).resolve().parents[1]
BASES={'EN':('d517dc98cbe23230198c20b27d7498dc8852f6e8a188ce7949314d61b68613e3',4200121),'ENAI':('dc6a1ede9e4b107761339d519fdb87de55a74b8b542c11d088976a2f18a2cbbb',4200122)}
CERT='1f2552cc7dbfbbbee21d2ea7e77edf371a377902cdcb78ba4f3104e387cd7bc6'
META='assets/bin/Data/Managed/Metadata/global-metadata.dat'
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--edition',choices=BASES,required=True)
 for key in ('base','stage','work','output','sdk','jdk','secret','dobby','sevenzip'):p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--with-season1',action='store_true',help='Include the frozen original Abyss Season 1 runtime; omitted in standard downloads')
 p.add_argument('--season1-apk',type=Path)
 p.add_argument('--ort-aar',type=Path)
 p.add_argument('--ort-jar',type=Path)
 p.add_argument('--include-current-abyss',action='store_true',help='Expose the hidden stock 4.2 menu only after separate validation')
 p.add_argument('--qa',action='store_true',help='Debuggable test build with pre10 version code so the backed-up APK can be restored')
 p.add_argument('--qa-legacy-classloader',action='store_true',help='Exercise the pre-27 loader on a newer QA device')
 a=p.parse_args()
 assert not a.qa_legacy_classloader or (a.qa and a.with_season1)
 assert not a.include_current_abyss or a.with_season1
 assert not a.with_season1 or a.season1_apk
 def fingerprints():
  paths=[path for path in (ROOT/'runtime').rglob('*') if path.is_file() and path.suffix in ('.cpp','.inc','.h','.java','.txt')]
  paths += [ROOT/'scripts'/name for name in ('build_42_pre11.py','season1_payload.py','dobby_safety.py')]
  return {str(path.relative_to(ROOT)):sha(path) for path in sorted(paths)}
 source_snapshot=fingerprints()
 for key,value in vars(a).copy().items():
  if isinstance(value,Path):setattr(a,key,value.resolve())
 a.work.mkdir(parents=True,exist_ok=True);a.output.parent.mkdir(parents=True,exist_ok=True)
 expected,version=BASES[a.edition];assert sha(a.base)==expected
 if a.with_season1:assert sha(a.season1_apk)==SOURCE_SHA
 assert not a.output.is_relative_to(a.work),'Keep deliverables outside disposable build intermediates'
 def run(label,args,timeout=180,cwd=None,env=None):
  with (a.work/(label+'.log')).open('w',encoding='utf8') as log:r=subprocess.run(list(map(str,args)),stdout=log,stderr=subprocess.STDOUT,timeout=timeout,cwd=cwd,env=env)
  if r.returncode:raise RuntimeError(label+' failed; inspect build log')
  print(label+' passed',flush=True)
 archive=a.dobby.parent/'dobby-android-source.zip'
 assert sha(archive)=='d39de3241ffef216e5e07ae9587c1f2502a747577948070e6203c3390b8491c6'
 with zipfile.ZipFile(archive) as z:
  for entry in z.infolist():
   if not entry.is_dir():assert (a.dobby/entry.filename).read_bytes()==z.read(entry),'Modified Dobby source'
 dobby_source=prepare_dobby(archive,a.work/'dobby-aligned')
 stage=json.loads((a.stage/'stage-report.json').read_text('utf8'))
 assert stage['edition']==a.edition and stage['base_sha256']==expected and stage['only_display_fields_changed']
 for filename,key in [('metadata.dat','metadata_sha256'),('translations.json','dictionary_sha256'),('candidate.unity3d','candidate_bundle_sha256')]:assert sha(a.stage/filename)==stage[key]
 cm=a.sdk/'cmake/3.22.1/bin/cmake.exe';bt=a.sdk/'build-tools/35.0.0';android=a.sdk/'platforms/android-35/android.jar'
 native={};old_bridge={}
 for abi in ABIS:
  kinds=[('modern',ROOT/'runtime',['-DPVZF_GAME_42=ON','-DPVZF_SEASON1='+('ON' if a.with_season1 else 'OFF'),'-DPVZF_LOCAL_PLANTBRUSH='+('ON' if a.edition=='ENAI' else 'OFF')])]
  if a.with_season1:kinds.append(('season1',ROOT/'runtime/season1',['-DPVZF301_DIAGNOSTICS='+('ON' if a.qa else 'OFF')]))
  for kind,source,flags in kinds:
   build=a.work/(kind+'-'+abi)
   run('configure-'+kind+'-'+abi,[cm,'-S',source,'-B',build,'-G','Ninja','-DCMAKE_MAKE_PROGRAM='+str(a.sdk/'cmake/3.22.1/bin/ninja.exe'),'-DCMAKE_TOOLCHAIN_FILE='+str(a.sdk/'ndk/25.2.9519653/build/cmake/android.toolchain.cmake'),'-DANDROID_ABI='+abi,'-DANDROID_PLATFORM=android-'+('23' if kind=='season1' else '22'),'-DCMAKE_BUILD_TYPE=Release','-DANDROID_STL=c++_static','-DDOBBY_SOURCE='+str(dobby_source),*flags],90)
   run('native-'+kind+'-'+abi,[cm,'--build',build,'--target','pvzfenglish','--parallel','2'],240)
   library=build/'libpvzfenglish.so'
   run('exports-'+kind+'-'+abi,[a.sdk/'ndk/25.2.9519653/toolchains/llvm/prebuilt/windows-x86_64/bin/llvm-nm.exe','-D','--defined-only',library])
   exports=(a.work/('exports-'+kind+'-'+abi+'.log')).read_text('utf8')
   assert 'DobbyHook' not in exports and 'DobbyCodePatch' not in exports,'Dobby symbols escaped the embedded bridge'
   assert 'JNI_OnLoad' in exports and 'Java_com_silvershadow_pvzf_EnglishActivity_startRuntime' in exports
   if not a.with_season1:assert 'continueCurrentAbyss' not in exports and 'cancelAbyssChoice' not in exports
   if not a.qa:
    stripped=build/'libpvzfenglish-release.so'
    run('strip-'+kind+'-'+abi,[a.sdk/'ndk/25.2.9519653/toolchains/llvm/prebuilt/windows-x86_64/bin/llvm-strip.exe','--strip-unneeded','-o',stripped,library])
    assert loaded_sections(library)==loaded_sections(stripped),'Stripping changed loaded native sections'
    library=stripped
   (native if kind=='modern' else old_bridge)[abi]=library
 java=ROOT/'runtime/java/com/silvershadow/pvzf'
 sources=[java/(name+'.java') for name in ('EnglishActivity','EnglishApplication','ProcessStartGate','ManagedFiles','BoundedTextCache','RegexPrefix','PlantbrushTranslations')]
 if a.with_season1:sources+=[java/'Season1Launcher.java',*sorted((java/'legacy').glob('*.java'))]
 classpath=[android];extra_dex=[]
 wrapper=(java/'EnglishActivity.java').read_text('utf8')
 if not a.with_season1:
  for line in ('    public static native void continueCurrentAbyss();','    public static native void cancelAbyssChoice();','    public static void chooseAbyssSeason(){Season1Launcher.choose();}'):
   assert wrapper.count(line)==1;wrapper=wrapper.replace(line,'')
 if a.edition=='ENAI':
  assert a.ort_aar and a.ort_jar and sha(a.ort_aar)=='67397e4a970e75617f765d2015ceaf911917e1d822276cfb5792744e8085cbce'
  with zipfile.ZipFile(a.ort_aar) as ort:assert hashlib.sha256(ort.read('classes.jar')).hexdigest()==sha(a.ort_jar)
  for needle,addition in [('            loadTranslations();','\n            PlantbrushBridge.init(context);'),('    private static native void startRuntime(boolean blooms);','\n    public static int requestPlantbrush(){return PlantbrushBridge.request();}\n    public static int plantbrushStatus(){return PlantbrushBridge.status();}\n    public static void leavePlantbrush(){PlantbrushBridge.leave();}')]:
   assert wrapper.count(needle)==1;wrapper=wrapper.replace(needle,needle+addition)
  sources+=[java/'PlantbrushBridge.java',*sorted((ROOT/'runtime/plantbrush/java').rglob('*.java'))];classpath.append(a.ort_jar);extra_dex=[a.ort_jar]
 wrapper_path=a.work/'EnglishActivity.java';wrapper_path.write_text(wrapper,'utf8')
 sources=[wrapper_path if file.name=='EnglishActivity.java' else file for file in sources]
 java_hash=hashlib.sha256()
 for source in [*sources,*extra_dex]:
  data=source.read_bytes();java_hash.update(len(data).to_bytes(8,'little'));java_hash.update(data)
 java_key=java_hash.hexdigest()[:16]
 classes=a.work/('classes-'+java_key);classes.mkdir(exist_ok=True)
 dex=a.work/('dex-'+java_key);dex.mkdir(exist_ok=True)
 run('javac',[a.jdk/'bin/javac.exe','-encoding','UTF-8','-source','8','-target','8','-cp',os.pathsep.join(map(str,classpath)),'-d',classes,*sources])
 run('d8',[a.jdk/'bin/java.exe','-XX:ActiveProcessorCount=2','-Xmx384m','-cp',bt/'lib/d8.jar','com.android.tools.r8.D8','--release','--min-api','26' if a.edition=='ENAI' else '22','--lib',android,'--output',dex,*sorted(classes.rglob('*.class')),*extra_dex])
 assert not (dex/'classes2.dex').exists(),'Unexpected extra bridge dex'
 if not a.with_season1:
  raw=(dex/'classes.dex').read_bytes()
  assert b'Season1Launcher' not in raw and b'Lcom/silvershadow/pvzf/legacy/' not in raw,'Legacy classes leaked into standard dex'
 descriptor=None;additions={}
 if a.with_season1:
  host=a.work/'season1-host.apk';descriptor=native_descriptor(a.season1_apk,legacy_host(a.season1_apk,host),old_bridge)
  descriptor['current_abyss_enabled']=a.qa or a.include_current_abyss
  descriptor['qa_legacy_classloader']=a.qa_legacy_classloader
  module=a.work/'season1-module.json';module.write_text(json.dumps(descriptor,separators=(',',':')),'utf8')
  additions={'assets/legacy/season1-host.apk':host,'assets/legacy/season1-module.json':module}
 package='com.LanPiaoPiao.PlantsVsZombies'+a.edition
 if a.qa:version-=2
 name='4.2-English-pre11'+('-ENAI' if a.edition=='ENAI' else '')+('-AbyssS1' if a.with_season1 else '')+('-QA' if a.qa else '')
 replacements={'classes2.dex':dex/'classes.dex','assets/english/translations.json':a.stage/'translations.json',META:a.stage/'metadata.dat','assets/bin/Data/data.unity3d':a.stage/'candidate.unity3d','assets/english-almanac/LawnStrings.json':a.stage/'LawnStrings.json'}
 replacements.update({'lib/'+abi+'/libpvzfenglish.so':native[abi] for abi in ABIS})
 with zipfile.ZipFile(a.base) as z:
  protection=verify_metadata(z.read(META),(a.stage/'metadata.dat').read_bytes())
  managed=json.loads(z.read('assets/english/manifest.json'));managed.update(revision=name,pc_commit=stage['blooms_commit'],metadata_sha256=stage['metadata_sha256'])
  managed['files']['translations.json']=stage['dictionary_sha256'];managed['almanac_files']['LawnStrings.json']=sha(a.stage/'LawnStrings.json')
  manifest_path=a.work/'AndroidManifest.xml';manifest_path.write_bytes(legacy_manifest(z.read('AndroidManifest.xml'),package,version,name,a.qa,include_season1=a.with_season1));replacements['AndroidManifest.xml']=manifest_path
  signatures=[n for n in z.namelist() if is_old_signature(n)]
 managed_path=a.work/'manifest.json';managed_path.write_text(json.dumps(managed,separators=(',',':')),'utf8');replacements['assets/english/manifest.json']=managed_path
 unsigned=a.work/'unsigned.apk';shutil.copyfile(a.base,unsigned);payload=a.work/'payload'
 run('remove-signatures',[a.sevenzip,'d','-tzip','-y',unsigned,*signatures])
 for key,path in {**replacements,**additions}.items():
  target=payload/key;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,target)
 with zipfile.ZipFile(a.base) as z:
  for compression in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED):
   names=[n for n in replacements if z.getinfo(n).compress_type==compression]+(list(additions) if compression==zipfile.ZIP_DEFLATED else [])
   run('update-'+str(compression),[a.sevenzip,'u','-tzip','-y','-mx='+('0' if compression==zipfile.ZIP_STORED else '3'),unsigned,*names],cwd=payload)
 aligned=a.work/'aligned.apk';run('align',[bt/'zipalign.exe','-f','-P','16','4',unsigned,aligned])
 added=set(additions)
 if a.with_season1:added|=append_legacy(a.season1_apk,aligned,descriptor,old_bridge)
 props={line.split('=',1)[0].strip():line.split('=',1)[1].strip() for line in (a.secret/'signing.properties').read_text('utf-8-sig').splitlines() if '=' in line and not line.startswith('#')}
 env=os.environ.copy();env['PVZF_STORE_PASS']=props['storepass'];env['PVZF_KEY_PASS']=props['keypass'];signer=[a.jdk/'bin/java.exe','-XX:ActiveProcessorCount=2','-Xmx384m','-jar',bt/'lib/apksigner.jar']
 run('sign',signer+['sign','--ks',a.secret/'PvZ-Fusion-English-Release.jks','--ks-key-alias',props['alias'],'--ks-pass','env:PVZF_STORE_PASS','--key-pass','env:PVZF_KEY_PASS','--v4-signing-enabled','false','--out',a.output,aligned],env=env)
 del props,env
 run('verify',signer+['verify','--verbose','--print-certs',a.output]);assert CERT in (a.work/'verify.log').read_text('utf8')
 run('alignment',[bt/'zipalign.exe','-c','-P','16','4',a.output]);run('manifest',[bt/'aapt2.exe','dump','xmltree',a.output,'--file','AndroidManifest.xml'])
 def entry_sha(z,n):
  with z.open(n) as stream:return hashlib.file_digest(stream,'sha256').digest()
 with zipfile.ZipFile(a.base) as before,zipfile.ZipFile(a.output) as after:
  names={n for n in before.namelist() if not is_old_signature(n)};final={n for n in after.namelist() if not is_old_signature(n)}
  assert len(after.namelist())==len(set(after.namelist())) and final-names==added
  changed={n for n in names if entry_sha(before,n)!=entry_sha(after,n)};assert changed==set(replacements)
  assert all(before.getinfo(n).compress_type==after.getinfo(n).compress_type for n in names)
  if not a.with_season1:
   assert not any(n.startswith(('assets/aby/','assets/legacy/','assets/legacy-native/')) for n in final),'Legacy payload leaked into standard APK'
   assert b'abyss_season1' not in (a.work/'manifest.log').read_bytes(),'Legacy process leaked into standard manifest'
  else:
   with zipfile.ZipFile(a.season1_apk) as old:
    for n in old.namelist():
     if n.startswith('assets/bin/Data/'):assert entry_sha(old,n)==entry_sha(after,n.replace('assets/bin/Data/','assets/aby/Data/',1))
    for abi in ABIS:
     for name2 in ('libil2cpp.so','libmain.so','lib_burst_generated.so'):assert entry_sha(old,'lib/'+abi+'/'+name2)==entry_sha(after,'assets/legacy-native/'+abi+'/'+name2)
 report=dict(edition=a.edition,package=package,version_code=version,version_name=name,qa=a.qa,sha256=sha(a.output),bytes=a.output.stat().st_size,base_sha256=expected,certificate_sha256=CERT,changed_entries=sorted(changed),added_entries=sorted(added),protected_metadata=protection,season1_included=a.with_season1,season1=descriptor,old_game_libraries_unchanged=True if a.with_season1 else None,old_unity_data_unchanged=True if a.with_season1 else None,old_unity_path_changes_readonly=True if a.with_season1 else None,all_other_modern_entries_identical=True,blooms_commit=stage['blooms_commit'],portal_validation_complete=False)
 assert fingerprints()==source_snapshot,'Runtime source changed during build'
 report['source_sha256']=source_snapshot
 report['dobby_arm_word_alignment']=True
 report['dobby_arm_execution_state_initialized']=True
 report['dobby_entry_sha256']=sha(dobby_source/'source/InterceptEntry.cpp')
 report['dobby_allocator_sha256']=sha(dobby_source/'source/MemoryAllocator/MemoryAllocator.cc')
 report['dobby_patch_script_sha256']=sha(ROOT/'scripts/dobby_safety.py')
 (a.work/'build.json').write_text(json.dumps(report,indent=2),'utf8')
 for path in (unsigned,aligned):
  assert path.resolve().parent==a.work;path.unlink()
 print(json.dumps({k:report[k] for k in ('edition','version_code','sha256','bytes','qa')}),flush=True)
if __name__=='__main__':main()
