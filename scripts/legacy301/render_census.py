import os
from pathlib import Path
import json,base64,subprocess,sys,re,collections
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();R=Path(__file__).resolve().parents[2];SDK=Path(os.environ.get('ANDROID_HOME',Path.home()/'AppData/Local/Android/Sdk'));JDK=Path(os.environ.get('PVZF301_JAVA_HOME','C:/Program Files/Android/Android Studio/jbr'))
work=W/'display-tests';classes=work/'classes301';classes.mkdir(parents=True,exist_ok=True);android=SDK/'platforms/android-35/android.jar'
names=['EnglishActivity','EnglishApplication','BoundedTextCache','RegexPrefix']
sources=[R/'runtime301/java/com/silvershadow/pvzf'/(n+'.java') for n in names]+[R/'runtime301/tests/PayloadTranslationTest.java']
import hashlib
signature=hashlib.sha256(b''.join(p.read_bytes() for p in sources)).hexdigest()
fingerprint=work/'compiled301.sha256'
if not fingerprint.exists() or fingerprint.read_text()!=signature:
 subprocess.run([JDK/'bin/javac.exe','-encoding','UTF-8','-cp',android,'-d',classes,*sources],check=True,timeout=60)
 fingerprint.write_text(signature)
d=json.loads((W/('translations.json' if (W/'translations.json').exists() else 'translations-base.json')).read_text(encoding='utf8'));inputs=json.loads((W/'inputs.json').read_text(encoding='utf8'))
enc=lambda s:base64.b64encode(s.encode()).decode();rows=['E\t'+enc(k)+'\t'+enc(v) for k,v in d['exact'].items()]+['N\t'+enc(v) for v in d['recipe_names']]+['R\t'+enc(k)+'\t'+enc(v) for k,v in d['regex']]+['H\t'+enc(v) for v in d.get('heading_names',[])]+['C\t'+enc('设置')+'\t'+enc('Settings')]+['T\t'+enc(x['text']) for x in inputs]
fixtures=json.loads((W/'metadata-translations.json').read_text(encoding='utf8')) if (W/'metadata-translations.json').exists() else {}
checks=0
for source,target in fixtures.items():
 if not re.search(r'\{\d+',source):continue
 fill=lambda match:str(11+int(match[1])*11)
 source=re.sub(r'\{(\d+)(?::[^{}]+)?\}',fill,source)
 target=re.sub(r'\{(\d+)(?::[^{}]+)?\}',fill,target)
 rows.insert(len(rows)-len(inputs),'C\t'+enc(source)+'\t'+enc(target));checks+=1
print('Dynamic numeric fixtures',checks)
(work/'census.tsv').write_text('\n'.join(rows)+'\n',encoding='utf8')
subprocess.run([JDK/'bin/java.exe','-XX:ActiveProcessorCount=2','-Xmx384m','-cp',str(classes)+';'+str(android),'PayloadTranslationTest',work/'census.tsv',work/'rendered.tsv'],check=True,timeout=120)
values=[base64.b64decode(x).decode() for x in (work/'rendered.tsv').read_text().splitlines()];assert len(values)==len(inputs)
remaining=[dict(row,rendered=v) for row,v in zip(inputs,values) if re.search('[\u3400-\u9fff]',v)]
(W/'remaining.json').write_text(json.dumps(remaining,ensure_ascii=False,indent=2),encoding='utf8')
print('Remaining:',dict(collections.Counter(x['kind'] for x in remaining)))
ui=[x for x in remaining if x['kind']=='Component' and x['path'][-1]!='m_Name']
(W/'remaining-ui.json').write_text(json.dumps(ui,ensure_ascii=False,indent=2),encoding='utf8');print('UI fields remaining',len(ui))
for row in ui:print(row['id'],repr(row['text'])[:360],'=>',repr(row['rendered'])[:220])
summary=dict(occurrences=len(inputs),regression_fixtures=checks+1,remaining_ui_fields=len(ui),remaining_by_kind=dict(collections.Counter(x['kind'] for x in remaining)),dictionary_sha256=hashlib.sha256((W/'translations.json').read_bytes()).hexdigest(),java_source_sha256=signature,input_sha256=hashlib.sha256((W/'inputs.json').read_bytes()).hexdigest())
(W/'display-census.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
assert not ui
assert not [x for x in remaining if x['kind'] not in ['Component','Metadata']]
