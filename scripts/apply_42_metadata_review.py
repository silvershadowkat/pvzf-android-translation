"""Apply pinned, whole-source display corrections without moving literal indexes."""
import argparse,hashlib,json
from pathlib import Path
from build_metadata_translation import parse_metadata,build_metadata
from protected_metadata import verify_metadata
from migrate_version_text import same_arguments

def apply(original,candidate,records):
 layout,current=parse_metadata(candidate);sources=parse_metadata(original)[1]
 result=[r.raw for r in current];seen=set()
 for row in records:
  index=row['index'];assert index not in seen;seen.add(index)
  assert sources[index].text==row['source'],('changed source',index)
  assert current[index].text==row['before'],('changed candidate',index)
  assert same_arguments(row['source'],row['english']),('format arguments',index)
  result[index]=row['english'].encode('utf8')
 output=build_metadata(candidate,layout,result)
 assert [r.raw for r in parse_metadata(output)[1]]==result
 verify_metadata(original,output)
 assert all(a.raw==b.raw for i,(a,b) in enumerate(zip(current,parse_metadata(output)[1])) if i not in seen)
 return output

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--original',type=Path,required=True);p.add_argument('--candidate',type=Path,required=True);p.add_argument('--review',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
 a=p.parse_args();review=json.loads(a.review.read_text('utf8'))
 output=apply(a.original.read_bytes(),a.candidate.read_bytes(),review['metadata_display_corrections']);a.output.write_bytes(output)
 print('Applied',len(review['metadata_display_corrections']),'source-guarded metadata display corrections;',hashlib.sha256(output).hexdigest())
