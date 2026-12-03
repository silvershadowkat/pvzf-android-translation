"""Generate controlled native probe inputs from the versioned per-plant proof.

Test-only: copy runtime to a separate work directory, generate panel_cases.h
there, and include runtime/tests/live_panel_probe.inc in that diagnostic copy.
Call panelaudit::tick from the copied GameAPP Update hook. Never enable this
probe in a public release. The normal runtime has no probe include or call.
"""
import argparse,json
from pathlib import Path
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proof',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 records=json.loads(a.proof.read_text('utf8'))['records'];assert len({x['id'] for x in records})==len(records)
 rows=[]
 for item in records:
  x=item['configuration'];rows.append('{'+','.join([str(x['id']),str(x['attack_damage']),str(x['max_health']),format(x['attack_interval'],'.9f')+'f',format(x['produce_interval'],'.9f')+'f'])+'}')
 a.output.write_text('struct PanelCase { int id,damage,hp; float interval,produce; };\nstatic const PanelCase panelCases[]={\n'+',\n'.join(rows)+'\n};\n','utf8')
 print('Generated',len(rows),'test-only plant configurations')
if __name__=='__main__':main()
