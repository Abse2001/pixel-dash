#!/usr/bin/env python3
"""Actual plotted nondefault-mask/shape/handedness counterexamples, not supplier-rule waivers."""
import argparse,copy,json,hashlib,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('v49_subset',type=Path);p.add_argument('node_modules',type=Path);p.add_argument('work',type=Path);p.add_argument('receipt',type=Path);a=p.parse_args();assert not a.work.exists();a.work.mkdir(parents=True);here=Path(__file__).parent;rows=json.loads(a.v49_subset.read_bytes());results=[]
def actual_cam(label,bad,diameter=None):
 d=a.work/label;d.mkdir();f=d/'input.circuit.json';f.write_text(json.dumps(bad,separators=(',',':')));cam=d/'cam';z=subprocess.run([str(a.node_modules/'.bin/bun'),str(here/'export-coupon.mjs'),str(f),str(cam),str(a.node_modules/'circuit-json-to-gerber/dist/index.js')],capture_output=True,text=True);assert z.returncode==0,(label,z.stderr);report=d/'cam-review.json';z=subprocess.run([sys.executable,str(here/'check-cam.py'),'v49',str(cam),str(report)],capture_output=True,text=True);q=json.loads(report.read_text());assert z.returncode==1 and not q['passed']and q['errors'],label
 if diameter is not None:assert q['observedCircleDiametersMm']['Mask']==[diameter] and q['observedCircleDiametersMm']['Cu']==[.25],label
 results.append(dict(case=label,actualConverterExitCode=0,actualCamCheckerExitCode=1,rejectionVerified=True,inputSha256=hashlib.sha256(f.read_bytes()).hexdigest(),reportSha256=hashlib.sha256(report.read_bytes()).hexdigest(),observedDiametersMm=q['observedCircleDiametersMm'],meaning='Explicit reference mismatch, not assertion smaller mask necessarily violates TI MAX'if diameter is not None else'Actual manufacturer-reference counterexample rejected'))
for label,value in [('mask-explicit-025',.025),('mask-field-omitted',None)]:
 bad=copy.deepcopy(rows)
 for q in bad:
  if q['type']!='pcb_smtpad':continue
  if value is None:q.pop('soldermask_margin')
  else:q['soldermask_margin']=value
 actual_cam(label,bad,.30 if value is not None else .25)
bad=copy.deepcopy(rows);pads={q['pcb_smtpad_id']:q for q in bad if q['type']=='pcb_smtpad'}
for q in bad:
 if q['type']=='pcb_solder_paste':
  pad=pads[q['pcb_smtpad_id']];q.pop('points');q.update(shape='circle',x=pad['x'],y=pad['y'],radius=.125)
actual_cam('circular-paste-legacy-counterexample',bad)
bad=copy.deepcopy(rows)
for q in bad:
 if q['type']=='pcb_solder_paste':
  pad=pads[q['pcb_smtpad_id']];q.pop('points');q.update(shape='rect',x=pad['x'],y=pad['y'],width=.25,height=.25)
actual_cam('square-corner-paste-counterexample',bad)
bad=copy.deepcopy(rows)
for q in bad:
 if q['type']in['pcb_port','pcb_smtpad']:q['x']=-35.2-q['x']
 if q['type']=='pcb_solder_paste':
  for pt in q['points']:pt['x']=-35.2-pt['x']
actual_cam('wrong-bottom-handedness',bad)
bad=copy.deepcopy(rows);q=copy.deepcopy(next(v for v in bad if v['type']=='pcb_smtpad'));q.update(pcb_smtpad_id='counterexample_G3',x=-17.275,y=-13.175);bad.append(q);actual_cam('invented-84th-G3-copper',bad)
semantic=[]
for label in ['swapped-A1-A6-labels','duplicate-software-pin-index']:
 bad=copy.deepcopy(rows);a1=next(q for q in bad if q['type']=='source_port'and q['name']=='A1');a6=next(q for q in bad if q['type']=='source_port'and q['name']=='A6')
 if label=='swapped-A1-A6-labels':a1['name'],a6['name']=a6['name'],a1['name']
 else:a6['pin_number']=a1['pin_number']
 d=a.work/label;d.mkdir();f=d/'input.circuit.json';f.write_text(json.dumps(bad,separators=(',',':')));report=d/'native-review.json';z=subprocess.run([sys.executable,str(here/'audit-subset.py'),'v49',str(f),str(report)],capture_output=True,text=True);q=json.loads(report.read_text());assert z.returncode==1 and not q['passed']and q['failures'];semantic.append(dict(case=label,actualNativeCheckerExitCode=1,rejectionVerified=True,inputSha256=hashlib.sha256(f.read_bytes()).hexdigest(),reportSha256=hashlib.sha256(report.read_bytes()).hexdigest()))
a.receipt.write_text(json.dumps(dict(sourceSubsetSha256=hashlib.sha256(a.v49_subset.read_bytes()).hexdigest(),checkerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),actualCamControls=results,sourceSemanticControls=semantic,allExpectedRejectionsVerified=True,explicit05MaskObservedDiameterMm=.35,explicit025ObservedDiameterMm=.30,omittedFieldObservedDiameterMm=.25,omittedFieldDoesNotDefaultTo025=True,noCurrentNativeECORequired=True,noNativeWritten=True,manufacturingApproval=False),indent=2)+'\n');print(json.dumps(dict(actualCamControls=len(results),sourceSemanticControls=len(semantic),allExpectedRejectionsVerified=True)))
