"""Replace only reviewed 3.0.1 music and compact its external audio resource."""
from pathlib import Path
import argparse,zipfile,json,hashlib,subprocess,re,math,wave,gc,copy,struct,zlib
import UnityPy

def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def cached_member(z,info,path):
 if not path.exists():path.write_bytes(z.read(info));return
 assert path.stat().st_size==info.file_size,('Stale cached input size',path)
 crc=0
 with path.open('rb') as f:
  while block:=f.read(8*1024*1024):crc=zlib.crc32(block,crc)
 assert crc==info.CRC,('Stale cached input CRC',path)

def main():
 ap=argparse.ArgumentParser(description=__doc__)
 for key in ['base','blooms-archive','ffmpeg','encoder','work']:ap.add_argument('--'+key,type=Path,required=True)
 a=ap.parse_args();w=a.work;w.mkdir(parents=True,exist_ok=True)
 assert sha(a.base)=='79afb481a1b474859483bb72d47bad10c079124dfe90afb42840dfaa9ce47c56'
 inputs=w/'inputs';inputs.mkdir(exist_ok=True);pcm=w/'pcm';pcm.mkdir(exist_ok=True);banks=w/'banks';banks.mkdir(exist_ok=True);logs=w/'logs';logs.mkdir(exist_ok=True)
 with zipfile.ZipFile(a.blooms_archive) as z:
  for i in z.infolist():
   if '/[Custom Audios]/' in i.filename and not i.is_dir():
    p=inputs/Path(i.filename).name
    cached_member(z,i,p)
 with zipfile.ZipFile(a.base) as z:
  bundle=w/'base.unity3d';resource=w/'base.resource'
  for name,p in [('assets/bin/Data/data.unity3d',bundle),('assets/bin/Data/resources.resource',resource)]:
   cached_member(z,z.getinfo(name),p)
 e=UnityPy.load(str(bundle));before={(o.assets_file.name,o.path_id):hashlib.sha256(o.get_raw_data()).hexdigest() for o in e.objects};clips={}
 for o in e.objects:
  if o.type.name=='AudioClip':
   t=o.read_typetree();assert t['m_Name'] not in clips;clips[t['m_Name']]=(o,t)
  elif b'resources.resource' in o.get_raw_data():raise AssertionError(('Non-audio resource reference requires review',o.type.name,o.path_id))
 original_trees={name:copy.deepcopy(t) for name,(o,t) in clips.items()}
 files={p.stem:p for p in inputs.iterdir() if p.suffix.lower() in ['.mp3','.ogg','.wav']}
 # Battle has no matching source name or resource path. Loon is rhythm-game
 # timing content, deliberately exempted by the established Android mapping.
 included=sorted(set(files)&set(clips)-{'loon'})
 assert len(included)==16 and set(files)-set(included)=={'Battle','loon'}
 groups=[];tracks={};used=set()
 for name in included:
  if name in used:continue
  base=name.removesuffix('_drum');members=[n for n in [base,base+'_drum'] if n in included]
  if name not in members:members=[name]
  used.update(members);args=[str(a.ffmpeg),'-nostdin','-hide_banner','-threads','1']
  for n in members:args+=['-i',str(files[n])]
  filt='[0:a]'
  if len(members)==2:filt='[0:a][1:a]amix=inputs=2:normalize=0[mix];[mix]'
  filt+='loudnorm=I=-18:TP=-2:LRA=11:print_format=json[analysis]'
  result=subprocess.run(args+['-filter_complex_threads','1','-filter_complex',filt,'-map','[analysis]','-f','null','-'],capture_output=True,text=True,check=True,timeout=120)
  levels=json.loads(re.findall(r'\{[^{}]+"input_i"[^{}]+\}',result.stderr,re.S)[-1]);loud=float(levels['input_i']);peak=float(levels['input_tp'])
  silent=name=='Roof_pre' and loud==-math.inf and peak < -70
  assert silent or (-100<loud<10 and -100<peak<20),(name,levels)
  gain=0 if silent else min(-18-loud,-2-peak)
  groups.append(dict(names=members,gain_db=gain,input_lufs=None if silent else loud,input_peak_db=None if silent else peak,intentional_silence=silent))
  for n in members:
   wav=pcm/(n+'.wav');bank=banks/(n+'.fsb');receipt=banks/(n+'.json');stamp=dict(source_sha256=sha(files[n]),gain_db=gain,encoder_sha256=sha(a.encoder),rate=44100,channels=2,quality=80)
   if not (wav.exists() and bank.exists() and receipt.exists() and json.loads(receipt.read_text()).get('stamp')==stamp):
    subprocess.run([str(a.ffmpeg),'-nostdin','-hide_banner','-loglevel','error','-y','-threads','1','-i',str(files[n]),'-filter_threads','1','-af',f'volume={gain:.6f}dB','-ar','44100','-ac','2','-c:a','pcm_s16le',str(wav)],check=True,timeout=120)
    with (logs/(n+'-encode.log')).open('w') as log:
     subprocess.run([str(a.encoder),'-i',str(wav),'-o',str(bank),'-l',str(a.encoder.parent),'-h',str(w/'encoder-cache'),'-c','vorbis','-C','fsb','-q','80','-s','44100','-R'],stdout=log,stderr=subprocess.STDOUT,check=True,timeout=180)
    receipt.write_text(json.dumps(dict(stamp=stamp,bank_sha256=sha(bank)),indent=2),encoding='utf8')
   assert sha(bank)==json.loads(receipt.read_text())['bank_sha256'] and bank.read_bytes().startswith(b'FSB5')
   with wave.open(str(wav),'rb') as f:frames=f.getnframes();assert (f.getnchannels(),f.getframerate(),f.getsampwidth())==(2,44100,2)
   encoded=bank.read_bytes();assert struct.unpack_from('<I',encoded,8)[0]==1
   sample_header=struct.unpack_from('<Q',encoded,60)[0];assert sample_header>>34==frames,(n,'FSB sample count',sample_header>>34,frames)
   tracks[n]=dict(name=n,frames=frames,rate=44100,bank_sha256=sha(bank),source_sha256=stamp['source_sha256'],gain_db=gain)
   print('Encoded',n,'seconds',round(frames/44100,3),'gain dB',round(gain,2),flush=True)
 for n in ['Day','Pool','Fog','Roof']:assert tracks[n]['frames']==tracks[n+'_drum']['frames'],n
 # Night's drum arrangement is intentionally independent: the stock controller
 # starts/stops it, unlike the synchronized day/fog/pool/roof stems. Do not pad.
 data=resource.read_bytes();ranges={};replaced=set()
 for name,(o,t) in clips.items():
  r=t['m_Resource'];assert r['m_Source']=='resources.resource';key=(r['m_Offset'],r['m_Size']);assert r['m_Size']>0;ranges.setdefault(key,[]).append(name)
 output=bytearray();cursor=0;new_resources={};source_banks={}
 for (offset,size),names in sorted(ranges.items()):
  assert offset>=cursor and offset+size<=len(data);output+=data[cursor:offset];output+=b'\0'*(-len(output)%16);new_offset=len(output);old=data[offset:offset+size];assert old.startswith(b'FSB5'),names
  chosen=[n for n in names if n in tracks];assert len(chosen)<=1
  assert not chosen or names==chosen,('Shared music/nonmusic bank requires review',names)
  payload=(banks/(chosen[0]+'.fsb')).read_bytes() if chosen else old
  output+=payload
  for n in names:
   new_resources[n]=dict(m_Source='resources.resource',m_Offset=new_offset,m_Size=len(payload));source_banks[n]=hashlib.sha256(payload).hexdigest()
  cursor=offset+size
 output+=data[cursor:];allowed=set();changes=[]
 for name,(o,t) in clips.items():
  original=copy.deepcopy(t);t['m_Resource']=new_resources[name]
  if name in tracks:t.update(m_Length=tracks[name]['frames']/44100,m_Frequency=44100,m_Channels=2,m_BitsPerSample=16,m_CompressionFormat=1,m_SubsoundIndex=0,m_LoadType=0,m_PreloadAudioData=False,m_LoadInBackground=True);replaced.add(name)
  if t!=original:
   o.save_typetree(t);allowed.add((o.assets_file.name,o.path_id));changes.append(dict(id=o.path_id,name=name,fields=[k for k in t if t[k]!=original[k]],replacement=name in tracks))
 assert replaced==set(included)
 (w/'resources.resource').write_bytes(output);(w/'music.unity3d').write_bytes(e.file.save(packer='lz4'));del e,clips;gc.collect();e=UnityPy.load(str(w/'music.unity3d'));assert len(e.objects)==len(before);untouched=0
 for o in e.objects:
  key=(o.assets_file.name,o.path_id)
  if key not in allowed:assert hashlib.sha256(o.get_raw_data()).hexdigest()==before[key],key;untouched+=1
  if o.type.name=='AudioClip':
   t=o.read_typetree();r=t['m_Resource'];payload=bytes(output[r['m_Offset']:r['m_Offset']+r['m_Size']]);assert hashlib.sha256(payload).hexdigest()==source_banks[t['m_Name']]
   if t['m_Name'] not in included:assert {k:v for k,v in t.items() if k!='m_Resource'}=={k:v for k,v in original_trees[t['m_Name']].items() if k!='m_Resource'}
 report=dict(base_apk_sha256=sha(a.base),blooms_archive_sha256=sha(a.blooms_archive),included=included,excluded={'Battle':'No matching 3.0.1 AudioClip/resource name; no speculative mapping','loon':'Rhythm-game timing content preserved'},tracks=list(tracks.values()),groups=groups,changed_audio_objects=changes,unchanged_other_objects=untouched,all_sound_effect_payloads_preserved=True,original_resource_bytes=len(data),new_resource_bytes=len(output),bundle_sha256=sha(w/'music.unity3d'),resource_sha256=sha(w/'resources.resource'),runtime_code_added=False)
 (w/'music-report.json').write_text(json.dumps(report,indent=2),encoding='utf8');print('Music import verified',len(included),'tracks;',len(changes),'audio metadata records;',round((len(output)-len(data))/2**20,2),'MiB resource delta',flush=True)

if __name__=='__main__':main()
