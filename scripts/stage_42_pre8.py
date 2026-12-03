"""Stage scoped live-panel translations over immutable public pre7 inputs."""
from pathlib import Path
import argparse,hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[1]
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--edition',choices=['EN','ENAI'],required=True);p.add_argument('--base',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();review=json.loads((ROOT/'assets/prerelease8-4.2-live-panel-review.json').read_text('utf8'));assert sha(a.base)==review['base_edition_sha256'][a.edition];a.output.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(a.base) as z:d=json.loads(z.read('assets/english/translations.json'))
 before=json.loads(json.dumps(d));
 for row in review['labels']:
  assert d['exact'].get(row['key'])==row['previous_scoped'];assert d['exact'][row['source']]==row['previous_global'];d['exact'][row['key']]=row['english']
 for row in review.get('display_aliases',[]):
  assert d['exact'].get(row['source'])==row['previous'];d['exact'][row['source']]=row['english']
 restored=json.loads(json.dumps(d))
 for row in review['labels']:
  if row['previous_scoped'] is None:del restored['exact'][row['key']]
  else:restored['exact'][row['key']]=row['previous_scoped']
 for row in review.get('display_aliases',[]):
  if row['previous'] is None:del restored['exact'][row['source']]
  else:restored['exact'][row['source']]=row['previous']
 assert restored==before
 (a.output/'translations.json').write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),'utf8')
 report=dict(edition=a.edition,base_sha256=sha(a.base),dictionary_sha256=sha(a.output/'translations.json'),blooms_commit=d['pc_commit'],scoped_labels=len(review['labels']),existing_global_stat_labels_unchanged=True,reviewed_sandbox_aliases=len(review.get('display_aliases',[])),game_assets_unchanged=True)
 (a.output/'stage-report.json').write_text(json.dumps(report,indent=2)+'\n','utf8');print(json.dumps(report))
if __name__=='__main__':main()
