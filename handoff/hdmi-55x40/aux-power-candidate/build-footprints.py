#!/usr/bin/env python3
"""Editable native footprint/source fragments; no full-board copper or adoption."""
import json,pathlib,hashlib
root=pathlib.Path(__file__).parent
records=[];locations={};nets={};sc='subcircuit_source_group_1';group='pcb_group_0'
def net(name):
 if name not in nets:
  nets[name]='source_net_aux300_'+name
  records.append(dict(type='source_net',source_net_id=nets[name],name=name,subcircuit_id=sc,subcircuit_connectivity_map_key='aux300_'+name))
 return nets[name]
def comp(name,mpn,x,y,side,body,pads,kind='simple_chip',value=None):
 sid='source_component_aux300_'+name;pid='pcb_component_aux300_'+name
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
  port='source_port_aux300_'+name+'_'+str(pin);pp='pcb_port_aux300_'+name+'_'+str(pin)
  if pin not in seen:
   d=dict(type='source_port',source_port_id=port,source_component_id=sid,pin_number=pin,name=func,port_hints=['pin'+str(pin),func],subcircuit_id=sc)
   if n:d['subcircuit_connectivity_map_key']='aux300_'+n
   records.extend([d,dict(type='pcb_port',pcb_port_id=pp,source_port_id=port,pcb_component_id=pid,x=px,y=py,layers=[side],subcircuit_id=sc,pcb_group_id=group)])
   if n:records.append(dict(type='source_trace',source_trace_id='source_trace_aux300_'+name+'_'+str(pin),connected_source_port_ids=[port],connected_source_net_ids=[net(n)],subcircuit_id=sc,subcircuit_connectivity_map_key='aux300_'+n))
   seen.add(pin)
  padid='pcb_smtpad_aux300_'+name+'_'+str(i)
  records.append(dict(type='pcb_smtpad',pcb_smtpad_id=padid,pcb_port_id=pp,pcb_component_id=pid,x=px,y=py,width=w,height=h,shape='rect',layer=side,port_hints=['pin'+str(pin)],is_covered_with_solder_mask=False,subcircuit_id=sc,pcb_group_id=group))
  # Engineering wire joints are hand-soldered, deliberately no stencil aperture.
  if name!='J_AUX_WIRE':records.append(dict(type='pcb_solder_paste',pcb_solder_paste_id='paste_aux300_'+name+'_'+str(i),pcb_smtpad_id=padid,pcb_component_id=pid,x=px,y=py,width=w*.85,height=h*.85,shape='rect',layer=side))
def passive(name,mpn,x,y,side,n1,n2,value,cap=False,size='0402'):
 pitch,w,h,body=(.7,.8,.9,[1.8,1.0]) if size=='0603' else (.5,.5,.6,[1.05,.55])
 comp(name,mpn,x,y,side,body,[(1,'1',-pitch,0,w,h,n1),(2,'2',pitch,0,w,h,n2)],'simple_capacitor' if cap else 'simple_resistor',value)
# RPW0010A manufacturer4225183/A land pattern. FourL-shaped lands split
# into overlapping rectangles with the SAME pin/port, preserving full copper.
func={1:('EN_UVLO','AUX_UV'),2:('OVLO','AUX_OV'),3:('AUXOFF',None),4:('FLT',None),5:('IN','AUX5V_IN'),6:('OUT','VIN_5V'),7:('DVDT','AUX_DVDT'),8:('GND','GND'),9:('ILM','AUX_ILM'),10:('ITIMER',None)}
pads=[]
for pin,x,y,w,h in [(1,-.9,.7,.6,.3),(2,-.9,.225,.6,.25),(3,-.9,-.225,.6,.25),(4,-.9,-.7,.6,.3),(5,-.25,0,.3,2.4),(6,.25,0,.3,2.4),(7,.9,-.7,.6,.3),(8,.9,-.225,.6,.25),(9,.9,.225,.6,.25),(10,.9,.7,.6,.3),(1,-.725,.875,.25,.65),(4,-.725,-.875,.25,.65),(7,.725,-.875,.25,.65),(10,.725,.875,.25,.65)]:
 f,n=func[pin];pads.append((pin,f,x,y,w,h,n))
comp('U_AUX_EFUSE','TPS259470LRPWR',-23.4,-11.4,'bottom',[2.1,2.1],pads)
comp('J_AUX_WIRE','CUSTOM_2X20AWG_HAND_SOLDER_TERMINATION',-26,-11.3,'top',[1.8,4.6],[(1,'AUX_PLUS',0,-1.4,1.8,1.8,'AUX5V_IN'),(2,'AUX_RETURN',0,1.4,1.8,1.8,'GND')])
for name,y,n in [('C_AUX_IN',-13.5,'AUX5V_IN'),('C_AUX_OUT',-9.3,'VIN_5V')]:passive(name,'CL10K106MP8NRWC',-23.4,y,'bottom',n,'GND',10e-6,True,'0603')
for name,x,y,ohms,n1,n2 in [('R_AUX_UV_UP',-24,-13.5,402000,'AUX5V_IN','AUX_UV'),('R_AUX_UV_DN',-22.2,-13.5,140000,'AUX_UV','GND'),('R_AUX_OV_UP',-24,-12.3,402000,'AUX5V_IN','AUX_OV'),('R_AUX_OV_DN',-22.2,-12.3,118000,'AUX_OV','GND'),('R_AUX_ILM',-22.2,-11.1,1330,'AUX_ILM','GND')]:
 code={402000:'402K',140000:'140K',118000:'118K',1330:'1K33'}[ohms]
 passive(name,'TNPW0402'+code+'BETP',x,y,'top',n1,n2,ohms)
passive('C_AUX_DVDT','CL05B103KB5NNNC',-24,-11.1,'top','AUX_DVDT','GND',10e-9,True)
# Aggregate output limiterDBV0006A TI4214840/G land:1.1x.6,2.6mm span,.95pitch.
func={1:('IN','CM4_3V3'),2:('GND','GND'),3:('EN','GPIO_IO'),4:('FAULT',None),5:('ILIM','CARRIER_ILIM'),6:('OUT','CARRIER_3V3_LIMITED')}
pads=[]
for pin,x,y in [(1,-1.3,.95),(2,-1.3,0),(3,-1.3,-.95),(4,1.3,-.95),(5,1.3,0),(6,1.3,.95)]:
 f,n=func[pin];pads.append((pin,f,x,y,1.1,.6,n))
comp('U_CARRIER_LIMIT','TPS2553DBVR',-16.3,8.3,'bottom',[1.75,3.05],pads)
passive('R_CARRIER_ILIM','TNPW0402105KBETP',-13.3,8.3,'bottom','CARRIER_ILIM','GND',105000)
passive('C_CARRIER_LIMIT_IN','CL10K106MP8NRWC',-16.3,5.7,'bottom','CM4_3V3','GND',10e-6,True,'0603')
# Enable is a requiredexternalreviewedcontrol port, not silently wired high.
# DMQ0006A manufacturer4222645/E land. New regulator replacesTLV62569 entirely.
func={1:('EN','GPIO_IO'),2:('PG',None),3:('FB','CM4_FB3'),4:('GND','GND'),5:('SW','CM4_SW3'),6:('VIN','VIN_5V')}
pads=[]
for pin,x,y,w in [(1,-.65,.5,.6),(2,-.65,0,.6),(3,-.65,-.5,.6),(4,.45,-.5,1),(5,.45,0,1),(6,.45,.5,1)]:
 f,n=func[pin];pads.append((pin,f,x,y,w,.25 if pin<4 else .2,n))
comp('U_CM4_3V3_PRECISE','TPS62824ADMQR',-17.3,11.6,'top',[1.6,1.6],pads)
comp('L_CM4_3V3_PRECISE','TFM201610ALM-R47MTAA',-13.2,12.6,'top',[2.2,1.8],[(1,'SW',-.9,0,.6,1.6,'CM4_SW3'),(2,'OUT',.9,0,.6,1.6,'CM4_3V3')],'simple_inductor',.47e-6)
for name,x,y,n in [('C_PRECISE_IN_A',-18.8,13.8,'VIN_5V'),('C_PRECISE_IN_B',-16.1,13.8,'VIN_5V'),('C_PRECISE_OUT_A',-13.2,10.5,'CM4_3V3'),('C_PRECISE_OUT_B',-13.2,8.9,'CM4_3V3'),('C_PRECISE_OUT_C',-13.2,7.3,'CM4_3V3')]:passive(name,'CL10K106MP8NRWC',x,y,'top',n,'GND',10e-6,True,'0603')
passive('C_PRECISE_FF','GRM1555C1H332JA01D',-19.7,12.4,'top','CM4_3V3','CM4_FB3',3.3e-9,True)
passive('R_PRECISE_FB_UP','TNPW040216K2BYTP',-19.7,11.1,'top','CM4_3V3','CM4_FB3',16200)
passive('R_PRECISE_FB_DN','TNPW04023K57BYTP',-19.7,9.8,'top','CM4_FB3','GND',3570)
assert len({(q['type'],next((v for k,v in q.items() if k==q['type']+'_id'),'')) for q in records})==len(records)
raw=json.dumps(records,separators=(',',':')).encode();(root/'footprint-source-fragment.json').write_bytes(raw)
contract=dict(kind='UNROUTED_EDITABLE_FOOTPRINT_SOURCE_FRAGMENT',sha256=hashlib.sha256(raw).hexdigest(),fullNativeQualified=False,localCopperRouted=False,parts=locations,regions={'auxInputWestMm':[-26.9,-21.45,-14,-8.8],'outputLimiterMm':[-18.15,-12.55,5.2,9.825],'precisionBuckMm':[-20.45,-12,6.8,14.3]},requiresRebindingGlobalNetIds=True,customHarness='20AWG stranded tinned copper105C minimum insulation;3A continuous at actual installation; floating isolated5V source; hand-soldered1.8mm lands with external strain relief. Harness supplier/assembly not yet qualified.',assemblyExclusions=['J_AUX_WIRE has no paste/CPL procurement identity; handassembly customtermination','unrouted fragment is not a board/connectivitypass','no blanket native removals; explicit oldcomponent/net retirement required'],requiredCarrierOutputBinding={'J1.pin84':'CARRIER_3V3_LIMITED','J1.pin86':'CARRIER_3V3_LIMITED','J1.pin88':'ISOLATED_NC','J1.pin90':'ISOLATED_NC'},requiredCarrierInputIsolation=[77,79,81,83,85,87],controlInput='GPIO_IO enables buck andcarrierlimiter; moveexistingPG3sense tolimited3.3 andretainPG3->internal1.8->PG1->RUN_PG chain. See source-binding.json; startup/faultwaveformsrequired.')
(root/'footprint-contract.json').write_text(json.dumps(contract,indent=2)+'\n');print(json.dumps(contract,indent=2))
