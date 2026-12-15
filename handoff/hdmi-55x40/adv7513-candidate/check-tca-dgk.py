#!/usr/bin/env python3
"""Independent TI DGK0008A bottom land/source/port/paste contract, not whole-board approval."""
import argparse,copy,gzip,hashlib,json,math
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('output',type=Path);a=p.parse_args();raw=gzip.decompress(a.native.read_bytes());r=json.loads(raw)
def check(r):
 sc=next(q for q in r if q['type']=='source_component' and q['name']=='U_CARRIER_I2C');assert sc['manufacturer_part_number']=='TCA9517DGKR';assert not sc.get('supplier_part_numbers'),'Old SOIC supplier code must not survive repack';c=next(q for q in r if q['type']=='pcb_component' and q['source_component_id']==sc['source_component_id']);cid=c['pcb_component_id'];assert c['layer']=='bottom' and c['rotation']==0 and c['pin1_location']=='rightside_top';x,y=c['center']['x'],c['center']['y'];ports={q['source_port_id']:q for q in r if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in r if q['type']=='pcb_port'};names={q['subcircuit_connectivity_map_key']:q['name'] for q in r if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key')};expected={1:'GPIO_IO',2:'SCL0',3:'SDA0',4:'GND',5:'RUN_PG',6:'SDA0_OUT',7:'SCL0_OUT',8:'CARRIER_3V3_LIMITED'};pads=[q for q in r if q['type']=='pcb_smtpad' and q['pcb_component_id']==cid];assert len(pads)==8;seen=set();rows=[]
 for q in pads:
  po=pp[q['pcb_port_id']];sp=ports[po['source_port_id']];pin=sp['pin_number'];assert pin not in seen;seen.add(pin);assert names[sp['subcircuit_connectivity_map_key']]==expected[pin];wantx=x+(2.2 if pin<=4 else -2.2);wanty=y+({1:.975,2:.325,3:-.325,4:-.975,5:-.975,6:-.325,7:.325,8:.975}[pin]);assert math.isclose(q['x'],wantx,abs_tol=1e-9) and math.isclose(q['y'],wanty,abs_tol=1e-9);assert q['shape']=='rect' and q['layer']=='bottom' and q['width']==1.4 and q['height']==.45 and q['soldermask_margin']==.025;assert po['x']==q['x'] and po['y']==q['y'] and po['layers']==['bottom'];paste=[z for z in r if z['type']=='pcb_solder_paste' and z.get('pcb_smtpad_id')==q['pcb_smtpad_id']];assert len(paste)==1;z=paste[0];assert z['pcb_component_id']==cid and z['x']==q['x'] and z['y']==q['y'] and z['width']==1.4 and z['height']==.45 and z['layer']=='bottom';rows.append(dict(pin=pin,net=expected[pin],pad=q['pcb_smtpad_id'],x=q['x'],y=q['y']))
 assert seen==set(range(1,9));return rows
rows=check(r);negative=[]
for test in ['landShift','pinSourceSwap','wrongOrderCode']:
 v=copy.deepcopy(r)
 if test=='landShift':next(q for q in v if q['type']=='pcb_smtpad' and q['pcb_component_id']=='pcb_component_174')['x']+=.05
 elif test=='pinSourceSwap':
  pp=[q for q in v if q['type']=='pcb_port' and q['pcb_component_id']=='pcb_component_174'];pp[0]['source_port_id'],pp[1]['source_port_id']=pp[1]['source_port_id'],pp[0]['source_port_id']
 else:next(q for q in v if q['type']=='source_component' and q['name']=='U_CARRIER_I2C')['manufacturer_part_number']='TCA9517DR'
 rejected=False
 try:check(v)
 except AssertionError:rejected=True
 assert rejected;negative.append(dict(test=test,rejected=True))
receipt=dict(nativeSha256=hashlib.sha256(raw).hexdigest(),checkerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),primarySourceUrl='https://www.ti.com/lit/ds/symlink/tca9517.pdf',primaryPdfSha256='3affd28ba6c0ba3abf3bc58481efcd6518738b2d3d3547e1267508747b1681cd',drawing='DGK0008A,4214862/A04/2023',landAndSourcePortPasteContractPassed=True,bottomMirroringPassed=True,pinNets=rows,negativeControls=negative,maskPasteNominalOnly=True,tiR05RoundedLandCornerNotImplemented=True,physicalMatingHeightWarpageQualified=False,wholeBoardDrcPassed=False,manufacturingHold=True);a.output.write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k not in ['pinNets']},indent=2))
