#!/usr/bin/env python3
"""Native CAD fragment for reserved ADV dedicated-power region; not a routed board."""
import json,pathlib,hashlib,argparse
parser=argparse.ArgumentParser();parser.add_argument('--translate-x',type=float,default=47.0);parser.add_argument('--translate-y',type=float,default=11.5);args=parser.parse_args()
out=pathlib.Path(__file__).parent;records=[];ports={};positions={};nets={};scid='subcircuit_source_group_1';gid='pcb_group_0'
for name in ['GND','CM4_3V3','ADV_1V8_RAW','ADV_1V8_FB']:
 nets[name]='source_net_adv_power_'+name;records.append(dict(type='source_net',source_net_id=nets[name],name=name,subcircuit_id=scid,subcircuit_connectivity_map_key='adv_power_'+name))
def component(name,mpn,center,pads,cap=None,res=None,body=None,rotation=0):
 src='source_component_adv_power_'+name;pcb='pcb_component_adv_power_'+name
 d=dict(type='source_component',source_component_id=src,name=name,ftype='simple_capacitor' if cap else 'simple_resistor' if res else 'simple_chip',manufacturer_part_number=mpn)
 if cap:d.update(capacitance=cap,display_capacitance='10uF')
 if res:d.update(resistance=res,display_resistance=str(res)+'Ω')
 records.append(d);records.append(dict(type='pcb_component',pcb_component_id=pcb,source_component_id=src,center=dict(x=center[0],y=center[1]),footprint_origin=dict(x=center[0],y=center[1]),width=body[0],height=body[1],layer='bottom',rotation=rotation,subcircuit_id=scid,pcb_group_id=gid,do_not_place=False))
 for num,func,dx,dy,w,h,net in pads:
  suffix=name+'_'+str(num);port='source_port_adv_power_'+suffix;pp='pcb_port_adv_power_'+suffix;pad='pcb_smtpad_adv_power_'+suffix;x=center[0]+dx;y=center[1]+dy
  sp=dict(type='source_port',source_port_id=port,source_component_id=src,pin_number=num,name=func,port_hints=['pin'+str(num),func],subcircuit_id=scid)
  if net:sp['subcircuit_connectivity_map_key']='adv_power_'+net
  records.extend([sp,dict(type='pcb_port',pcb_port_id=pp,source_port_id=port,pcb_component_id=pcb,x=x,y=y,layers=['bottom'],subcircuit_id=scid,pcb_group_id=gid),dict(type='pcb_smtpad',pcb_smtpad_id=pad,pcb_port_id=pp,pcb_component_id=pcb,x=x,y=y,width=w,height=h,shape='rect',layer='bottom',port_hints=['pin'+str(num)],is_covered_with_solder_mask=False,subcircuit_id=scid,pcb_group_id=gid),dict(type='pcb_solder_paste',pcb_solder_paste_id='paste_adv_power_'+suffix,pcb_smtpad_id=pad,pcb_component_id=pcb,x=x,y=y,width=w*.7,height=h*.7,shape='rect',layer='bottom')])
  ports[(name,num)]=port;positions[(name,num)]=(x,y)
  if net:records.append(dict(type='source_trace',source_trace_id='source_trace_adv_power_'+suffix,connected_source_port_ids=[port],connected_source_net_ids=[nets[net]],subcircuit_id=scid,subcircuit_connectivity_map_key='adv_power_'+net))
component('U_ADV_1V8','TLV75801PDRVR',(-24,-11.5),[(1,'OUT',.975,.65,.45,.3,'ADV_1V8_RAW'),(2,'FB',.975,0,.45,.3,'ADV_1V8_FB'),(3,'GND',.975,-.65,.45,.3,'GND'),(4,'EN',-.975,-.65,.45,.3,'CM4_3V3'),(5,'DNC',-.975,0,.45,.3,None),(6,'IN',-.975,.65,.45,.3,'CM4_3V3'),(7,'EP',0,0,1,1.6,'GND')],body=(2.2,2.2))
component('C_ADV_1V8_IN','CL10K106MP8NRWC',(-24,-13.7),[(1,'pin1',-.700024,0,.7999984,.8999982,'CM4_3V3'),(2,'pin2',.700024,0,.7999984,.8999982,'GND')],cap=10e-6,body=(1.8,1),rotation=180)
component('C_ADV_1V8_OUT','CL10K106MP8NRWC',(-24,-9.3),[(1,'pin1',.700024,0,.7999984,.8999982,'ADV_1V8_RAW'),(2,'pin2',-.700024,0,.7999984,.8999982,'GND')],cap=10e-6,body=(1.8,1))
component('R_ADV_FB_UP','TNPW040224K9BEED',(-22.05,-10.2),[(1,'pin1',-.5,0,.5,.6,'ADV_1V8_RAW'),(2,'pin2',.5,0,.5,.6,'ADV_1V8_FB')],res=24900,body=(1.05,.55),rotation=180)
component('R_ADV_FB_DN','TNPW040210K9BEED',(-22.05,-12.8),[(1,'pin1',.5,0,.5,.6,'ADV_1V8_FB'),(2,'pin2',-.5,0,.5,.6,'GND')],res=10900,body=(1.05,.55))
# Local routes are explicit. Integration must bind global CM4_3V3/GND and all loads,
# then audit foreign copper, clearances, return paths, capacitance and power corners.
def trace(name,net,points,width=.15):
 records.append(dict(type='pcb_trace',pcb_trace_id='pcb_trace_adv_power_'+name,net_name=net,route=[dict(route_type='wire',x=x,y=y,width=width,layer='bottom') for x,y in points],subcircuit_id=scid,pcb_group_id=gid))
trace('fb','ADV_1V8_FB',[positions['R_ADV_FB_UP',2],positions['R_ADV_FB_DN',1]],.1)
trace('fb_tap','ADV_1V8_FB',[positions['U_ADV_1V8',2],(-21.55,-11.5)],.1)
trace('divider_out','ADV_1V8_RAW',[positions['U_ADV_1V8',1],positions['R_ADV_FB_UP',1]],.15)
trace('out_cap','ADV_1V8_RAW',[positions['U_ADV_1V8',1],positions['C_ADV_1V8_OUT',1]],.3)
trace('input_enable','CM4_3V3',[positions['U_ADV_1V8',6],(-25.425,-10.85),(-25.425,-12.15),positions['U_ADV_1V8',4]],.2)
trace('input_cap','CM4_3V3',[positions['U_ADV_1V8',4],positions['C_ADV_1V8_IN',1]],.3)
for key in [('C_ADV_1V8_IN',2),('C_ADV_1V8_OUT',2),('R_ADV_FB_DN',2),('U_ADV_1V8',3)]:trace('ground_'+key[0]+'_'+str(key[1]),'GND',[positions[key],positions['U_ADV_1V8',7]],.2)
if args.translate_x or args.translate_y:
 for record in records:
  for key in ['center','footprint_origin']:
   if key in record:record[key]['x']+=args.translate_x;record[key]['y']+=args.translate_y
  if 'x' in record:record['x']+=args.translate_x;record['y']+=args.translate_y
  for point in record.get('route',[]):point['x']+=args.translate_x;point['y']+=args.translate_y
raw=json.dumps(records,separators=(',',':')).encode();(out/'power-cluster.fragment.json').write_bytes(raw)
contract=dict(fragmentSha256=hashlib.sha256(raw).hexdigest(),regionMm=[-26.75+args.translate_x,-21.25+args.translate_x,-14.5+args.translate_y,-8.5+args.translate_y],layer='bottom',view='Coordinates as viewed through board from top; bottom pin locations explicitly mirrored.',input='CM4_3V3',output='ADV_1V8_RAW',ground='GND',nominalOutputV=.55*(1+24900/10900),loadBudgetA=.270,powerGoodPinAvailable=False,requiresRemovalOfOldGpio1V8Feature=True,requiresRebindingExistingGlobalNetIDs=True,requiresFullBoardRoutingAndChecks=True,manufacturingReady=False,notes=['No PG output; OE/reset control needs external rail evidence/monitoring and Ioff sequencing review.','X7R(S) capacitor family temperature125C verified; bias/temp/aging Ceff and procurement still unqualified.','This fragment is not a complete board and has not passed full-board DRC.'])
(out/'power-cluster.contract.json').write_text(json.dumps(contract,indent=2)+'\n');print(json.dumps(contract,indent=2))
