"""Stage the reviewed 4.2 runtime dictionary over the verified previous APK."""
import argparse,hashlib,json,shutil,zipfile
from pathlib import Path
PREVIOUS='b755cdb0dd873c19979e7692ec28b307ded27f66fe3519451594f5015fce1541'
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('previous-apk','metadata','review','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args()
 with a.previous_apk.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==PREVIOUS
 review=json.loads(a.review.read_text('utf8'))
 with zipfile.ZipFile(a.previous_apk) as z:d=json.loads(z.read('assets/english/translations.json'))
 keys=set(d['exact']);d['exact'].update(review['dictionary_additions'])
 existing=dict(d['regex'])
 for source,target in review['regex_additions']:
  assert source not in existing;d['regex'].append([source,target]);existing[source]=target
 d['pc_commit']=d['pc_overlay_commit']=review['pc_commit']
 (a.output/'english').mkdir(parents=True,exist_ok=True);(a.output/'almanac-refresh').mkdir(exist_ok=True)
 (a.output/'english/translations.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n','utf8')
 shutil.copy2(a.metadata,a.output/'metadata.dat')
 (a.output/'translation-report.json').write_text(json.dumps(dict(previous_keys_retained=keys<=d['exact'].keys(),pc_commit=review['pc_commit'],reviewed_pending=len(review['pending']),runtime_exact=len(d['exact'])),indent=2),'utf8')
 print('Staged reviewed dictionary; all previous exact keys retained.')
if __name__=='__main__':main()
