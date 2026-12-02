import os
"""Fit actual button captions and Almanac headers; leave body paragraphs alone."""
from pathlib import Path
import sys,json,re,struct,hashlib,gc,copy
import UnityPy
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'scripts'))
from polish_android_ui import make_generator,object_map,hierarchy_for_component,transform_for_game_object
path=W/'build/data.unity3d';e=UnityPy.load(str(path));e.typetree_generator=make_generator('2022.3.62f1c1',W/'301/types/DummyDll');objects=object_map(e)
parents=dict(re.findall(r'public class (\w+) : (\w+)',(W/'301/types/dump.cs').read_text(encoding='utf8')))
def clickable(name):
 seen=set()
 while name and name not in seen:
  if name in ['UIButton','UIBtn','Button','Toggle','TMP_Dropdown']:return True
  seen.add(name);name=parents.get(name)
 return False
buttons=set()
for o in e.objects:
 if o.type.name!='MonoBehaviour':continue
 raw=o.get_raw_data()
 if len(raw)<28:continue
 fileid,scriptid=struct.unpack_from('<iq',raw,16)
 asset=o.assets_file.name if not fileid else Path(o.assets_file.externals[fileid-1].path).name
 script=objects.get((asset,scriptid))
 if script and script.type.name=='MonoScript' and clickable(script.read().m_Name):buttons.add((o.assets_file.name,struct.unpack_from('<q',raw,4)[0]))
def under_button(o,t):
 tr=transform_for_game_object(objects,o.assets_file.name,t['m_GameObject']['m_PathID'])
 for i in range(3):
  if not tr:return False
  data=tr.read()
  if (o.assets_file.name,data.m_GameObject.path_id) in buttons:return True
  tr=objects.get((o.assets_file.name,data.m_Father.path_id))
 return False
before={k:hashlib.sha256(o.get_raw_data()).hexdigest() for k,o in objects.items()};changes={};review=[]
def save(o,t):
 raw=o.get_raw_data();original=o.read_typetree(check_read=False);o.save_typetree(original)
 assert o.data==raw,('Nonidentical baseline serialization',o.path_id)
 o.save_typetree(t);changes[(o.assets_file.name,o.path_id)]=t
for o in e.objects:
 if o.type.name!='MonoBehaviour':continue
 try:t=o.read_typetree(check_read=False)
 except Exception:continue
 text=t.get('m_text')
 if not text or '\n' in text or len(text)>90 or 'm_enableAutoSizing' not in t:continue
 hierarchy=hierarchy_for_component(objects,o)
 if hierarchy and (hierarchy[0].lower() in ['description','introduce','info','content'] or (hierarchy[0]=='text_1' and len(text)>35)):continue
 title=text.startswith('The Suburban Almanac - ')
 standalone_caption=text in ['View Zombies','View Plants','View Game Mechanics','Back to Index','Common Ody.','Epic Ody.','Adv.','Mechanics','Unique']
 page_tip='Click on the text box to turn the page.' in text or 'Tap text to turn pages.' in text
 if not title and not standalone_caption and not page_tip and not under_button(o,t):continue
 original=copy.deepcopy(t);size=t['m_fontSize'];t.update(m_enableAutoSizing=1,m_fontSizeMin=size*.5,m_fontSizeMax=size,m_enableWordWrapping=0)
 if text=='View Game Mechanics':t['m_text']='Game Mechanics'
 if page_tip:t['m_text']='<color=red><i>Tap text to turn pages.</i></color>'
 if text=='The Suburban Almanac - Plant':t['m_text']='The Suburban Almanac - Plants'
 if text=='The Suburban Almanac - Zombie':t['m_text']='The Suburban Almanac - Zombies'
 if t!=original:save(o,t)
 if title:
  tr=transform_for_game_object(objects,o.assets_file.name,t['m_GameObject']['m_PathID']);rt=tr.read_typetree();width=rt['m_SizeDelta']['x'];rt['m_SizeDelta']['x']=1100.0 if width>=100 else 60.0;save(tr,rt)
 review.append(dict(id=o.path_id,text=text,title=title,hierarchy=hierarchy_for_component(objects,o)))
temporary=path.with_name('menu-fit-stage.unity3d');temporary.write_bytes(e.file.save(packer='lz4'));del e,objects;gc.collect();e=UnityPy.load(str(temporary));e.typetree_generator=make_generator('2022.3.62f1c1',W/'301/types/DummyDll')
for o in e.objects:
 key=(o.assets_file.name,o.path_id)
 if key not in changes:assert hashlib.sha256(o.get_raw_data()).hexdigest()==before[key],key
 else:assert o.read_typetree(check_read=False)==changes[key],key
del e;gc.collect();temporary.replace(path);p=W/'build/bundle-audit.json';report=json.loads(p.read_text(encoding='utf8'));report['bundle_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();report['menu_label_fit']=review;p.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print('Reviewed button/header captions:',len(review),'objects changed:',len(changes))
