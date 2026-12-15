#!/usr/bin/env python3
"""Independent primary pin-map and land-dimension reference-coupon check."""
import json,pathlib,hashlib,argparse
p=argparse.ArgumentParser();p.add_argument('input',type=pathlib.Path);p.add_argument('report',type=pathlib.Path);a=p.parse_args();c=json.loads(a.input.read_bytes());errors=[];checks=0
src={q['source_component_id']:q for q in c if q['type']=='source_component'};sp={q['source_port_id']:q for q in c if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in c if q['type']=='pcb_port'}
func=['IN','IN','IN','VIOC','EN_UV','PG','ILIM','PGFB','SET','GND','GND','OUTS','OUT','OUT','EP_GND']
# Physical pin coordinates transcribed from TOPVIEW p7 rotated90CCW;
# bottom artwork must mirror only X from that top-view frame.
coordinates={1:(-1.5,-1.45),2:(-1,-1.45),3:(-.5,-1.45),4:(0,-1.45),5:(.5,-1.45),6:(1,-1.45),7:(1.5,-1.45),8:(1.5,1.45),9:(1,1.45),10:(.5,1.45),11:(0,1.45),12:(-.5,1.45),13:(-1,1.45),14:(-1.5,1.45),15:(0,0)}
def check(ok,msg):
 global checks
 checks+=1
 if not ok:errors.append(msg)
pcs=[q for q in c if q['type']=='pcb_component'];check(len(pcs)==2,'component count')
for pc in pcs:
 name=src[pc['source_component_id']]['name'];side='top' if name=='U_LT_TOP' else 'bottom';cx=-5 if side=='top' else 5;cid=pc['pcb_component_id'];sid=pc['source_component_id'];check(src[sid]['manufacturer_part_number']=='LT3041ADE#TRPBF',name+' exact MPN');check(pc['layer']==side and pc['rotation']==0,name+' side/rotation');check(pc['center']==dict(x=cx,y=0),name+' center');check((pc['width'],pc['height'])==(4.1,3.1),name+' max body')
 pads=[q for q in c if q['type']=='pcb_smtpad' and q['pcb_component_id']==cid];check(len(pads)==15,name+' pad count');pins=[]
 for q in pads:
  port=pp[q['pcb_port_id']];source=sp[port['source_port_id']];pin=int(source['pin_number']);pins.append(pin);check(1<=pin<=15,name+' pin range')
  if not 1<=pin<=15:continue
  dx,dy=coordinates[pin];x=cx+(-dx if side=='bottom' else dx);check(max(abs(q['x']-x),abs(q['y']-dy))<1e-9,name+' pin'+str(pin)+' top/bottom position');check((q['width'],q['height'])==((3.3,1.7) if pin==15 else (.25,.7)),name+' pin'+str(pin)+' land size');check(q['shape']=='rect' and q['layer']==side,name+' shape/side');check(source['source_component_id']==sid and port['pcb_component_id']==cid and source['name']==func[pin-1],name+' pin'+str(pin)+' source function/binding');check(port['x']==q['x'] and port['y']==q['y'],name+' port-to-pad registration')
 check(sorted(pins)==list(range(1,16)),name+' unique pin coverage')
r=dict(inputSha256=hashlib.sha256(a.input.read_bytes()).hexdigest(),checkerSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),scope=__doc__,checks=checks,errors=errors,passed=not errors,manufacturingApproval=False,fullNativePassed=False);a.report.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(dict(passed=not errors,checks=checks,errorCount=len(errors))));raise SystemExit(bool(errors))
