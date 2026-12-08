"""Prepare a pinned Dobby copy with initialized ARM state and aligned code."""
import hashlib,zipfile
from pathlib import Path
ARCHIVE_SHA='d39de3241ffef216e5e07ae9587c1f2502a747577948070e6203c3390b8491c6'
TARGET='source/MemoryAllocator/MemoryAllocator.cc'
NEEDLE='MemBlock *MemoryArena::allocMemBlock(size_t size) {\n'
INSERT='''#if defined(TARGET_ARCH_ARM)
  // A Thumb relocation can leave the shared arena halfword-aligned. ARM
  // instructions and literal branches require a word-aligned entry address.
  const size_t padding = (4 - (cursor_addr & 3)) & 3;
  if (this->end - this->cursor_addr < padding) return nullptr;
  cursor_addr += padding;
#endif
'''
def prepare_dobby(archive,destination):
 archive,destination=Path(archive),Path(destination).resolve()
 assert hashlib.sha256(archive.read_bytes()).hexdigest()==ARCHIVE_SHA
 destination.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(archive) as z:
  for entry in z.infolist():
   if entry.is_dir():continue
   target=(destination/entry.filename).resolve()
   assert target.is_relative_to(destination),'Archive escaped Dobby directory'
   raw=z.read(entry)
   if entry.filename==TARGET:
    source=raw.decode('utf8').replace('\r\n','\n')
    assert source.count(NEEDLE)==1
    assert source.count('#include "dobby/dobby_internal.h"')==1
    source=source.replace('#include "dobby/dobby_internal.h"','#include "platform_detect_macro.h"\n#include "dobby/dobby_internal.h"')
    raw=source.replace(NEEDLE,NEEDLE+INSERT).encode('utf8')
   target.parent.mkdir(parents=True,exist_ok=True)
   if not target.is_file() or target.read_bytes()!=raw:target.write_bytes(raw)
 state=destination/'source/InterceptEntry.cpp'
 text=state.read_text('utf8').replace('\r\n','\n')
 needle='  this->type = type;'
 assert text.count(needle)==1
 text=text.replace(needle,needle+'\n  this->thumb_mode = false;')
 state.write_text(text,'utf8')
 return destination
