"""Build bounded whole-display matches for reviewed C# format templates."""
import re
from migrate_version_text import same_arguments

SLOT=re.compile(r'\{(\d+)(?::[^{}]+)?\}')
PAIR=r'^([^+\r\n]{1,80})\s*\+\s*([^+\r\n]{1,80})$'

def rule(source,target):
 if '{{' in source or '}}' in source or not same_arguments(source,target):return None
 slots=list(SLOT.finditer(source))
 if not slots or not re.search('[\u3400-\u9fff]',SLOT.sub('',source)):return None
 # Complete displays only. Limit captures and reject unbounded neighboring slots.
 if any(not source[a.end():b.start()] for a,b in zip(slots,slots[1:])):return None
 pieces=['^'];position=0;groups={}
 for item in slots:
  pieces.append(re.escape(source[position:item.start()]))
  index=int(item[1])
  if index in groups:pieces.append('\\'+str(groups[index]+1))
  else:groups[index]=len(groups);pieces.append(r'([^\r\n]{1,160})')
  position=item.end()
 pieces.append(re.escape(source[position:])+'$')
 def replace(m):return '{'+str(groups[int(m[1])])+'}'
 return [''.join(pieces),SLOT.sub(replace,target)]
