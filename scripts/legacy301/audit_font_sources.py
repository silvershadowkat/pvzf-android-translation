import os
"""Read TrueType cmap coverage without installing or changing dependencies."""
from pathlib import Path
import struct,json,sys
import UnityPy
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'scripts'))
from polish_android_ui import object_map
e=UnityPy.load(str(W/'301/data.unity3d'));objects=object_map(e);d=json.loads((W/'translations.json').read_text(encoding='utf8'));chars={ord(c) for text in d['exact'].values() for c in text if not c.isspace()}
def coverage(raw,wanted):
 u16=lambda p:struct.unpack_from('>H',raw,p)[0]
 u32=lambda p:struct.unpack_from('>I',raw,p)[0]
 base=u32(12) if raw[:4]==b'ttcf' else 0
 tables={raw[base+12+i*16:base+16+i*16]:u32(base+20+i*16) for i in range(u16(base+4))};cmap=tables[b'cmap'];covered=set()
 for i in range(u16(cmap+2)):
  record=cmap+4+i*8;platform=u16(record);encoding=u16(record+2)
  if platform not in [0,3]:continue
  table=cmap+u32(record+4);format=u16(table)
  if format==4:
   n=u16(table+6)//2;end=table+14;start=end+2*n+2;delta=start+2*n;ranges=delta+2*n
   for cp in wanted:
    if cp>65535:continue
    for j in range(n):
     if cp>u16(end+j*2):continue
     first=u16(start+j*2)
     if cp<first:break
     offset=u16(ranges+j*2)
     glyph=u16(ranges+j*2+offset+2*(cp-first)) if offset else cp
     if glyph:glyph=(glyph+u16(delta+j*2))&65535
     if glyph:covered.add(cp)
     break
  elif format==12:
   for j in range(u32(table+12)):
    first,last,glyph=struct.unpack_from('>III',raw,table+16+j*12)
    covered.update(cp for cp in wanted if first<=cp<=last and glyph+cp-first>0)
 return covered
rows=[]
for id in [4927,4932]:
 font=objects['resources.assets',id].read();raw=bytes(font.m_FontData);supported=coverage(raw,chars);missing=sorted(chars-supported);rows.append(dict(font=font.m_Name,source_bytes=len(raw),missing=''.join(chr(cp) for cp in missing),ascii_letters_supported=all(cp in supported for cp in range(65,91)) and all(cp in supported for cp in range(97,123))));print(rows[-1])
(W/'font-source-coverage.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
