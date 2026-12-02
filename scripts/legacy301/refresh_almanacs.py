import os
"""Refresh only the two reviewed catalog assets, preserving every other object."""
from pathlib import Path
import json,hashlib,gc
import UnityPy
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();path=W/'build/data.unity3d'
e=UnityPy.load(str(path));before={};changed=[]
for o in e.objects:
 key=(o.assets_file.name,o.path_id);before[key]=hashlib.sha256(o.get_raw_data()).hexdigest()
 if o.type.name!='TextAsset':continue
 a=o.read()
 if a.m_Name not in ['LawnStrings','ZombieStrings']:continue
 target=json.dumps(json.loads((W/(a.m_Name+'-english.json')).read_text(encoding='utf8')),ensure_ascii=False,separators=(',',':'))
 if a.m_Script!=target:a.m_Script=target;a.save();changed.append(key)
temporary=path.with_name('catalog-stage.unity3d');temporary.write_bytes(e.file.save(packer='lz4'));del e;gc.collect()
e=UnityPy.load(str(temporary))
for o in e.objects:
 key=(o.assets_file.name,o.path_id)
 if key not in changed:assert hashlib.sha256(o.get_raw_data()).hexdigest()==before[key],key
del e;gc.collect();temporary.replace(path)
p=W/'build/bundle-audit.json';report=json.loads(p.read_text(encoding='utf8'));report['bundle_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();report['catalog_refresh']=changed;p.write_text(json.dumps(report,indent=2),encoding='utf8')
print('Refreshed catalog assets:',len(changed))
