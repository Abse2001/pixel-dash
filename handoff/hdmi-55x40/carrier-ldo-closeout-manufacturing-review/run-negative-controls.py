#!/usr/bin/env python3
"""Meaningful wrong-pin/land and actual bad-paste converter controls, outside the native board."""
import argparse,copy,hashlib,importlib.util,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('tools',type=Path);p.add_argument('work',type=Path);a=p.parse_args();here=Path(__file__).resolve().parent;a.work.mkdir(parents=True,exist_ok=True);s=importlib.util.spec_from_file_location('overlay',here/'add-manufacturing.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);original=json.loads((here.parent/'carrier-ldo-closeout-candidate/replacement-power.fragment.json').read_bytes());golden=json.loads((here.parent/'lt3041-footprint-review/after.circuit.json').read_bytes());tests=[];cid=m.maps(original)['U_CARRIER_LDO']['pcb_component_id'];sid=m.maps(original)['U_CARRIER_LDO']['source_component_id']
for case in ['mirrored-pin-map','wrong-source-function','shifted-land']:
 r=copy.deepcopy(original)
 if case=='mirrored-pin-map':
  cx=m.maps(r)['U_CARRIER_LDO']['center']['x']
  for q in r:
   if q['type']=='pcb_smtpad' and q['pcb_component_id']==cid:q['x']=2*cx-q['x']
 elif case=='wrong-source-function':next(q for q in r if q['type']=='source_port' and q['source_component_id']==sid and q['pin_number']==1)['name']='OUT'
 else:next(q for q in r if q['type']=='pcb_smtpad' and q['pcb_component_id']==cid)['x']+=.01
 try:m.ldo_audit(r,golden);rejected=False
 except AssertionError:rejected=True
 tests.append({'case':case,'rejected':rejected})
for case in ['solid-LDO-EP','missing-RPW-split-window','wire-paste-added']:
 r=json.loads((here/'manufacturing-fragment.json').read_bytes());pc=m.maps(r)
 if case=='solid-LDO-EP':
  pad=next(q for q in r if q['type']=='pcb_smtpad' and q['pcb_component_id']==cid and q['port_hints']==['pin15']);r=[q for q in r if not(q['type']=='pcb_solder_paste' and q['pcb_smtpad_id']==pad['pcb_smtpad_id'])];r.append(dict(type='pcb_solder_paste',pcb_solder_paste_id='negative_solid_ep',pcb_component_id=cid,pcb_smtpad_id=pad['pcb_smtpad_id'],shape='rect',layer=pad['layer'],x=pad['x'],y=pad['y'],width=pad['width'],height=pad['height']))
 elif case=='missing-RPW-split-window':
  ec=pc['U_AUX_EFUSE']['pcb_component_id'];q=next(q for q in r if q['type']=='pcb_solder_paste' and q['pcb_component_id']==ec);r.remove(q)
 else:
  wc=pc['J_AUX_WIRE']['pcb_component_id'];pad=next(q for q in r if q['type']=='pcb_smtpad' and q['pcb_component_id']==wc);r.append(dict(type='pcb_solder_paste',pcb_solder_paste_id='negative_wire_paste',pcb_component_id=wc,pcb_smtpad_id=pad['pcb_smtpad_id'],shape='rect',layer=pad['layer'],x=pad['x'],y=pad['y'],width=pad['width'],height=pad['height']))
 work=a.work/case;work.mkdir(exist_ok=True);f=work/'negative.json';f.write_text(json.dumps(r,separators=(',',':')));cmd=[str(a.tools/'.bin/bun'),str(here/'export-fragment.mjs'),str(f),str(work/'artwork'),str(a.tools/'circuit-json-to-gerber/dist/index.js')];export=subprocess.run(cmd,capture_output=True,text=True);assert export.returncode==0,export.stderr
 cmd=[str(Path(__import__('sys').executable)),str(here/'check-cam.py'),str(here.parent/'carrier-ldo-closeout-candidate/replacement-power.fragment.json'),str(f),str(here/'before'),str(work/'artwork'),str(work/'cam.json')];cam=subprocess.run(cmd,capture_output=True,text=True);report=json.loads((work/'cam.json').read_bytes());tests.append({'case':case,'actualConverterExitCode':export.returncode,'camExitCode':cam.returncode,'inputSha256':hashlib.sha256(f.read_bytes()).hexdigest(),'rejected':cam.returncode==1 and not report['passed'],'errors':report['errors']})
result={'checkerSha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'tests':tests,'allControlsPassed':all(t['rejected'] for t in tests),'fullNativeModified':False,'manufacturingApproval':False};(here/'negative-controls.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'allControlsPassed':result['allControlsPassed'],'cases':len(tests)}));raise SystemExit(not result['allControlsPassed'])
