#!/usr/bin/env python3
"""Semantic primary-review controls: asymmetric pin1, pin numbering, bottom mirror, EP dimensions."""
import pathlib,json,subprocess,sys,tempfile,copy
p=pathlib.Path(__file__).parent;ref=json.loads((p/'reference.circuit.json').read_bytes());ldo=json.loads((p/'ldo-trial.circuit.json').read_bytes());reports=[]
with tempfile.TemporaryDirectory(prefix='hdmi-pg-reference-') as t:
 t=pathlib.Path(t)
 for case in ['tmux-pin1-ordinary','ltc-pin-functions-swapped','bottom-not-mirrored','wrong-ep-axis']:
  r=copy.deepcopy(ldo if case.startswith('bottom') else ref);flags=['--ldo-trial'] if case.startswith('bottom') else []
  if case=='tmux-pin1-ordinary':
   q=next(q for q in r if q['type']=='pcb_smtpad' and q['pcb_smtpad_id']=='pcb_smtpad_pgref_REF_TMUX1511_0');q['x']=4.2;q['width']=.6
  elif case=='ltc-pin-functions-swapped':
   q=next(q for q in r if q['type']=='source_port' and q['source_port_id']=='source_port_pgref_REF_LTC2962_1');q['name']='V1'
  elif case=='bottom-not-mirrored':
   for q in r:
    if q['type']=='pcb_smtpad' and q['pcb_component_id']=='pcb_component_advpg_U_ADV_1V8':q['x']=46-q['x']
  else:
   q=next(q for q in r if q['type']=='pcb_smtpad' and q['pcb_smtpad_id']=='pcb_smtpad_pgref_REF_LT3045_10');q['width'],q['height']=q['height'],q['width']
  f=t/(case+'.json');o=t/(case+'-report.json');f.write_text(json.dumps(r));z=subprocess.run([sys.executable,str(p/'check-primary.py'),str(f),str(o),*flags],capture_output=True,text=True);report=json.loads(o.read_bytes());reports.append(dict(case=case,returncode=z.returncode,detected=z.returncode==1 and not report['passed'],errors=report['errors']))
out=dict(scope=__doc__,controls=reports,allRejected=all(q['detected'] for q in reports),manufacturingApproval=False);(p/'negative-controls.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'allRejected':out['allRejected'],'cases':len(reports)}));raise SystemExit(not out['allRejected'])
