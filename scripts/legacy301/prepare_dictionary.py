import os
from pathlib import Path
import json,re,zipfile,collections
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();P=Path(__file__).resolve().parents[4];H=W/'blooms301/PvZ_Fusion_Translator';R=Path(__file__).resolve().parents[2]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
with zipfile.ZipFile(P/'releases/4.2-English/prerelease5/PvZ-Fusion-4.2-English-prerelease5.apk') as z:current=json.loads(z.read('assets/english/translations.json'))
old=read(H/'Localization/English/Strings/translation_strings.json');old_rules=read(H/'Localization/English/Strings/translation_regexs.json')
print('Historical exact',len(old),'regex type',type(old_rules).__name__,flush=True)
cjk=lambda s:bool(re.search('[\u3400-\u9fff]',s))
def clean(s):
 s=re.sub(r'</?size(?:=[^<>]*)?>','',s,flags=re.I)
 s=s.replace('\u2014','-')
 return s
exact={k:clean(v) for k,v in old.items() if isinstance(v,str) and v.strip() and not cjk(v) and cjk(k)}
for k,v in current['exact'].items():
 if isinstance(v,str) and v.strip() and not cjk(v):exact[k]=clean(v)
achievement_source=read(H/'Dumps/AchievementsText.json');achievement_english=read(H/'Localization/English/Almanac/AchievementsTextTranslate.json')
for key,row in achievement_source.items():
 for field,value in row.items():
  target=achievement_english.get(key,{}).get(field)
  if isinstance(value,str) and isinstance(target,str) and cjk(value) and target.strip() and not cjk(target):
   exact[value]=clean(target)
   for mark in ['！','？']:
    if not value.endswith(('！','？','!','?')):exact[value+mark]=clean(target).rstrip('.!?')+('!' if mark=='！' else '?')
provenance=[];almanacs={};rename={}
for name,key,idkey in [('LawnStrings','plants','seedType'),('ZombieStrings','zombies','theZombieType')]:
 source=read(W/'301/textassets'/(name+'.txt'));historical=read(H/'Dumps'/(name+'.json'));translated=read(H/'Localization/English/Almanac'/(name+'Translate.json'))
 original={x[idkey]:x for x in historical[key]};english={x[idkey]:x for x in translated[key]}
 out=json.loads(json.dumps(source))
 for row in out[key]:
  idx=row[idkey];assert row==original[idx],(name,idx,'Historical source differs')
  for field,value in list(row.items()):
   if not isinstance(value,str) or not cjk(value):continue
   prior=english.get(idx,{}).get(field);target=exact.get(value)
   if not target and isinstance(prior,str) and prior.strip() and not cjk(prior):target=clean(prior)
   if target:
    exact[value]=target;row[field]=target;provenance.append(dict(asset=name,id=idx,field=field,source=value,target=target))
    if field=='name' and prior and prior!=target and len(prior)>=5:rename[prior]=target
 almanacs[name]=out
# Keep established naming consistent through version-matched English descriptions.
if rename:
 protected=set(rename.values())
 pattern=re.compile(r'(?<![A-Za-z])(?:'+'|'.join(re.escape(x) for x in sorted(set(rename)|protected,key=len,reverse=True))+r')(?![A-Za-z])')
 def names(s):return pattern.sub(lambda m:m[0] if m[0] in protected else rename[m[0]],s)
 for key in exact:exact[key]=names(exact[key])
 for data in almanacs.values():
  for rows in data.values():
   for row in rows:
    for key,v in row.items():
     if isinstance(v,str):row[key]=names(v)
# Same known phrases without boundary newlines also occur in composed panels.
aliases=collections.defaultdict(set)
for a,b in exact.items():
 if a.strip()!=a and a.strip() and '\n' not in a.strip():aliases[a.strip()].add(b.strip())
for a,bs in aliases.items():
 if a not in exact and len(bs)==1:exact[a]=next(iter(bs))
for name,data in almanacs.items():(W/(name+'-english.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
rules=list(current['regex'])
if isinstance(old_rules,dict):
 for k,v in old_rules.items():
  if isinstance(v,str) and [k,v] not in rules and v and not cjk(v):rules.append([k,clean(v)])
d=dict(exact=exact,regex=rules,recipe_names=current['recipe_names'])
(W/'translations-base.json').write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),encoding='utf8')
(W/'almanac-provenance.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2),encoding='utf8')
print('Exact total',len(exact),'recipe names',len(d['recipe_names']),'Almanac fields',len(provenance),'Canonical aliases',len(rename),flush=True)
