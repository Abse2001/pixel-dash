#!/usr/bin/env python3
"""Mirror the two fitted TCA decouplers to short bottom-side local placements."""
import argparse,copy,gzip,hashlib,importlib.util,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('output',type=Path);p.add_argument('--a-center',nargs=2,type=float,default=[21.9,-13.5]);p.add_argument('--b-center',nargs=2,type=float,default=[14.5,-13.7]);p.add_argument('--base-native',type=Path,default=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json'));a=p.parse_args();raw=gzip.decompress((a.directory/'native-floorplan.circuit.json.gz').read_bytes());r=json.loads(raw);sha=lambda b:hashlib.sha256(b).hexdigest();sc={q['source_component_id']:q['name'] for q in r if q['type']=='source_component'};targets={'C_I2C_A':a.a_center,'C_I2C_B':a.b_center};old=copy.deepcopy(r);changed=[];ids=[]
for ref,target in targets.items():
 c=next(q for q in r if q['type']=='pcb_component' and sc[q['source_component_id']]==ref);assert c['layer']=='top';cid=c['pcb_component_id'];ids.append(cid);origin=copy.deepcopy(c['center'])
 for q in r:
  if q.get('pcb_component_id')!=cid:continue
  changed.append(dict(type=q['type'],id=q.get(q['type']+'_id')))
  for k in ['center','footprint_origin','position']:
   if isinstance(q.get(k),dict) and 'x' in q[k]:q[k]['x']=target[0]-(q[k]['x']-origin['x']);q[k]['y']=target[1]+q[k]['y']-origin['y']
  if 'x' in q and 'y' in q:q['x']=target[0]-(q['x']-origin['x']);q['y']=target[1]+q['y']-origin['y']
  if 'layer' in q:q['layer']='bottom'
  if 'layers' in q:q['layers']=['bottom']
  if q['type']=='cad_component':q['rotation']['x']=180;q['position']['z']=-.5;q['rotation']['z']=-q['rotation']['z']
  if q['type']=='pcb_component':q['display_offset_x']=str(target[0]-50.2)+'mm';q['display_offset_y']=str(target[1]+17)+'mm'
assert all(u==v for u,v in zip(old,r) if u.get('pcb_component_id') not in ids)
ports={q['source_port_id']:q for q in r if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in r if q['type']=='pcb_port'};pc={q['pcb_component_id']:sc[q['source_component_id']] for q in r if q['type']=='pcb_component'};labels={q['subcircuit_connectivity_map_key']:q['name'] for q in r if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key')};pads=[q for q in json.loads((a.directory/'placed-pads.json').read_bytes()) if q['ref'] not in targets]
for q in r:
 if q['type']=='pcb_smtpad' and q['pcb_component_id'] in ids:
  po=ports[pp[q['pcb_port_id']]['source_port_id']];pads.append(dict(pcbSmtpadId=q['pcb_smtpad_id'],ref=pc[q['pcb_component_id']],pin=str(po['pin_number']),net=labels[po['subcircuit_connectivity_map_key']],layer=q['layer'],x=q['x'],y=q['y'],width=q['width'],height=q['height'],shape=q['shape']))
a.output.mkdir(parents=True,exist_ok=False);b=json.dumps(r,separators=(',',':')).encode();(a.output/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));(a.output/'placed-pads.json').write_text(json.dumps(pads,indent=2)+'\n');here=Path(__file__).resolve().parent;spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d);base=a.base_native.read_bytes();patch=d.create(base,b);assert d.restore(base,patch)==b;(a.output/'candidate.delta.json.gz').write_bytes(gzip.compress(d.encode(patch),mtime=0));receipt=dict(inputSha256=sha(raw),candidateSha256=sha(b),newCentersBottom=targets,changedRecords=changed,sourceAndAllOtherRecordsUnchanged=True,parts='Existing fitted CL05B104KO5NNNC100nF16VX7R0402, nominal/body/pin mapping preserved',localRoutesRequired=True,manufacturingHold=True);(a.output/'decoupler-move-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k!='changedRecords'},indent=2))
