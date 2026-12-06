"""Build a separate UNROUTED complete65pad HDMI component and logical nets.
Retain all18existing signalpads and originalCu exactly. This stage is expected
open pending regulator/control/return/decoupling/DDC/ESD circuitry and routing.
"""
from pathlib import Path
from collections import defaultdict
import json,shutil,hashlib,copy
D=Path('/workspace/cm4-hdmi-preserved');B=D/'models/cm4-3v3-full65-bridge';M=D/'models/hdmi-full65-unrouted';T=Path('/tmp/cm4-hdmi-preserved-models/hdmi-full65-unrouted');T.mkdir(parents=True,exist_ok=True);assert not M.exists();M.symlink_to(T,target_is_directory=True);(M/'dist').mkdir(exist_ok=True);raw=(B/'dist/module.circuit.json').read_bytes();base=json.loads(raw);cj=list(base);plan=json.loads((B/'plan.json').read_text());routes=json.loads((B/'routes.json').read_text());fixture=json.loads((D/'hdmi-full65-footprint-candidate.json').read_text());oldPart=next(p for p in plan['parts'] if p['name']=='U_HDMI');chip=copy.deepcopy(oldPart);chip['part']='IT66121FN';chip['package']='QFN64_9x9_pitch0.5_EP3.8_CANDIDATE';chip['footprintQualification']='All65physicalpads; land/mask/paste/assembly review pending';plan['parts'][plan['parts'].index(oldPart)]=chip
sc={q['source_component_id']:q['name'] for q in cj if q['type']=='source_component'};sid=next(k for k,v in sc.items() if v=='U_HDMI');pid=next(q['pcb_component_id'] for q in cj if q['type']=='pcb_component' and q.get('source_component_id')==sid);ports=[q for q in cj if q['type']=='source_port'];portByRef={}
for p in ports:
 for hint in [p['name']]+p.get('port_hints',[]):portByRef[sc[p['source_component_id']]+'.'+hint]=p['source_port_id']
netByName={q['name']:q['source_net_id'] for q in cj if q['type']=='source_net'};sub='subcircuit_source_group_1';added=[];links=[];nc=[]
def netId(name):
 if name not in netByName:
  nid='HDMI_FULL_NET_'+name;netByName[name]=nid;cj.append(dict(type='source_net',source_net_id=nid,name=name,member_source_group_ids=[],is_ground=name=='GND',is_power=name in ['HDMI_1V2','VDD_3V3','GPIO_IO'],is_positive_voltage_source=name in ['HDMI_1V2','VDD_3V3','GPIO_IO'],subcircuit_id=sub))
 return netByName[name]
def assigned(i):
 if 'pin'+str(i) in oldPart['nets']:return oldPart['nets']['pin'+str(i)]
 if i in [1,34]:return 'GPIO_IO'
 if i in [8,18,23,28,35,56]:return 'HDMI_1V2'
 if i in [9,13,19]:return 'VDD_3V3'
 return {10:'NC:U_HDMI.pin10',11:'HDMI_HOST_SDA',12:'HDMI_HOST_SCL',14:'HDMI0_HOTPLUG',15:'HDMI0_SDA',16:'HDMI0_SCL',17:'NC:U_HDMI.pin17',20:'HDMI_REXT',31:'HDMI_ENTEST',33:'HDMI_RESET_N'}.get(i,'GND')
for p in fixture['pads']:
 i=p['pin'];name='pin'+str(i);net=assigned(i);chip['nets'][name]=net
 if p['existingPhysicalPadRetained']:spid=portByRef['U_HDMI.'+name]
 else:
  spid='HDMI_FULL_'+name;ppid=spid+'_pcb';padid=spid+'_pad';cj.extend([dict(type='source_port',source_port_id=spid,source_component_id=sid,name=name,pin_number=i,port_hints=[name,str(i),p['name']],subcircuit_id=sub),dict(type='pcb_port',pcb_port_id=ppid,source_port_id=spid,pcb_component_id=pid,x=p['x']+50.2,y=p['y']-17,layers=['top']),dict(type='pcb_smtpad',pcb_smtpad_id=padid,pcb_component_id=pid,pcb_port_id=ppid,x=p['x']+50.2,y=p['y']-17,width=p['width'],height=p['height'],shape='rect',layer='top',is_covered_with_solder_mask=False)]);portByRef['U_HDMI.'+name]=spid;added.append(padid)
 if net.startswith('NC:'):nc.append(i);continue
 # Explicit logical connection for every activepin. This never substitutes
 # for physical Cu: native checker is expected to report unconnected newpads.
 connected=[spid];anchor=None
 if net=='HDMI_LCD_PCLK':anchor=portByRef['R_LCD_CLK.pin2']
 elif net in oldPart['nets'].values():
  balls=[b for b,n in plan['ballNet'].items() if n==net]
  if balls:
   assert len(balls)==1;anchor=portByRef[balls[0]]
  elif routes['nets'].get(net,{}).get('conn')=='J2':anchor=portByRef['J2.'+routes['nets'][net]['pin']]
 if anchor:connected.append(anchor)
 tid='HDMI_FULL_SCHEMATIC_'+name;cj.append(dict(type='source_trace',source_trace_id=tid,connected_source_port_ids=connected,connected_source_net_ids=[netId(net)],subcircuit_id=sub,display_name='U_HDMI.'+name+' to '+net));links.append(dict(pin=i,net=net,sourcePort=spid,anchorSourcePort=anchor,sourceTrace=tid))
assert len(chip['nets'])==65 and len(added)==47
for q in base:
 if q['type'] in ['pcb_trace','pcb_via','pcb_smtpad']:assert q in cj,'Existing hardCu changed'
for p in fixture['pads']:
 if p['existingPhysicalPadRetained']:assert next(q for q in cj if q.get('pcb_smtpad_id')==p['existingPcbSmtpadId'])==next(q for q in base if q.get('pcb_smtpad_id')==p['existingPcbSmtpadId'])
(M/'dist/module.circuit.json').write_text(json.dumps(cj));(M/'plan.json').write_text(json.dumps(plan));(M/'routes.json').write_text(json.dumps(routes));(M/'pours.json').symlink_to((B/'pours.json').resolve())
for n in ['check-rendered-connectivity.py','check-locked-routing-feasibility.py','check-rail-drop.py','clock-bridge-integration.json']:shutil.copy2(B/n,M/n)
for n in ['cm4','ddr','frozen-inputs']:shutil.copytree(B/n,M/n,dirs_exist_ok=True)
r=dict(status='UNROUTED fullpart stage, not accepted/fabrication-ready',base=str(B),baseCircuitSha256=hashlib.sha256(raw).hexdigest(),existing18SignalPadsRetained=True,newPads=added,activePinLogicalLinks=links,intentionallyUnconnectedPins=nc,physicalPins=65,pending='ActualGND/IO/3.3/1.2/REXT/ENTEST/reset/host/DDC/HPD/ESD/decoupling circuitry and routes, allqualification gates');(M/'full65-integration.json').write_text(json.dumps(r,indent=2));print('Integrated65physicalpins,47newpads and63activepin logiclinks. SeparateUNROUTED model; originalCu retained.',flush=True)
