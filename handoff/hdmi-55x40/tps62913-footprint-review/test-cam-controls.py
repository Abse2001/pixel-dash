#!/usr/bin/env python3
"""Export malformed physical coupons through the real converter and reject actual CAM."""
import argparse,json,hashlib,subprocess,copy,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('coupon',type=Path);p.add_argument('node_modules',type=Path);p.add_argument('work',type=Path);p.add_argument('receipt',type=Path);a=p.parse_args();assert not a.work.exists();a.work.mkdir(parents=True);here=Path(__file__).parent;r=json.loads(a.coupon.read_bytes());out=[]
def run(name,rows):
 d=a.work/name;d.mkdir();f=d/'input.circuit.json';f.write_text(json.dumps(rows,separators=(',',':')));cam=d/'cam';z=subprocess.run([str(a.node_modules/'.bin/bun'),str(here/'export-coupon.mjs'),str(f),str(cam),str(a.node_modules/'circuit-json-to-gerber/dist/index.js')],capture_output=True,text=True);assert z.returncode==0,(name,z.stderr);report=d/'cam-review.json';z=subprocess.run([sys.executable,str(here/'check-cam.py'),str(cam),str(report)],capture_output=True,text=True);q=json.loads(report.read_text());assert z.returncode==1 and not q['passed'] and q['errors'],name;out.append(dict(case=name,actualConverterExitCode=0,actualCamCheckerExitCode=1,rejectionVerified=True,inputSha256=hashlib.sha256(f.read_bytes()).hexdigest(),reportSha256=hashlib.sha256(report.read_bytes()).hexdigest(),errors=q['errors']))
bad=copy.deepcopy(r)
for q in bad:
 if q.get('pcb_component_id')!='pcb_RPU_BOTTOM':continue
 if q['type']in ['pcb_port','pcb_smtpad']:q['x']=8-q['x']
 if q['type']=='pcb_solder_paste':
  for pt in q['points']:pt['x']=8-pt['x']
run('bottom-not-mirrored',bad)
bad=copy.deepcopy(r)
for q in bad:
 if q['type'] not in ['pcb_port','pcb_smtpad','pcb_solder_paste']:continue
 key=q.get('pcb_smtpad_id',q.get('pcb_port_id',''));pin=int(key.rsplit('_',1)[1]);delta={1:-.25,2:-.25,3:-.25,4:-.25,5:-.25,6:-.25}.get(pin,0.)
 if 'y'in q:q['y']+=delta
 if 'points'in q:
  for pt in q['points']:pt['y']+=delta
run('incorrectly-centered-side-rows',bad)
bad=copy.deepcopy(r)
for q in bad:
 if q['type']=='pcb_smtpad':q.pop('corner_radius')
run('square-corner-copper',bad)
bad=copy.deepcopy(r);pad=copy.deepcopy(next(q for q in r if q['type']=='pcb_smtpad'and q['layer']=='top'));pad.update(pcb_smtpad_id='unexpected_EP11',x=-4.,y=0.,width=.5,height=.5);bad.append(pad);run('invented-separate-exposed-pad',bad)
bad=copy.deepcopy(r);bad.remove(next(q for q in bad if q['type']=='pcb_solder_paste' and q['layer']=='top'));run('omitted-paste-aperture',bad)
nativeControls=[]
for label in ['wrong-switch-function','duplicate-source-pin']:
 bad=copy.deepcopy(r);port=next(q for q in bad if q['type']=='source_port' and q['source_component_id']=='src_RPU_TOP' and q['pin_number']==2)
 if label=='wrong-switch-function':port['name']='VIN'
 else:port['pin_number']=1
 d=a.work/label;d.mkdir();f=d/'input.circuit.json';f.write_text(json.dumps(bad,separators=(',',':')));report=d/'native-review.json';z=subprocess.run([sys.executable,str(here/'audit-coupon.py'),str(f),str(report)],capture_output=True,text=True);q=json.loads(report.read_text());assert z.returncode==1 and not q['passed'] and q['failures'];nativeControls.append(dict(case=label,actualNativeCheckerExitCode=1,rejectionVerified=True,inputSha256=hashlib.sha256(f.read_bytes()).hexdigest(),reportSha256=hashlib.sha256(report.read_bytes()).hexdigest(),failures=q['failures']))
a.receipt.write_text(json.dumps(dict(inputSha256=hashlib.sha256(a.coupon.read_bytes()).hexdigest(),testScriptSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),controls=out,sourceSemanticControls=nativeControls,allActualCamRejectionsVerified=True,noNativeWritten=True,manufacturingApproval=False),indent=2)+'\n');print(json.dumps(dict(controls=len(out),sourceSemanticControls=len(nativeControls),allActualCamRejectionsVerified=True)))
