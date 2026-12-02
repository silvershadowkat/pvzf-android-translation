from pathlib import Path
import sys,re,json,struct,bisect,collections
import argparse
parser=argparse.ArgumentParser(description='Read-only ARM64 Odyssey literal-reference census. Requires capstone and pyelftools.')
for key in ('library','metadata','current-metadata','dump','output'):
 parser.add_argument('--'+key,type=Path,required=True)
args=parser.parse_args();W=args.output;W.mkdir(parents=True,exist_ok=True)
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN
from elftools.elf.elffile import ELFFile
from build_metadata_translation import parse_metadata
raw=(args.library).read_bytes()
with (args.library).open('rb') as stream:
 elf=ELFFile(stream);segs=[(s['p_vaddr'],s['p_offset'],s['p_filesz']) for s in elf.iter_segments() if s['p_type']=='PT_LOAD']
 def read(a,n):
  for v,o,z in segs:
   if v<=a and a+n<=v+z:return raw[o+a-v:o+a-v+n]
  return b''
 orig=parse_metadata((args.metadata).read_bytes())[1]
 cur=parse_metadata((args.current_metadata).read_bytes())[1]
 literals={};kinds=collections.Counter()
 for section in elf.iter_sections():
  if not hasattr(section,'iter_relocations'):continue
  for rel in section.iter_relocations():
   v=read(rel['r_addend'],8) if rel.is_RELA() else b''
   if len(v)!=8:continue
   token=struct.unpack('<Q',v)[0];kind=token>>29;idx=(token&0x1fffffff)>>1
   kinds[kind]+=1
   if kind==5 and idx<len(orig):literals[rel['r_offset']]=idx
print('Resolved string literal slots:',len(literals),flush=True)
methods={};classes={};cls='';address=None
for line in (args.dump).read_text('utf8').splitlines():
 m=re.match(r'(?:public|private|internal|protected).*?\b(?:class|struct|enum)\s+(\S+)',line)
 if m:cls=m[1];classes.setdefault(cls,[])
 m=re.search(r'// RVA: 0x([A-Fa-f0-9]+)',line)
 if m:address=int(m[1],16)
 elif address is not None and '{ }' in line and '(' in line:
  if address not in methods:methods[address]=dict(address=address,owner=cls,signature=line.strip())
  classes[cls].append(address);address=None
addresses=sorted(methods);selected={a for c,aa in classes.items() if c.startswith(('Travel','MultipleChoiceMenu3')) for a in aa}
md=Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN)
results=[];pending=sorted(selected)
shared={'BaseMenu','UIResourcesLoader','UIButton','UICornerMark','MultipleChoiceMenu','UIMgr','CardSlotManager','SaveMgr','InGameUI','ZombieLevelDictionary','ShootingGroupBuff'}
for a in pending:
 end=addresses[bisect.bisect_right(addresses,a)] if bisect.bisect_right(addresses,a)<len(addresses) else a+4
 regs={};refs=set();calls=set();ops=[]
 for i in md.disasm(read(a,end-a),a):
  op=i.op_str
  if i.mnemonic=='adrp':
   m=re.match(r'(x\d+), #0x([0-9a-f]+)',op)
   if m:regs[m[1]]=int(m[2],16)
  elif i.mnemonic=='add':
   m=re.match(r'(x\d+), (x\d+), #(0x[0-9a-f]+|\d+)$',op)
   if m and m[2] in regs:regs[m[1]]=regs[m[2]]+int(m[3],0)
  elif i.mnemonic.startswith('ldr'):
   m=re.match(r'(\w+), \[(x\d+)(?:, #(0x[0-9a-f]+|\d+))?\]$',op)
   if m and m[2] in regs:
    slot=regs[m[2]]+int(m[3] or '0',0)
    if slot in literals:refs.add(literals[slot]);ops.append(dict(at=i.address,literal=literals[slot]))
   if m:regs.pop(m[1],None)
  elif i.mnemonic in ('bl','b') and op.startswith('#0x'):
   target=int(op[1:],16)
   if target in methods:calls.add(target)
   if i.mnemonic=='bl':
    for n in range(19):regs.pop('x'+str(n),None)
  elif i.mnemonic not in ('str','stp','cmp','tst','cbz','cbnz','tbz','tbnz','b','ret','nop'):
   dest=op.split(',')[0]
   if dest.startswith(('x','w')):regs.pop('x'+dest[1:],None)
 row=dict(methods[a],bytes=end-a,literals=sorted(refs),calls=[dict(methods[x]) for x in sorted(calls)],references=ops)
 results.append(row)
 for target in sorted(calls):
  if methods[target]['owner'] in shared and target not in selected:selected.add(target);pending.append(target)
indices=sorted({idx for row in results for idx in row['literals']});print('Methods:',len(results),'unique referenced literals:',len(indices),flush=True)
entries=[]
for idx in indices:
 entries.append(dict(index=idx,source=orig[idx].text,current=cur[idx].text,methods=[row['owner']+'::'+row['signature'] for row in results if idx in row['literals']]))
(W/'static-methods.json').write_text(json.dumps(results,indent=2),encoding='utf8')
(W/'static-literals.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf8')
summary=dict(class_count=len({x['owner'] for x in results}),methods=len(results),literal_slots=len(literals),unique_literals=len(entries),cjk_original=sum(bool(re.search('[\u3400-\u9fff]',x['source'])) for x in entries),method_groups=dict(collections.Counter(x['owner'].split('.')[0] for x in results)))
(W/'static-summary.json').write_text(json.dumps(summary,indent=2),encoding='utf8');print(json.dumps(summary,indent=2)[:4000])
