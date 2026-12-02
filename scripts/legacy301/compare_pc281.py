import os
from pathlib import Path
import struct,sys,re,bisect,json
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();sys.path.insert(0,os.environ.get('PVZF301_INSPECT_TOOLS',str(W/'inspect-tools')))
from capstone import Cs,CS_ARCH_X86,CS_MODE_64
folder=W/'281pc';raw=(folder/'GameAssembly.dll').read_bytes();pe=struct.unpack_from('<I',raw,0x3c)[0];count=struct.unpack_from('<H',raw,pe+6)[0];opt=struct.unpack_from('<H',raw,pe+20)[0];sections=[]
for i in range(count):
 pos=pe+24+opt+i*40;vs,va,size,offset=struct.unpack_from('<IIII',raw,pos+8);sections.append((va,offset,size))
methods={};owner='';pending=None
for line in (folder/'types/dump.cs').read_text(encoding='utf8').splitlines():
 m=re.match(r'(?:public|private|internal|protected).*?\b(?:class|struct)\s+(\S+)',line)
 if m:owner=m[1]
 m=re.search(r'// RVA: 0x([\da-fA-F]+)',line)
 if m:pending=int(m[1],16)
 elif pending is not None and '(' in line and '{ }' in line:methods.setdefault(pending,dict(owner=owner,signature=line.strip()));pending=None
addresses=sorted(methods);md=Cs(CS_ARCH_X86,CS_MODE_64)
for a,row in methods.items():
 if not (row['owner']=='CreatePlant' and any(n in row['signature'] for n in ['SetGhostPlant(','SetPlant(','CreatePlantParticle('])):continue
 end=addresses[bisect.bisect_right(addresses,a)];lines=[str(row)]
 for va,offset,size in sections:
  if va<=a<va+size:
   for ins in md.disasm(raw[offset+a-va:offset+end-va],a):
    tail=''
    if ins.mnemonic in ['call','jmp'] and ins.op_str.startswith('0x'):tail=str(methods.get(int(ins.op_str,16),''))
    lines.append(f'{ins.address:x}: {ins.mnemonic} {ins.op_str} {tail}')
 (folder/('CreatePlant-'+re.search(r'(\w+)\(',row['signature'])[1]+'-disasm.txt')).write_text('\n'.join(lines),encoding='utf8')
 print(row['signature'],'bytes',end-a)
