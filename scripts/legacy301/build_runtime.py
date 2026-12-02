import os
from pathlib import Path
import subprocess,json,sys,hashlib
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();R=Path(__file__).resolve().parents[2];SDK=Path(os.environ.get('ANDROID_HOME',Path.home()/'AppData/Local/Android/Sdk'));JDK=Path(os.environ.get('PVZF301_JAVA_HOME','C:/Program Files/Android/Android Studio/jbr'));D=Path(os.environ['PVZF301_DOBBY_SOURCE'])
out=W/'build';out.mkdir(exist_ok=True);logs=out/'logs';logs.mkdir(exist_ok=True)
def source_hashes():return {str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((R/'runtime301').rglob('*')) if p.is_file()}
source_before=source_hashes()
def run(name,args,timeout=120):
 with (logs/(name+'.log')).open('w',encoding='utf8') as f:p=subprocess.run([str(x) for x in args],stdout=f,stderr=subprocess.STDOUT,timeout=timeout)
 if p.returncode:raise RuntimeError(name+' failed: '+str(logs/(name+'.log')))
 print(name+' passed',flush=True)
classes=out/'java';classes.mkdir(exist_ok=True);dex=out/'dex';dex.mkdir(exist_ok=True);bt=SDK/'build-tools/35.0.0';android=SDK/'platforms/android-35/android.jar'
run('javac',[JDK/'bin/javac.exe','-encoding','UTF-8','-source','8','-target','8','-cp',android,'-d',classes,*sorted((R/'runtime301/java').rglob('*.java'))],60)
run('d8',[JDK/'bin/java.exe','-XX:ActiveProcessorCount=2','-Xmx384m','-cp',bt/'lib/d8.jar','com.android.tools.r8.D8','--release','--min-api','22','--lib',android,'--output',dex,*sorted(classes.rglob('*.class'))],90)
cm=SDK/'cmake/3.22.1/bin/cmake.exe'
for abi in ['arm64-v8a','armeabi-v7a']:
 build=out/('native-'+abi)
 run('configure-'+abi,[cm,'-S',R/'runtime301','-B',build,'-G','Ninja','-DCMAKE_MAKE_PROGRAM='+str(SDK/'cmake/3.22.1/bin/ninja.exe'),'-DCMAKE_TOOLCHAIN_FILE='+str(SDK/'ndk/25.2.9519653/build/cmake/android.toolchain.cmake'),'-DANDROID_ABI='+abi,'-DANDROID_PLATFORM=android-22','-DCMAKE_BUILD_TYPE=Release','-DANDROID_STL=c++_static','-DDOBBY_SOURCE='+str(D),'-DPVZF301_DIAGNOSTICS='+('ON' if '--diagnostics' in sys.argv else 'OFF')],60)
 run('compile-'+abi,[cm,'--build',build,'--target','pvzfenglish','--parallel','2'],240)
 run('strip-'+abi,[SDK/'ndk/25.2.9519653/toolchains/llvm/prebuilt/windows-x86_64/bin/llvm-strip.exe','--strip-unneeded','-o',build/'libpvzfenglish-stripped.so',build/'libpvzfenglish.so'],30)
assert source_before==source_hashes(),'Runtime sources changed during compilation'
hashfile=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
(out/'runtime-build.json').write_text(json.dumps(dict(source_sha256=source_before,diagnostics='--diagnostics' in sys.argv,dex_sha256=hashfile(dex/'classes.dex'),native_sha256={abi:hashfile(out/('native-'+abi)/'libpvzfenglish-stripped.so') for abi in ['arm64-v8a','armeabi-v7a']}),indent=2),encoding='utf8')
