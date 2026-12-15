#!/usr/bin/env python3
"""Actual checker negatives; no native mutation. Requires Shapely environment."""
import tempfile,pathlib,json,subprocess,sys,hashlib
p=pathlib.Path(__file__).parent
with tempfile.TemporaryDirectory() as td:
 t=pathlib.Path(td);f=json.loads((p/'pg-application.fragment.json').read_text());ports={q['source_port_id']:q for q in f if q['type']=='source_port'};pps={q['pcb_port_id']:q for q in f if q['type']=='pcb_port'};net=lambda q:ports[pps[q['pcb_port_id']]['source_port_id']].get('subcircuit_connectivity_map_key');pads=[q for q in f if q['type']=='pcb_smtpad'];a=pads[0];b=next(q for q in pads if net(q)!=net(a) and q['pcb_component_id']!=a['pcb_component_id'] and q['layer']==a['layer']);b['x'],b['y']=a['x'],a['y'];(t/'bad.json').write_text(json.dumps(f))
 r=subprocess.run([sys.executable,str(p/'audit-pg-local.py'),'--fragment',str(t/'bad.json'),'--out',str(t/'bad-report.json')],capture_output=True,text=True);assert r.returncode!=0 and json.load(open(t/'bad-report.json'))['failures']
 native=sys.argv[1];r=subprocess.run([sys.executable,str(p/'audit-pg-projection.py'),native,'--expected-sha256','0'*64,'--out',str(t/'wrong-hash-report.json')],capture_output=True,text=True);assert r.returncode!=0 and not (t/'wrong-hash-report.json').exists()
 receipt=dict(fragmentSha256=hashlib.sha256((p/'pg-application.fragment.json').read_bytes()).hexdigest(),collisionRejected=True,wrongNativeHashRejectedBeforeReport=True,productionCheckersActuallyInvoked=True,manufacturingApproval=False)
 (p/'placement-negative-controls.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
