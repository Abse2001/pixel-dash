#!/usr/bin/env python3
import argparse,pathlib,json,subprocess,hashlib,sys
p=argparse.ArgumentParser();p.add_argument('converter');a=p.parse_args();d=pathlib.Path(__file__).parent;results=[]
def run(name,args,expected):
 r=subprocess.run(args,capture_output=True,text=True);assert r.returncode==expected,(name,r.returncode,r.stderr)
 results.append(dict(name=name,exitCode=r.returncode,expectedExitCode=expected,stdout=r.stdout.strip(),checkerSha256=hashlib.sha256(pathlib.Path(args[1]).read_bytes()).hexdigest()))
c=json.loads((d/'inputs/aux-fragment.json').read_bytes());pid='pcb_component_aux300_U_AUX_EFUSE'
for q in c:
 if q['type'] in ['pcb_smtpad','pcb_port'] and q.get('pcb_component_id')==pid:q['x']=-46.8-q['x']
f=d/'inputs/negative-unmirrored-rpw.json';f.write_text(json.dumps(c,separators=(',',':')))
run('unmirrored bottom eFuse rejected',[sys.executable,str(d/'audit-packages.py'),str(f),str(d/'negative-package.json')],1)
c=json.loads((d/'aux-manufacturing-fragment.json').read_bytes());c=[q for q in c if not(q['type']=='pcb_solder_paste' and q.get('pcb_component_id')==pid)]
# Deliberately restore the initial unsplit, blanket85% rectangle pattern.
c.extend(q for q in json.loads((d/'inputs/aux-fragment.json').read_bytes()) if q['type']=='pcb_solder_paste' and q.get('pcb_component_id')==pid)
f=d/'inputs/negative-unsplit-paste.json';f.write_text(json.dumps(c,separators=(',',':')))
run('actual unsplit paste export',['node',str(d/'export-coupon.mjs'),str(f),str(d/'negative-unsplit'),a.converter],0)
run('unsplit eFuse artwork rejected',[sys.executable,str(d/'check-cam.py'),str(d/'before'),str(d/'negative-unsplit'),str(d/'negative-cam.json')],1)
(d/'negative-controls.json').write_text(json.dumps(dict(results=results,passed=True,manufacturingApproval=False),indent=2)+'\n');print(json.dumps(dict(controls=2,passed=True)))
