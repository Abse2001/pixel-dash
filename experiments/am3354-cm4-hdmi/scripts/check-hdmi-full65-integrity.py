"""Read-only complete component integrity; not complete circuit acceptance.
Checks real63pin source links, clock resistor separation and supply isolation,
plus65physical/source ports and exact retained18signalpads.
"""
from pathlib import Path
import json,hashlib
D=Path('/workspace/cm4-hdmi-preserved');M=D/'models/hdmi-full65-unrouted';B=D/'models/cm4-3v3-full65-bridge';cj=json.loads((M/'dist/module.circuit.json').read_text());base=json.loads((B/'dist/module.circuit.json').read_text());p=json.loads((M/'plan.json').read_text());chip=next(q for q in p['parts'] if q['name']=='U_HDMI');sc={q['source_component_id']:q['name'] for q in cj if q['type']=='source_component'};ports={q['source_port_id']:q for q in cj if q['type']=='source_port'};pcbports={q['pcb_port_id']:q for q in cj if q['type']=='pcb_port'};names={}
for q in ports.values():
 for hint in [q['name']]+q.get('port_hints',[]):names[sc[q['source_component_id']]+'.'+hint]=q['source_port_id']
hdmi=[q for q in ports.values() if sc[q['source_component_id']]=='U_HDMI'];assert len(hdmi)==65 and {int(q['name'][3:]) for q in hdmi}==set(range(1,66));pads=[q for q in cj if q['type']=='pcb_smtpad' and q.get('pcb_port_id') in pcbports and sc[ports[pcbports[q['pcb_port_id']]['source_port_id']]['source_component_id']]=='U_HDMI'];assert len(pads)==65;old={q['pcb_smtpad_id']:q for q in base if q['type']=='pcb_smtpad' and q.get('pcb_component_id')=='hdmi_lcd_projection_component'};assert len(old)==18 and all(q in pads for q in old.values());parent={}
def root(x):
 parent.setdefault(x,x)
 if parent[x]!=x:parent[x]=root(parent[x])
 return parent[x]
def join(a,b):parent[root(b)]=root(a)
netnodes={q['name']:q['source_net_id'] for q in cj if q['type']=='source_net'}
for q in cj:
 if q['type']!='source_trace':continue
 nodes=q.get('connected_source_port_ids',[])+['NET:'+n for n in q.get('connected_source_net_ids',[])]
 for n in nodes[1:]:join(nodes[0],n)
report=json.loads((M/'full65-integration.json').read_text());traces={q['source_trace_id']:q for q in cj if q['type']=='source_trace'}
for link in report['activePinLogicalLinks']:
 q=traces[link['sourceTrace']];assert root(link['sourcePort'])==root('NET:'+netnodes[link['net']])
 if link['anchorSourcePort']:assert root(link['sourcePort'])==root(link['anchorSourcePort'])
assert root(names['U_HDMI.pin51'])==root(names['R_LCD_CLK.pin2'])
assert root(names['U_HDMI.pin51'])!=root(names['R_LCD_CLK.pin1']),'Clock resistor bypassed in logicalnetlist'
assert len({root('NET:'+netnodes[n]) for n in ['GND','GPIO_IO','VDD_3V3','HDMI_1V2']})==4,'Power rails logically shorted'
assert {i for i in range(1,66) if chip['nets']['pin'+str(i)].startswith('NC:')}=={10,17}
r=dict(pass_=True,scope='FullHDMI component logical/physicalpin integrity only; missing supportingparts and unroutednets remain, no functionalhardware acceptance',sourcePinCount=65,physicalPadCount=65,retainedSignalPadsExact=18,activeLogicalPins=63,unusedOutputPins=[10,17],groundPins=[i for i in range(1,66) if chip['nets']['pin'+str(i)]=='GND'],clockSeriesResistorNotBypassed=True,supplyLogicalIsolation=True,circuitSha256=hashlib.sha256((M/'dist/module.circuit.json').read_bytes()).hexdigest());(M/'dist/full65-integrity.json').write_text(json.dumps(r,indent=2));print(json.dumps(r),flush=True)
