"""Read-only classification of the 4.2 audit failures and safe display prefixes.

Does not deserialize or rewrite managed-reference gameplay tails. Supply the
original APK to resolve the offline audit's built-in-resource dependencies.
"""
import argparse,collections,hashlib,json,struct,zipfile
from pathlib import Path
import UnityPy

def string(raw,pos):
 n=struct.unpack_from('<i',raw,pos)[0];pos+=4
 assert 0<=n<=min(16384,len(raw)-pos)
 return raw[pos:pos+n].decode('utf8'),(pos+n+3)&~3

def prefix(raw,kind):
 name,pos=string(raw,28);enum=struct.unpack_from('<i',raw,pos)[0];pos+=4;fields={}
 if kind=='PlotDataAsset':
  for key in ('startPolts','endPolts'):
   count=struct.unpack_from('<i',raw,pos)[0];pos+=4;assert 0<=count<=1000;items=[]
   for _ in range(count):value,pos=string(raw,pos);items.append(value)
   fields[key]=items
  assert pos==len(raw)
 else:
  for key in ('displayName','almanacDescription'):fields[key],pos=string(raw,pos)
 return dict(name=name,enum=enum,fields=fields,opaque_tail_sha256=hashlib.sha256(raw[pos:]).hexdigest(),opaque_tail_bytes=len(raw)-pos)

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('bundle','failed-audit','output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--dependencies-apk',type=Path);a=p.parse_args();e=UnityPy.load(str(a.bundle))
 if a.dependencies_apk:
  with zipfile.ZipFile(a.dependencies_apk) as z:e.load_file(z.read('assets/bin/Data/unity default resources'),name='unity default resources')
 files={f.name:f for f in e.assets};rows=[]
 def referenced(o,ident):
  return o.assets_file if ident==0 else files[Path(o.assets_file.externals[ident-1].path).name]
 for failure in json.loads(a.failed_audit.read_text('utf8'))['typetree_failures']:
  o=files[failure['file']].objects[failure['path_id']];assert o.type.name=='MonoBehaviour';raw=o.get_raw_data()
  row=dict(file=o.assets_file.name,id=o.path_id,raw_sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
  try:
   ident,path=struct.unpack_from('<iq',raw,16);script=referenced(o,ident).objects[path].read()
   row.update(namespace=script.m_Namespace,class_name=script.m_ClassName,assembly=script.m_AssemblyName)
   if script.m_Namespace=='NewPVZ' and script.m_ClassName in ('PlotDataAsset','PlantDataAsset','ZombieDataAsset'):row['display_prefix']=prefix(raw,script.m_ClassName)
  except (KeyError,IndexError,ValueError,AssertionError,struct.error,UnicodeError) as ex:row['unresolved_header']=type(ex).__name__
  rows.append(row)
 classes=collections.Counter((r.get('namespace','')+'.'+r.get('class_name','UnresolvedBuiltin')).strip('.') for r in rows)
 with a.bundle.open('rb') as f:bundle_sha=hashlib.file_digest(f,'sha256').hexdigest()
 report=dict(bundle_sha256=bundle_sha,component_count=len(rows),classes=dict(classes),display_prefix_records=sum('display_prefix' in r for r in rows),records=rows)
 a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8');print(json.dumps({k:v for k,v in report.items() if k!='records'},indent=2))
if __name__=='__main__':main()
