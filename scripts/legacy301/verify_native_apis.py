import os
from pathlib import Path
import re,json,sys
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();R=Path(__file__).resolve().parents[2];sys.path.insert(0,os.environ.get('PVZF301_INSPECT_TOOLS',str(W/'inspect-tools')))
from elftools.elf.elffile import ELFFile
required=re.findall(r'API\([^,]+,(il2cpp_\w+),',(R/'runtime301/english.cpp').read_text());rows=[]
for abi,name in [('arm64-v8a','libil2cpp.so'),('armeabi-v7a','libil2cpp-v7.so')]:
 with (W/'301'/name).open('rb') as stream:
  elf=ELFFile(stream);symbols={s.name for s in elf.get_section_by_name('.dynsym').iter_symbols()};missing=set(required)-symbols;assert not missing,(abi,missing)
 with (W/'build'/('native-'+abi)/'libpvzfenglish-stripped.so').open('rb') as stream:
  elf=ELFFile(stream);alignment=[s['p_align'] for s in elf.iter_segments() if s['p_type']=='PT_LOAD'];assert min(alignment)>=16384
  stream.seek(0);payload=stream.read();assert b'ABYSS ghost enter' not in payload and b'ABYSS SetPlant' not in payload
 rows.append(dict(abi=abi,required_api_exports=len(required),all_exports_present=True,load_alignments=alignment,diagnostic_strings_absent=True))
(W/'native-api-audit.json').write_text(json.dumps(rows,indent=2),encoding='utf8');print(rows)
