import os
"""Discard translations from later editions that 3.0.1 cannot reference."""
from pathlib import Path
import json,re
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve()
d=json.loads((W/'translations.json').read_text(encoding='utf8'));inputs=json.loads((W/'inputs.json').read_text(encoding='utf8'))
corpus='\0'.join(x['text'] for x in inputs);before=len(d['exact'])
source=json.loads((W/'301/textassets/LawnStrings.txt').read_text(encoding='utf8'))
names={row['name'] for row in source['plants']}
# Include complete source fragments and complete fields. This also retains
# fragments used by concatenated live displays, rich text and regex captures.
d['exact']={k:v for k,v in d['exact'].items() if k in corpus or k in names}
names.update(d['exact'][name] for name in list(names) if name in d['exact'])
d['recipe_names']=sorted(names)
# Preserve all inherited display rules: runtime-only combinations may have no
# serialized example, and bounded caches avoid repeated regex work.
(W/'translations.json').write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),encoding='utf8')
print('Dictionary exact entries',before,'->',len(d['exact']),'recipe names',len(names),'bytes',(W/'translations.json').stat().st_size)
