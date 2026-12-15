#!/usr/bin/env python3
import json,pathlib,subprocess,sys,argparse,hashlib
p=argparse.ArgumentParser();p.add_argument('converter');a=p.parse_args();r=pathlib.Path(__file__).parent;results=[]
def run(name,cmd,code):
 x=subprocess.run(cmd,capture_output=True,text=True);assert x.returncode==code,(name,x.returncode,x.stderr);results.append(dict(name=name,exitCode=x.returncode,expectedExitCode=code,checkerSha256=hashlib.sha256(pathlib.Path(cmd[1]).read_bytes()).hexdigest(),stdout=x.stdout.strip()))
c=json.loads((r/'after.circuit.json').read_bytes())
for q in c:
 if q['type'] in ['pcb_smtpad','pcb_port'] and q.get('pcb_component_id')=='pc_U_LT_BOTTOM':q['x']=10-q['x']
(r/'negative-bottom-mirror.json').write_text(json.dumps(c,separators=(',',':')));run('wrong bottom pin mirroring rejected',[sys.executable,str(r/'audit-coupon.py'),str(r/'negative-bottom-mirror.json'),str(r/'negative-package-result.json')],1)
c=json.loads((r/'after.circuit.json').read_bytes());c=[q for q in c if not(q['type']=='pcb_solder_paste' and q.get('pcb_smtpad_id')=='pad_U_LT_TOP_15')];c.append(dict(type='pcb_solder_paste',pcb_solder_paste_id='negative_solid_EP',pcb_component_id='pc_U_LT_TOP',pcb_smtpad_id='pad_U_LT_TOP_15',x=-5,y=0,width=3.3,height=1.7,shape='rect',layer='top'));(r/'negative-solid-ep.json').write_text(json.dumps(c,separators=(',',':')));run('actual solid EP negative export',['node',str(r/'export-coupon.mjs'),str(r/'negative-solid-ep.json'),str(r/'negative-solid-ep'),a.converter],0);run('solid EP artwork rejected',[sys.executable,str(r/'check-cam.py'),str(r/'before'),str(r/'negative-solid-ep'),str(r/'negative-cam-result.json')],1);(r/'negative-controls.json').write_text(json.dumps(dict(results=results,passed=True,manufacturingApproval=False),indent=2)+'\n');print('Both negative controls rejected as expected')
