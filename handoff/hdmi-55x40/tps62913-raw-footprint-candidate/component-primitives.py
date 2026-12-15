#!/usr/bin/env python3
"""Editable native footprint/source fragments; no full-board copper or adoption."""
import json,pathlib,hashlib
records=[];locations={};nets={};sc='subcircuit_source_group_1';group='pcb_group_0'
def net(name):
 if name not in nets:
  nets[name]='source_net___PART_'+name
  records.append(dict(type='source_net',source_net_id=nets[name],name=name,subcircuit_id=sc,subcircuit_connectivity_map_key='__PART_'+name))
 return nets[name]
def comp(name,mpn,x,y,side,body,pads,kind='simple_chip',value=None):
 sid='source_component___PART_'+name;pid='pcb_component___PART_'+name
 src=dict(type='source_component',source_component_id=sid,name=name,ftype=kind,manufacturer_part_number=mpn)
 if kind=='simple_resistor':src['resistance']=value
 if kind=='simple_capacitor':src['capacitance']=value
 if kind=='simple_inductor':src['inductance']=value
 records.append(src);records.append(dict(type='pcb_component',pcb_component_id=pid,source_component_id=sid,center=dict(x=x,y=y),footprint_origin=dict(x=x,y=y),width=body[0],height=body[1],layer=side,rotation=0,subcircuit_id=sc,pcb_group_id=group,do_not_place=False))
 locations[name]=dict(centerMm=[x,y],side=side,bodyMaxMm=body,mpn=mpn)
 seen=set()
 for i,(pin,func,dx,dy,w,h,n) in enumerate(pads):
  # Bottom view is explicitly mirrored inX from manufacturer's top-view drawing.
  px=x+(-dx if side=='bottom' else dx);py=y+dy
  port='source_port___PART_'+name+'_'+str(pin);pp='pcb_port___PART_'+name+'_'+str(pin)
  if pin not in seen:
   d=dict(type='source_port',source_port_id=port,source_component_id=sid,pin_number=pin,name=func,port_hints=['pin'+str(pin),func],subcircuit_id=sc)
   if n:d['subcircuit_connectivity_map_key']='__PART_'+n
   records.extend([d,dict(type='pcb_port',pcb_port_id=pp,source_port_id=port,pcb_component_id=pid,x=px,y=py,layers=[side],subcircuit_id=sc,pcb_group_id=group)])
   if n:records.append(dict(type='source_trace',source_trace_id='source_trace___PART_'+name+'_'+str(pin),connected_source_port_ids=[port],connected_source_net_ids=[net(n)],subcircuit_id=sc,subcircuit_connectivity_map_key='__PART_'+n))
   seen.add(pin)
  padid='pcb_smtpad___PART_'+name+'_'+str(i)
  records.append(dict(type='pcb_smtpad',pcb_smtpad_id=padid,pcb_port_id=pp,pcb_component_id=pid,x=px,y=py,width=w,height=h,shape='rect',layer=side,port_hints=['pin'+str(pin)],is_covered_with_solder_mask=False,subcircuit_id=sc,pcb_group_id=group))
  # Engineering wire joints are hand-soldered, deliberately no stencil aperture.
def passive(name,mpn,x,y,side,n1,n2,value,cap=False,size='0402'):
 pitch,w,h,body=(.7,.8,.9,[1.8,1.0]) if size=='0603' else (.5,.5,.6,[1.05,.55])
 comp(name,mpn,x,y,side,body,[(1,'1',-pitch,0,w,h,n1),(2,'2',pitch,0,w,h,n2)],'simple_capacitor' if cap else 'simple_resistor',value)
def passive2(name,mpn,x,y,side,n1,n2,value,size='0402',cap=False,vertical=False):
 if cap and size=='1206':pitch,w,h,body=1.50,1.20,1.80,[3.4,1.8]
 elif cap and size=='0603':pitch,w,h,body=.70,.80,.90,[1.8,1.0]
 elif cap and size=='0805':pitch,w,h,body=1.05,1.20,1.40,[2.2,1.45]
 elif size=='0805':pitch,w,h,body=.95,.90,1.45,[2.1,1.4]
 elif size=='0603':pitch,w,h,body=.80,.90,1.00,[1.6,.95]
 else:pitch,w,h,body=.475,.55,.60,[1.05,.55]
 if vertical:
  pads=[(1,'1',0,pitch,h,w,n1),(2,'2',0,-pitch,h,w,n2)];body=body[::-1]
 else:pads=[(1,'1',-pitch,0,w,h,n1),(2,'2',pitch,0,w,h,n2)]
 comp(name,mpn,x,y,side,body,pads,'simple_capacitor' if cap else 'simple_resistor',value)
