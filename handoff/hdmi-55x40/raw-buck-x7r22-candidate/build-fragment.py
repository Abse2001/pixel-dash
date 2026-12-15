#!/usr/bin/env python3
"""Named raw-buck repair; preserves old six-part extraction separately, no routes."""
import pathlib,json,hashlib
root=pathlib.Path(__file__).parent
s=(root.parent/'carrier-ldo-closeout-candidate/build-fragment.py').read_text().split('# Existingaux')[0].replace('auxlt3041_','raw22_');exec(compile(s,'component-primitives','exec'))
original=(root.parent/'carrier-ldo-candidate/original-raw-buck.fragment.json').read_bytes();assert hashlib.sha256(original).hexdigest()=='4f26cfc8db359ef99f031e3155bc95deccc53805764b312c08955d1ddaf31288'
o=json.loads(original);sc={q['source_component_id']:q for q in o if q['type']=='source_component'};sp={q['source_port_id']:q for q in o if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in o if q['type']=='pcb_port'};nets={q['subcircuit_connectivity_map_key']:q['name'] for q in o if q['type']=='source_net'}
func={1:('EN','GPIO_IO'),2:('GND','GND'),3:('SW','SW_CM4_3V3'),4:('VIN','VIN_5V'),5:('FB','FB_CM4_3V3')}
# Exact source names below are recovered from original source, no invented aliases.
ic=next(q for q in o if q['type']=='pcb_component' and sc[q['source_component_id']]['name']=='U_CM4_3V3');pads=[]
for q in o:
 if q['type']=='pcb_smtpad' and q['pcb_component_id']==ic['pcb_component_id']:
  port=sp[pp[q['pcb_port_id']]['source_port_id']];pin=port['pin_number'];rail=nets[port['subcircuit_connectivity_map_key']];pads.append((pin,func[int(pin)][0],q['x']-ic['center']['x'],q['y']-ic['center']['y'],1.10,.60,rail))
comp('U_CM4_3V3','TLV62569DBVR',-17.3,11.6,'top',[2.25,3.55],pads)
# 180deg primary TOP pin-reference (legacy native metadata0 is not a CPL proof).
for q in records:
 if q['type']=='pcb_component':q['rotation']=180
lc=next(q for q in o if q['type']=='pcb_component' and sc[q['source_component_id']]['name']=='L_CM4_3V3');lp=[]
for q in o:
 if q['type']=='pcb_smtpad' and q['pcb_component_id']==lc['pcb_component_id']:
  port=sp[pp[q['pcb_port_id']]['source_port_id']];lp.append((port['pin_number'],port['name'],q['x']-lc['center']['x'],q['y']-lc['center']['y'],q['width'],q['height'],nets[port['subcircuit_connectivity_map_key']]))
comp('L_CM4_3V3','LQM2HPN2R2MG0L',-13.2,12.6,'top',[2.7,2.2],lp)
for q in records:
 if q['type']=='source_component' and q['name']=='L_CM4_3V3':q['ftype']='simple_inductor';q['inductance']=2.2e-6
# Resolve exact original passive port names/nets before constructing changed geometry.
def pn(name):
 c=next(q for q in sc.values() if q['name']==name);return {str(q['pin_number']):nets[q['subcircuit_connectivity_map_key']] for q in sp.values() if q['source_component_id']==c['source_component_id']}
for name,x,y,reverse in [('C_CM4_3V3_IN',-22.5,13.3,False),('C_CM4_3V3_OUT',-9.9,15.0,False)]:
 n=pn(name);dx=1.5 if reverse else -1.5
 comp(name,'CL31B226KPHNNNE',x,y,'top',[3.4,1.8],[(1,'1',dx,0,1.2,1.8,n['1']),(2,'2',-dx,0,1.2,1.8,n['2'])],'simple_capacitor',22e-6)
 for q in records:
  if q['type']=='pcb_component' and q['source_component_id']=='source_component_raw22_'+name:q['rotation']=180 if reverse else 0
for name,mpn,x,value in [('R_CM4_3V3_FB1','TNPW040216K2BEED',-21.5,16200),('R_CM4_3V3_FB2','TNPW04023K60BEED',-20.1,3600)]:
 n=pn(name);passive2(name,mpn,x,10.4,'top',n['1'],n['2'],value)
raw=json.dumps(records,separators=(',',':')).encode();(root/'raw22.fragment.json').write_bytes(raw)
owned=sorted(q['name'] for q in sc.values());precise=['U_CM4_3V3_PRECISE','L_CM4_3V3_PRECISE','C_PRECISE_IN_A','C_PRECISE_IN_B','C_PRECISE_OUT_A','C_PRECISE_OUT_B','C_PRECISE_OUT_C','C_PRECISE_FF','R_PRECISE_FB_UP','R_PRECISE_FB_DN'];(root/'retire-names.json').write_text(json.dumps(owned+precise,indent=2)+'\n')
contract=dict(name='RAW_BUCK_X7R22_REPAIR',fragmentSha256=hashlib.sha256(raw).hexdigest(),originalSixPartFragmentSha256=hashlib.sha256(original).hexdigest(),retireByNameBeforeInstall=owned+precise,parts=locations,sourcePortNetsPreserved=True,globalCopperCopied=False,allPasteOmitted=True,inductorLandsPreservedNotNewlyManufacturerQualified=True,primaryICOrientation180FromTopPinReference=True,physicalPass=False,manufacturingReady=False)
(root/'contract.json').write_text(json.dumps(contract,indent=2)+'\n');print(contract['fragmentSha256'])
