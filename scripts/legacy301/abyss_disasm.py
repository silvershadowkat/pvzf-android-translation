import os
from pathlib import Path
import sys,re,bisect,json
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();sys.path.insert(0,os.environ.get('PVZF301_INSPECT_TOOLS',str(W/'inspect-tools')))
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN
from elftools.elf.elffile import ELFFile
for version in ['301','282']:
 folder=W/version;p=folder/'libil2cpp.so';raw=p.read_bytes()
 with p.open('rb') as f:segments=[(s['p_vaddr'],s['p_offset'],s['p_filesz']) for s in ELFFile(f).iter_segments() if s['p_type']=='PT_LOAD']
 def read(a,n):
  for v,o,z in segments:
   if v<=a and a+n<=v+z:return raw[o+a-v:o+a-v+n]
  return b''
 methods={};owner='';pending=None
 for line in (folder/'types/dump.cs').read_text(encoding='utf8').splitlines():
  m=re.match(r'(?:public|private|internal|protected).*?\b(?:class|struct)\s+(\S+)',line)
  if m:owner=m[1]
  m=re.search(r'// RVA: 0x([\da-fA-F]+)',line)
  if m:pending=int(m[1],16)
  elif pending is not None and '(' in line and '{ }' in line:
   methods.setdefault(pending,dict(owner=owner,signature=line.strip()));pending=None
 addresses=sorted(methods);md=Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN);selected={a:r for a,r in methods.items() if (r['owner']=='AbyssManager' and any(x in r['signature'] for x in ['LevelSettings(','GhostPlant(','Start('])) or (r['owner']=='CreatePlant' and any(x in r['signature'] for x in [' SetGhostPlant(',' SetPlant(',' CheckBox('])) or (r['owner']=='Lawnf' and ' BannedInAbyss(' in r['signature'])}
 report=[]
 for a,row in selected.items():
  end=addresses[bisect.bisect_right(addresses,a)];lines=[f'{row["owner"]}::{row["signature"]} RVA {a:x} bytes {end-a}'];calls=[]
  for ins in md.disasm(read(a,end-a),a):
   tail=''
   if ins.mnemonic in ['bl','b'] and ins.op_str.startswith('#0x'):
    target=int(ins.op_str[1:],16)
    if target in methods:
     callee=methods[target];tail=callee['owner']+'::'+callee['signature'];calls.append(dict(address=target,**callee))
   lines.append(f'{ins.address:x}: {ins.mnemonic} {ins.op_str} {tail}')
  (folder/(row['owner']+'-'+re.search(r'(\w+)\(',row['signature'])[1]+'-disasm.txt')).write_text('\n'.join(lines),encoding='utf8');report.append(dict(address=a,bytes=end-a,**row,calls=calls))
 (folder/'abyss-methods.json').write_text(json.dumps(report,indent=2),encoding='utf8')
 print(version,[(x['owner'],x['signature'],x['bytes']) for x in report],flush=True)
