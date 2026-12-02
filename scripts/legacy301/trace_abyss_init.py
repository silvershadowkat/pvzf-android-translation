import os
from pathlib import Path
import sys,re,json,bisect,array
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();sys.path.insert(0,os.environ.get('PVZF301_INSPECT_TOOLS',str(W/'inspect-tools')))
from elftools.elf.elffile import ELFFile
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN
for version in ['301','282']:
 folder=W/version;methods={};owner='';pending=None
 for line in (folder/'types/dump.cs').read_text(encoding='utf8').splitlines():
  m=re.match(r'(?:public|private|internal|protected).*?\b(?:class|struct)\s+(\S+)',line)
  if m:owner=m[1]
  m=re.search(r'// RVA: 0x([\da-fA-F]+)',line)
  if m:pending=int(m[1],16)
  elif pending is not None and '(' in line and '{ }' in line:methods.setdefault(pending,dict(owner=owner,signature=line.strip()));pending=None
 addresses=sorted(methods);targets={a for a,r in methods.items() if r['owner']=='AbyssManager' and any(n in r['signature'] for n in ['LevelSettings(','GhostPlant(','Awake('])};selected=set(targets);xrefs=[]
 with (folder/'libil2cpp.so').open('rb') as f:
  elf=ELFFile(f);sections=[(s['p_vaddr'],s.data()) for s in elf.iter_segments() if s['p_type']=='PT_LOAD' and s['p_flags']&1]
 for start,raw in sections:
  words=array.array('I');words.frombytes(raw[:len(raw)//4*4])
  for i,word in enumerate(words):
   if word&0xfc000000 not in [0x94000000,0x14000000]:continue
   pc=start+i*4;imm=word&0x3ffffff;imm=imm-(1<<26) if imm&(1<<25) else imm;target=pc+imm*4
   if target in targets:
    caller=addresses[bisect.bisect_right(addresses,pc)-1];selected.add(caller);xrefs.append(dict(pc=hex(pc),caller=methods[caller],target=methods[target]))
 for a,r in methods.items():
  if r['owner'] in ['GloomShroom','PlantDataLoader'] and any(n in r['signature'] for n in ['Awake(','LoadPlantData(']):selected.add(a)
  if r['owner']=='AbyssManager' and '.ctor(' in r['signature']:selected.add(a)
  if r['owner'] in ['CreatePlant','Board'] and any(n in r['signature'] for n in [' Awake(',' Start(']):selected.add(a)
  if r['owner']=='CreatePlant' and any(n in r['signature'] for n in [' CreatePlantParticle(',' SetPlantAttributes(',' UniqueEvent(']):selected.add(a)
  if r['owner']=='AbyssManager' and 'get_Instance(' in r['signature']:selected.add(a)
  if r['owner']=='AbyssManager' and any(n in r['signature'] for n in [' ReinforcePlant(',' GetBasicDamageAdder(']):selected.add(a)
  if r['owner']=='Lawnf' and any(n in r['signature'] for n in [' GetSprites(',' Get1x1Plants(']):selected.add(a)
 md=Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN)
 for a in selected:
  end=addresses[bisect.bisect_right(addresses,a)];r=methods[a];lines=[str(r)+' RVA '+hex(a)]
  for start,raw in sections:
   if start<=a<start+len(raw):
    for ins in md.disasm(raw[a-start:end-start],a):
     tail=''
     if ins.mnemonic in ['bl','b'] and ins.op_str.startswith('#0x'):tail=str(methods.get(int(ins.op_str[1:],16),''))
     lines.append(f'{ins.address:x}: {ins.mnemonic} {ins.op_str} {tail}')
  name=r['owner']+'-'+re.search(r'([\w.]+)\(',r['signature'])[1];(folder/(name+'-trace.txt')).write_text('\n'.join(lines),encoding='utf8')
 (folder/'abyss-init-xrefs.json').write_text(json.dumps(xrefs,indent=2),encoding='utf8');print(version,xrefs,flush=True)
