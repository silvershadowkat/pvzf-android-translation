import os
"""Read-only OCR and pixel-boundary checks of generated lettering imports."""
from pathlib import Path
import json,re,numpy as np
from PIL import Image
from rapidocr_onnxruntime import RapidOCR
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();catalog={r['id']:r for r in json.loads((W/'texture-audit.json').read_text(encoding='utf8'))};manifest=json.loads((W/'art-prepared/manifest.json').read_text(encoding='utf8'));ocr=RapidOCR(config_path=str(W/'ocr-config.yaml'));review=[]
for row in manifest:
 source=catalog[row['id']];p=W/'art-prepared'/(str(row['id'])+'.png');im=Image.open(p).convert('RGBA');old=np.array(Image.open(source['path']).convert('RGBA'));new=np.array(im);assert new.shape==old.shape
 if not row['whole']:
  allowed=np.zeros(old.shape[:2],dtype=bool)
  for r in row['rectangles']:
   allowed[r['y']:r['y']+r['height'],r['x']:r['x']+r['width']]=True
   if r['preserved_alpha']:assert np.array_equal(old[r['y']:r['y']+r['height'],r['x']:r['x']+r['width'],3],new[r['y']:r['y']+r['height'],r['x']:r['x']+r['width'],3])
  assert np.array_equal(old[~allowed],new[~allowed]),row['id']
 bg=Image.new('RGBA',im.size,'#666666');bg.alpha_composite(im);result,timing=ocr(np.array(bg.convert('RGB'))[:,:,::-1]);result=result or [];cjk=[x for x in result if re.search('[\u3400-\u9fff]',x[1])]
 review.append(dict(row,name=source['name'],result=result,cjk=cjk));print(row['id'],source['name'],'CJK:',[(x[1],round(x[2],2)) for x in cjk],flush=True)
(W/'prepared-art-audit.json').write_text(json.dumps(review,ensure_ascii=False,indent=2),encoding='utf8')
