"""Packaging rules for the independently isolated original Season 1 runtime."""
import hashlib,json,struct,zipfile,shutil
from pathlib import Path
from runtime_apk import Pool,chunks,U32
from build_performance_candidate import manifest
from package_apk_payload import is_old_signature
SOURCE_SHA='bd70dccf2efd4d511247f5e30f7cb1a014b3a974d04d1ad490f840a068c1370a'
ABIS=('arm64-v8a','armeabi-v7a')
def sha(path):
 with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def legacy_manifest(data,package,version,name,debuggable=False,include_season1=True):
 data=manifest(data,package,version,name)
 parts=list(chunks(data));pool=Pool(next(b for _,k,_,b in parts if k==1));resids=list(struct.unpack('<'+'I'*((len(b)-8)//4),b[8:])) if (b:=next((b for _,k,_,b in parts if k==0x180),None)) else []
 android=pool.add('http://schemas.android.com/apk/res/android')
 def text(i):return '' if i==0xffffffff else pool.strings[i]
 def tag(b):return text(U32(b,20))
 def attr(b,key,value,kind=3,rid=None):
  start,size,count=struct.unpack_from('<HHH',b,24)
  for i in range(count):
   p=16+start+i*size
   if text(U32(b,p+4))==key:break
  else:
   ix=pool.add(key);p=16+start+count*size;b[p:p]=bytes(size);struct.pack_into('<I',b,p,android);struct.pack_into('<I',b,p+4,ix);struct.pack_into('<H',b,28,count+1);struct.pack_into('<I',b,4,len(b))
   if rid is not None:
    while len(resids)<=ix:resids.append(0)
    assert resids[ix] in (0,rid);resids[ix]=rid
  n=pool.add(value) if kind==3 else value;struct.pack_into('<I',b,p+8,n if kind==3 else 0xffffffff);struct.pack_into('<HBBI',b,p+12,8,0,kind,n)
 def normalize(b):
  start,size,count=struct.unpack_from('<HHH',b,24);p=16+start;rows=[bytes(b[p+i*size:p+(i+1)*size]) for i in range(count)]
  rows.sort(key=lambda row:resids[U32(row,4)] if U32(row,4)<len(resids) else 0)
  b[p:p+size*count]=b''.join(rows)
  return b
 unity=next(bytearray(b) for _,k,_,b in parts if k==0x102 and tag(b)=='activity' and any(text(U32(b,16+struct.unpack_from('<H',b,24)[0]+i*20+4))=='name' and text(U32(b,16+struct.unpack_from('<H',b,24)[0]+i*20+16))=='com.unity3d.player.UnityPlayerActivity' for i in range(struct.unpack_from('<H',b,28)[0])))
 end=next(bytearray(b) for _,k,_,b in parts if k==0x103 and tag(b)=='activity')
 additions=[]
 for name,exported in ([('LegacyBootstrapActivity',0),('LegacyUnityActivity',0)] if include_season1 else []):
  b=bytearray(unity);attr(b,'name','com.silvershadow.pvzf.legacy.'+name);attr(b,'exported',exported,0x12);attr(b,'launchMode',0,0x10);attr(b,'process',':abyss_season1',rid=0x01010011);additions.extend([normalize(b),bytearray(end)])
 for _,k,_,b in parts:
  if k==0x102 and tag(b)=='application':attr(b,'debuggable',int(debuggable),0x12,rid=0x0101000f);normalize(b)
 body=bytearray()
 for _,k,_,b in parts:
  if k==0x103 and tag(b)=='application':body+=b''.join(additions)
  if k==1:body+=pool.encode()
  elif k==0x180:body+=struct.pack('<HHI',0x180,8,8+len(resids)*4)+struct.pack('<'+'I'*len(resids),*resids)
  else:body+=b
 return struct.pack('<HHI',3,8,8+len(body))+body

def patch_unity_namespace(raw):
 assert raw.count(b'bin/Data')==4 and raw.count(b'assets/bin/')==4,'Unexpected Unity data path schema'
 result=raw.replace(b'assets/bin/',b'assets/aby/').replace(b'bin/Data',b'aby/Data')
 assert len(result)==len(raw)
 # No instruction, writable state, relocation or ELF header edits are allowed.
 wide=raw[4]==2
 shoff=struct.unpack_from('<Q' if wide else '<I',raw,40 if wide else 32)[0]
 shsize,shnum=struct.unpack_from('<HH',raw,58 if wide else 46)
 readonly=[]
 for i in range(shnum):
  fields=struct.unpack_from('<IIQQQQIIQQ' if wide else '<IIIIIIIIII',raw,shoff+i*shsize)
  _,typ,flags,_,offset,size,*_=fields
  if typ==1 and flags&2 and not flags&5:readonly.append((offset,offset+size))
 changed=[i for i,(a,b) in enumerate(zip(raw,result)) if a!=b]
 assert changed and all(any(start<=i<end for start,end in readonly) for i in changed),'Unity patch left read-only data'
 assert result.replace(b'assets/aby/',b'assets/bin/').replace(b'aby/Data',b'bin/Data')==raw
 return result

def legacy_host(source,target):
 assert sha(source)==SOURCE_SHA,'Unreviewed old source APK'
 with zipfile.ZipFile(source) as src,zipfile.ZipFile(target,'w') as dst:
  for info in src.infolist():
   if info.filename.startswith(('lib/','assets/bin/')) or is_old_signature(info.filename):continue
   dst.writestr(info,src.read(info))
 return dict(version='3.0.1-30-pre4',sha256=sha(target),source_sha256=SOURCE_SHA,native={})

def native_bytes(src,abi,name,bridge):
 if name=='libpvzfenglish.so':return Path(bridge[abi]).read_bytes()
 raw=src.read('lib/'+abi+'/'+name)
 return patch_unity_namespace(raw) if name=='libunity.so' else raw

def native_descriptor(source,descriptor,bridge):
 with zipfile.ZipFile(source) as src:
  for abi in ABIS:
   names=sorted(Path(n).name for n in src.namelist() if n.startswith('lib/'+abi+'/') and n.endswith('.so'))
   assert set(names)=={'libil2cpp.so','libunity.so','libmain.so','lib_burst_generated.so','libpvzfenglish.so'}
   descriptor['native'][abi]={name:hashlib.sha256(native_bytes(src,abi,name,bridge)).hexdigest() for name in names}
 return descriptor

def append_legacy(source,aligned,descriptor,bridge):
 added=set()
 with zipfile.ZipFile(source) as src,zipfile.ZipFile(aligned,'a') as dst:
  for abi,entries in descriptor['native'].items():
   for name in entries:
    target='assets/legacy-native/'+abi+'/'+name
    assert target not in dst.namelist()
    info=zipfile.ZipInfo(target);info.compress_type=zipfile.ZIP_STORED
    pad=(-(dst.fp.tell()+30+len(target.encode())))%16384
    if pad and pad<4:pad+=16384
    if pad:info.extra=struct.pack('<HH',0xfed0,pad-4)+bytes(pad-4)
    raw=native_bytes(src,abi,name,bridge);assert hashlib.sha256(raw).hexdigest()==entries[name]
    dst.writestr(info,raw);added.add(target)
  for source_info in src.infolist():
   if not source_info.filename.startswith('assets/bin/Data/'):continue
   target=source_info.filename.replace('assets/bin/Data/','assets/aby/Data/',1)
   assert target not in dst.namelist()
   info=zipfile.ZipInfo(target);info.compress_type=source_info.compress_type;info.file_size=source_info.file_size
   pad=(-(dst.fp.tell()+30+len(target.encode())))%4
   if pad:pad+=4;info.extra=struct.pack('<HH',0xfed1,pad-4)+bytes(pad-4)
   with src.open(source_info) as inp,dst.open(info,'w') as out:shutil.copyfileobj(inp,out,1024*1024)
   added.add(target)
 with zipfile.ZipFile(aligned) as z,Path(aligned).open('rb') as stream:
  for name in added:
   info=z.getinfo(name);stream.seek(info.header_offset);header=stream.read(30);length,extra=struct.unpack_from('<HH',header,26)
   assert (info.header_offset+30+length+extra)%(16384 if name.startswith('assets/legacy-native/') else 4)==0
 return added
