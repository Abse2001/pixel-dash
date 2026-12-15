#!/usr/bin/env python3
"""Manufacturer-derived library coupon, not a placed board or active architecture."""
import json,pathlib,hashlib,argparse
p=argparse.ArgumentParser();p.add_argument('output',type=pathlib.Path);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True);c=[];manufactured=[]
functions={1:'IN',2:'IN',3:'IN',4:'VIOC',5:'EN_UV',6:'PG',7:'ILIM',8:'PGFB',9:'SET',10:'GND',11:'GND',12:'OUTS',13:'OUT',14:'OUT',15:'EP_GND'}
# Figure3 TOPVIEW is rotated90CCW to the horizontal land-pattern frame.
# Figure98 BOTTOMVIEW pin1 bottom-right is mirrored to top pin1 bottom-left.
for name,side,cx in [('U_LT_TOP','top',-5.),('U_LT_BOTTOM','bottom',5.)]:
 sid='src_'+name;pid='pc_'+name;c.extend([dict(type='source_component',source_component_id=sid,name=name,ftype='simple_chip',manufacturer_part_number='LT3041ADE#TRPBF'),dict(type='pcb_component',pcb_component_id=pid,source_component_id=sid,center=dict(x=cx,y=0),footprint_origin=dict(x=cx,y=0),width=4.1,height=3.1,rotation=0,layer=side)])
 for pin in range(1,16):
  if pin<8:dx=-1.5+(pin-1)*.5;dy=-1.45;w,h=.25,.7
  elif pin<15:dx=1.5-(pin-8)*.5;dy=1.45;w,h=.25,.7
  else:dx=dy=0.;w,h=3.3,1.7
  x=cx+(-dx if side=='bottom' else dx);y=dy;sp=sid+'_pin'+str(pin);pp=pid+'_pin'+str(pin);pad='pad_'+name+'_'+str(pin)
  c.extend([dict(type='source_port',source_port_id=sp,source_component_id=sid,name=functions[pin],pin_number=pin,port_hints=['pin'+str(pin)]),dict(type='pcb_port',pcb_port_id=pp,source_port_id=sp,pcb_component_id=pid,x=x,y=y,layers=[side]),dict(type='pcb_smtpad',pcb_smtpad_id=pad,pcb_component_id=pid,pcb_port_id=pp,x=x,y=y,width=w,height=h,shape='rect',layer=side,port_hints=['pin'+str(pin)],is_covered_with_solder_mask=False)])
 for pin in range(1,16):
  pad=next(q for q in c if q['type']=='pcb_smtpad' and q['pcb_component_id']==pid and q['port_hints']==['pin'+str(pin)]);base=dict(type='pcb_solder_paste',pcb_component_id=pid,pcb_smtpad_id=pad['pcb_smtpad_id'],shape='rect',layer=side)
  if pin==15:
   for j,(dx,dy) in enumerate([(-.8,-.45),(-.8,.45),(.8,-.45),(.8,.45)]):manufactured.append(dict(base,pcb_solder_paste_id='paste_'+name+'_'+str(pin)+'_'+str(j),x=cx+dx,y=dy,width=1.35,height=.65))
  else:manufactured.append(dict(base,pcb_solder_paste_id='paste_'+name+'_'+str(pin),x=pad['x'],y=pad['y'],width=pad['width'],height=pad['height']))
(a.output/'before.circuit.json').write_text(json.dumps(c,separators=(',',':')))
for q in c:
 if q['type']=='pcb_smtpad':q['soldermask_margin']=.025
c.extend(manufactured);(a.output/'after.circuit.json').write_text(json.dumps(c,separators=(',',':')));print(json.dumps(dict(components=2,copperPads=30,pasteApertures=36,epCoverage=4*1.35*.65/(3.3*1.7),manufacturingApproval=False)))
