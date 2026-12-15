#!/usr/bin/env python3
"""Instantiate explicitly source-bound control packing poses, retaining actual failures."""
import argparse,collections,copy,gzip,hashlib,importlib.util,json,math
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('poses',type=Path);p.add_argument('output',type=Path);p.add_argument('--ldo2-center',nargs=2,type=float);p.add_argument('--base-native',type=Path,default=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json'));a=p.parse_args();raw=gzip.decompress((a.directory/'native-floorplan.circuit.json.gz').read_bytes());r=json.loads(raw);before=copy.deepcopy(r);sha=lambda b:hashlib.sha256(b).hexdigest();pack=json.loads(a.poses.read_bytes());assert pack['allRequestedPacked'];sc={q['source_component_id']:q['name'] for q in r if q['type']=='source_component'};pcs={q['pcb_component_id']:q for q in r if q['type']=='pcb_component'};poses={q['ref']:q for q in pack['selected']};assert len(poses)==11;changed=[];selected={k for k,q in pcs.items() if sc[q['source_component_id']] in poses};assert len(selected)==11
if a.ldo2_center:
 c=next(q for q in pcs.values() if sc[q['source_component_id']]=='C_PMIC_LDO2');selected.add(c['pcb_component_id']);poses['C_PMIC_LDO2']=dict(centerMm=a.ldo2_center,side=c['layer'],rotationDeg=c['rotation'])
def tr(v,fn,key=None):
 if key=='rotation':return copy.deepcopy(v)
 if isinstance(v,list):return [tr(x,fn) for x in v]
 if not isinstance(v,dict):return v
 z={k:tr(x,fn,k) for k,x in v.items()}
 if 'x' in v and 'y' in v:z['x'],z['y']=fn(v['x'],v['y'])
 return z
for cid in selected:
 c=copy.deepcopy(pcs[cid]);ref=sc[c['source_component_id']];pose=poses[ref];old=c['center'];cx,cy=pose['centerMm'];dr=(pose['rotationDeg']-c['rotation'])%360;co,si=round(math.cos(math.radians(dr))),round(math.sin(math.radians(dr)));mirror=pose['side']!=c['layer'];assert not mirror or c['layer']=='top';
 def point(x,y):
  x,y=x-old['x'],y-old['y'];x,y=co*x-si*y,si*x+co*y
  return cx+(-x if mirror else x),cy+y
 for i,q in enumerate(r):
  if q.get('pcb_component_id')!=cid:continue
  z=tr(q,point);changed.append(dict(type=q['type'],id=q.get(q['type']+'_id'),ref=ref))
  if 'layer' in q:z['layer']=pose['side']
  if 'layers' in q:z['layers']=[pose['side']]
  if q['type']=='pcb_component':
   z['rotation']=pose['rotationDeg'];z['display_offset_x']=str(cx-50.2)+'mm';z['display_offset_y']=str(cy+17)+'mm'
   if dr in [90,270]:z['width'],z['height']=q['height'],q['width']
  elif q['type']=='cad_component':z['rotation']['x']=180 if pose['side']=='bottom' else 0;z['rotation']['z']=(-pose['rotationDeg'] if mirror else pose['rotationDeg']);z['position']['z']=(-1 if pose['side']=='bottom' else 1)*abs(q['position']['z'])
  elif q['type'] in ['pcb_smtpad','pcb_solder_paste']:
   if dr in [90,270] and 'width' in q:z['width'],z['height']=q['height'],q['width']
   if q.get('ccw_rotation') is not None:z['ccw_rotation']=(-q['ccw_rotation'] if mirror else q['ccw_rotation'])
  r[i]=z
# Endpoint-bound old traces are explicitly removed for reroute, never protected DDR.
ports={q['pcb_port_id'] for q in before if q['type']=='pcb_port' and q['pcb_component_id'] in selected};removed=[];out=[]
for q in r:
 if q['type']=='pcb_trace' and (set(q.get('connectsTo',[]))&ports or any(v.get('start_pcb_port_id') in ports or v.get('end_pcb_port_id') in ports for v in q['route'])):
  assert not q['net_name'].startswith('DDR_');removed.append(dict(id=q['pcb_trace_id'],net=q['net_name'],sha256=sha(json.dumps(q,sort_keys=True).encode())));continue
 out.append(q)
r=out
assert [q for q in before if q['type'].startswith('source_')]==[q for q in r if q['type'].startswith('source_')]
for typ in ['pcb_via','pcb_copper_pour']:assert [q for q in before if q['type']==typ]==[q for q in r if q['type']==typ]
here=Path(__file__).resolve().parent;spec=importlib.util.spec_from_file_location('ddr',here.parents[2]/'source/pipeline/module/ddr/check-reference-revision.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.check(r)
# Preserve all input fixed DDR/CPU/connector records and receiver/buffer lands exactly.
fixed={q['pcb_component_id'] for q in before if q['type']=='pcb_component' and sc[q['source_component_id']] in ['U1','U_DDR','J1','J2','U_ADV','U_VIDEO_ISO']};lookup={(q['type'],q.get(q['type']+'_id')):q for q in r};count=0
for q in before:
 if q.get('pcb_component_id') in fixed or q['type'] in ['pcb_board','pcb_hole'] or q['type'] in ['pcb_trace','pcb_via'] and q.get('net_name','').startswith('DDR_'):assert lookup[(q['type'],q.get(q['type']+'_id'))]==q;count+=1
b=json.dumps(r,separators=(',',':')).encode();a.output.mkdir(parents=True,exist_ok=False);(a.output/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d);patch=d.create(a.base_native.read_bytes(),b);assert d.restore(a.base_native.read_bytes(),patch)==b;(a.output/'candidate.delta.json.gz').write_bytes(gzip.compress(d.encode(patch),mtime=0));sp={q['source_port_id']:q for q in r if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in r if q['type']=='pcb_port'};labels={q['subcircuit_connectivity_map_key']:q['name'] for q in r if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key')};pads=[q for q in json.loads((a.directory/'placed-pads.json').read_bytes()) if q['ref'] not in poses]
for q in r:
 if q['type']=='pcb_smtpad' and q['pcb_component_id'] in selected:
  po=sp[pp[q['pcb_port_id']]['source_port_id']];pads.append(dict(pcbSmtpadId=q['pcb_smtpad_id'],ref=sc[pcs[q['pcb_component_id']]['source_component_id']],pin=str(po['pin_number']),net=labels.get(po.get('subcircuit_connectivity_map_key'),'NC:'+po['source_port_id']),layer=q['layer'],x=q['x'],y=q['y'],width=q.get('width'),height=q.get('height'),shape=q['shape']))
(a.output/'placed-pads.json').write_text(json.dumps(pads,indent=2)+'\n');receipt=dict(inputSha256=sha(raw),candidateSha256=sha(b),poseInputSha256=sha(a.poses.read_bytes()),poseNativeReference=pack['nativeSha256'],actualInputMatchesPoseNative=sha(raw)==pack['nativeSha256'],poses=poses,changedRecords=changed,retiredEndpointTraces=removed,sourceViasAndPoursUnchanged=True,approvedDdrLedgerPassed=True,fixedInputObjectsUnchanged=count,wholeBoardChecksPending=True,undersideHeightQualified=False,manufacturingHold=True);(a.output/'control-move-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k not in ['changedRecords','poses','retiredEndpointTraces']},indent=2))
