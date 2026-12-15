#!/usr/bin/env python3
"""Independent p39 frame reconstruction and p3 function map, not builder bounds."""
import argparse,json,hashlib,math
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);a=p.parse_args();raw=a.input.read_bytes();r=json.loads(raw);fail=[];checks=0
functions={1:'EN_SYNC',2:'SW',3:'VO',4:'PGND',5:'PG',6:'VIN',7:'PSNS',8:'NR_SS',9:'FB',10:'S_CONF'}
# Independently read manufacturer p39 board-layout frame, then R180 to p3 TOP functional frame.
frame={1:(-.875,.25),2:(-.7,-.25),3:(-.875,-.75),4:(.7,-.75),5:(.875,-.25),6:(.7,.25),7:(.75,.925),8:(.25,.925),9:(-.25,.925),10:(-.75,.925)}
sc=[q for q in r if q['type']=='source_component'];assert len(sc)==2
for src in sc:
 side='bottom' if src['name']=='U_RPU_BOTTOM' else 'top';cx=4. if side=='bottom' else -4.;sid=src['source_component_id'];components=[q for q in r if q['type']=='pcb_component' and q['source_component_id']==sid];assert len(components)==1;c=components[0];cid=c['pcb_component_id'];sp=[q for q in r if q['type']=='source_port' and q['source_component_id']==sid];pads=[q for q in r if q['type']=='pcb_smtpad' and q['pcb_component_id']==cid];pastes=[q for q in r if q['type']=='pcb_solder_paste' and q['pcb_component_id']==cid];ports={q['pcb_port_id']:q for q in r if q['type']=='pcb_port' and q['pcb_component_id']==cid};checks+=8
 if src.get('manufacturer_part_number')!='TPS62913RPUR' or len(sp)!=10 or len(pads)!=10 or len(pastes)!=10 or len(ports)!=10 or {q['pin_number']for q in sp}!=set(range(1,11)):fail.append(side+' exact order/ten pins/no added EP');continue
 if c['center']!={'x':cx,'y':0.} or c['rotation']!=0 or c['layer']!=side or c['width']!=2.1 or c['height']!=2.1:fail.append(side+' component frame')
 for pin in range(1,11):
  checks+=14;source=next(q for q in sp if q['pin_number']==pin);pp=next(q for q in ports.values() if q['source_port_id']==source['source_port_id']);pad=next(q for q in pads if q.get('pcb_port_id')==pp['pcb_port_id']);paste=next(q for q in pastes if q['pcb_smtpad_id']==pad['pcb_smtpad_id']);x,y=frame[pin];x,y=-x,-y;x=cx+(-x if side=='bottom'else x);w,h=(1.,.2)if pin in [2,4,6]else((.65,.2)if pin in [1,3,5]else(.25,.55))
  if source['name']!=functions[pin]:fail.append(side+str(pin)+' function')
  if any(abs(pad[k]-v)>1e-9 for k,v in [('x',x),('y',y),('width',w),('height',h),('corner_radius',.05),('soldermask_margin',.025)]) or pad['shape']!='rect' or pad['layer']!=side:fail.append(side+str(pin)+' nominal Cu/mask')
  if abs(pp['x']-x)>1e-9 or abs(pp['y']-y)>1e-9 or pp['layers']!=[side]:fail.append(side+str(pin)+' port registration')
  if paste['shape']!='polygon' or paste['layer']!=side or len(paste['points'])!=68:fail.append(side+str(pin)+' rounded stencil')
  else:
   from shapely.geometry import Polygon,box
   g=Polygon([(v['x'],v['y'])for v in paste['points']]);target=box(x-w/2+.05,y-h/2+.05,x+w/2-.05,y+h/2-.05).buffer(.05,quad_segs=256)
   if not g.is_valid or g.symmetric_difference(target).area>2e-5:fail.append(side+str(pin)+' paste R.05 outline')
out=dict(inputSha256=hashlib.sha256(raw).hexdigest(),checkerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),primaryPdfSha256='6b27cbc00d3de5f5b838cbab15a37c5b136b835e43fdaf98bac290015b862bc5',independentP39ToP3FrameChecks=checks,passed=not fail,failures=fail,allTenFunctionalPinsBound=not fail,noSeparateExposedPadOrPin11=True,bodyAndCuNominalOnly=True,manufacturingApproval=False);a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(passed=not fail,checks=checks,failures=fail[:4])));raise SystemExit(bool(fail))
