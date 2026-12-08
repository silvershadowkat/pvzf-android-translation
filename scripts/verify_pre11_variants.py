"""Verify the standard/Season 1 split preserves the complete modern payload."""
import argparse,hashlib,json,zipfile
from pathlib import Path
from package_apk_payload import is_old_signature
LEGACY=('assets/aby/','assets/legacy/','assets/legacy-native/')
ALLOWED={'AndroidManifest.xml','classes2.dex','assets/english/manifest.json',
 'lib/arm64-v8a/libpvzfenglish.so','lib/armeabi-v7a/libpvzfenglish.so'}
def digest(z,name):
 with z.open(name) as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def compare(standard,season1):
 with zipfile.ZipFile(standard) as small,zipfile.ZipFile(season1) as full:
  sn={n for n in small.namelist() if not is_old_signature(n)}
  fn={n for n in full.namelist() if not is_old_signature(n)}
  assert len(small.namelist())==len(set(small.namelist()))
  assert not any(n.startswith(LEGACY) for n in sn),'Standard APK includes a legacy payload'
  assert not sn-fn,'Standard APK gained unrelated files'
  removed=fn-sn
  assert removed and all(n.startswith(LEGACY) for n in removed),'Unrelated files removed'
  assert all(any(n.startswith(prefix) for n in removed) for prefix in LEGACY)
  changed={n for n in sn if digest(small,n)!=digest(full,n)}
  assert changed<=ALLOWED,changed-ALLOWED
  assert ALLOWED-{'assets/english/manifest.json'}<=changed
  raw=small.read('classes2.dex')
  assert b'Season1Launcher' not in raw and b'Lcom/silvershadow/pvzf/legacy/' not in raw
  return dict(standard=standard.name,with_season1=season1.name,
   standard_bytes=standard.stat().st_size,season1_bytes=season1.stat().st_size,
   saved_bytes=season1.stat().st_size-standard.stat().st_size,
   legacy_entries_removed=len(removed),changed_modern_entries=sorted(changed),
   all_other_modern_entries_identical=True,standard_contains_legacy=False)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('standard-en','standard-enai','season1-en','season1-enai','output'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();report={}
 for edition,small,full in [('EN',a.standard_en,a.season1_en),('ENAI',a.standard_enai,a.season1_enai)]:
  report[edition]=compare(small,full)
 a.output.write_text(json.dumps(report,indent=2)+'\n','utf8');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
