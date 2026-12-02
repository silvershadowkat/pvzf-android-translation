import os
"""One sequential CPU OCR pass, capped at two inference threads."""
from pathlib import Path
import json,re,yaml
import numpy as np
from PIL import Image
import rapidocr_onnxruntime
from rapidocr_onnxruntime import RapidOCR
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();package=Path(rapidocr_onnxruntime.__file__).parent
config=yaml.safe_load((package/'config.yaml').read_text())
for key in ['Global','Det','Cls','Rec']:
 config[key]['intra_op_num_threads']=2;config[key]['inter_op_num_threads']=1
 if 'model_path' in config[key]:config[key]['model_path']=str(package/config[key]['model_path'])
config['Det']['limit_side_len']=1280;config['Det']['limit_type']='max'
p=W/'ocr-config.yaml';p.write_text(yaml.safe_dump(config));ocr=RapidOCR(config_path=str(p));rows=json.loads((W/'texture-audit.json').read_text(encoding='utf8'))
out=W/'texture-ocr-visible.jsonl';done=set()
if out.exists():done={json.loads(s)['path'] for s in out.read_text(encoding='utf8').splitlines()}
with out.open('a',encoding='utf8') as stream:
 for i,row in enumerate(rows):
  if row['path'] in done:continue
  im=Image.open(row['path']).convert('RGBA');background=Image.new('RGBA',im.size,'#666666');background.alpha_composite(im)
  result,timing=ocr(np.array(background.convert('RGB'))[:,:,::-1]);result=result or []
  cjk=[x for x in result if re.search('[\u3400-\u9fff]',x[1])]
  stream.write(json.dumps(dict(row,cjk=cjk,result=result),ensure_ascii=False)+'\n');stream.flush()
  if cjk:print('CJK',row['id'],row['name'],[(x[1],round(x[2],2)) for x in cjk],flush=True)
  if i%100==0:print('Progress',i,len(rows),flush=True)
