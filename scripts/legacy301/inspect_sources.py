import os
from pathlib import Path
import zipfile,json,hashlib,shutil,subprocess,sys
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();P=Path(__file__).resolve().parents[4];TOOLS=Path(os.environ.get('PVZF301_IL2CPP_DUMPER_DIR',str(W.parent/'upgrade42/types')))
report={}
for version,name in [('301','OtherVersion_3.0.1.apk'),('282','OtherVersion_2.8.2.apk')]:
 source=P/'artifacts/original-chinese'/name;folder=W/version;folder.mkdir(parents=True,exist_ok=True)
 with source.open('rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
 with zipfile.ZipFile(source) as z:
  for entry in ['lib/arm64-v8a/libil2cpp.so','lib/armeabi-v7a/libil2cpp.so','assets/bin/Data/Managed/Metadata/global-metadata.dat','assets/bin/Data/data.unity3d']:
   target=folder/('libil2cpp-v7.so' if 'armeabi-v7a' in entry else Path(entry).name)
   with z.open(entry) as stream,target.open('wb') as out:shutil.copyfileobj(stream,out)
 report[version]=dict(file=str(source),sha256=digest,bytes=source.stat().st_size)
 types=folder/'types';types.mkdir(exist_ok=True)
 shutil.copyfile(TOOLS/'Il2CppDumper.exe',types/'Il2CppDumper.exe');shutil.copyfile(TOOLS/'config.json',types/'config.json')
 with (folder/'dump.log').open('w',encoding='utf8') as log:
  result=subprocess.run([types/'Il2CppDumper.exe',folder/'libil2cpp.so',folder/'global-metadata.dat',types],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,timeout=180,cwd=types)
 assert result.returncode==0,version
 print(version,'extracted and dumped',digest,flush=True)
(W/'sources.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
