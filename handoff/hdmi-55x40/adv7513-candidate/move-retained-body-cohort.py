#!/usr/bin/env python3
"""Move only explicit retained body-repair poses; preserve source/plane/via and old trace copper."""
import argparse,copy,gzip,hashlib,importlib.util,json,math,os,resource
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(180,180))
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('poses',type=Path);p.add_argument('output',type=Path);p.add_argument('--base-native',type=Path,default=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json'));a=p.parse_args();assert os.statvfs(a.output.parent).f_bavail*os.statvfs(a.output.parent).f_frsize>2_000_000_000;raw=gzip.decompress((a.directory/'native-floorplan.circuit.json.gz').read_bytes());sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(raw)=='0a5db20fdaf9821f4acc230e22bb55caf72caba06767f4dcafec19f9b2293a1d';r=json.loads(raw);before=copy.deepcopy(r);poses=json.loads(a.poses.read_bytes());assert poses['allRequestedPlaced'] and poses['nativeSha256']==sha(raw);selected={q['ref']:q for q in poses['selected']};assert set(selected)=={'U_RUNPG','C_RUNPG','R_PU_RUN_PG','C_CM4_1V8_IN','C_CM4_1V8_OUT','C_CPU_COLD'};sc={q['source_component_id']:q['name'] for q in r if q['type']=='source_component'};pcs={q['pcb_component_id']:copy.deepcopy(q) for q in r if q['type']=='pcb_component'};moving={k for k,c in pcs.items() if sc[c['source_component_id']] in selected};changed=[]
def transform(v,point,key=None):
 if key=='rotation':return copy.deepcopy(v)
 if isinstance(v,list):return [transform(x,point) for x in v]
 if not isinstance(v,dict):return v
 z={k:transform(x,point,k) for k,x in v.items()}
 if 'x' in v and 'y' in v:z['x'],z['y']=point(v['x'],v['y'])
 return z
for cid in moving:
 c=pcs[cid];ref=sc[c['source_component_id']];pose=selected[ref];cx,cy=pose['centerMm'];dr=(pose['rotationDeg']-c['rotation'])%360;co,si=round(math.cos(math.radians(dr))),round(math.sin(math.radians(dr)));flip=pose['side']!=c['layer'];assert not flip or c['layer']=='top'
 def point(x,y):
  x,y=x-c['center']['x'],y-c['center']['y'];x,y=co*x-si*y,si*x+co*y
  return cx+(-x if flip else x),cy+y
 for i,q in enumerate(r):
  if q.get('pcb_component_id')!=cid:continue
  z=transform(q,point);changed.append(dict(type=q['type'],id=q.get(q['type']+'_id'),ref=ref))
  if 'layer' in q:z['layer']=pose['side']
  if 'layers' in q:z['layers']=[pose['side']]
  if q['type']=='pcb_component':
   z['rotation']=pose['rotationDeg'];z['display_offset_x']=str(cx-50.2)+'mm';z['display_offset_y']=str(cy+17)+'mm'
   if dr in [90,270]:z['width'],z['height']=q['height'],q['width']
  elif q['type']=='cad_component':z['rotation']['x']=180 if flip else 0;z['rotation']['z']=(-pose['rotationDeg'] if flip else pose['rotationDeg']);z['position']['z']=(-1 if pose['side']=='bottom' else 1)*abs(q['position']['z'])
  elif q['type'] in ['pcb_smtpad','pcb_solder_paste'] and dr in [90,270] and q.get('shape')!='circle' and 'width' in q:z['width'],z['height']=q['height'],q['width']
  r[i]=z
# Detach old terminal hints while retaining real old conductor geometry for explicit extensions.
ports={q['pcb_port_id'] for q in r if q['type']=='pcb_port' and q['pcb_component_id'] in moving};detached=[]
for q in r:
 if q['type']!='pcb_trace':continue
 old=copy.deepcopy(q);entries=[]
 for item in q['route']:
  for field in ['start_pcb_port_id','end_pcb_port_id']:
   if item.get(field) in ports:entries.append(dict(field=field,port=item.pop(field)))
 if isinstance(q.get('connectsTo'),list):
  removed=[x for x in q['connectsTo'] if x in ports];q['connectsTo']=[x for x in q['connectsTo'] if x not in ports];entries.extend(dict(field='connectsTo',port=x) for x in removed)
 if entries:detached.append(dict(id=q['pcb_trace_id'],net=q['net_name'],detached=entries,oldRecordSha256=sha(json.dumps(old,sort_keys=True).encode()),conductorCoordinatesWidthsLayersUnchanged=True))
# Normalize display pin1 position against the actual transformed source/PCB port, not a stale label.
sp={q['source_port_id']:q for q in r if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in r if q['type']=='pcb_port'}
for c in r:
 if c['type']!='pcb_component' or c['pcb_component_id'] not in moving:continue
 po=next(q for q in pp.values() if q['pcb_component_id']==c['pcb_component_id'] and sp[q['source_port_id']]['pin_number']==1);dx,dy=po['x']-c['center']['x'],po['y']-c['center']['y'];c['pin1_location']=(('rightside_' if dx>=0 else 'leftside_')+('top' if dy>=0 else 'bottom')) if abs(dx)>abs(dy) else (('topside_' if dy>=0 else 'bottomside_')+('right' if dx>=0 else 'left'))
assert [q for q in before if q['type'].startswith('source_')]==[q for q in r if q['type'].startswith('source_')]
for typ in ['pcb_via','pcb_copper_pour']:assert [q for q in before if q['type']==typ]==[q for q in r if q['type']==typ]
# No original trace conductor is removed or moved: only explicit terminal association metadata changes.
oldtr={q['pcb_trace_id']:q for q in before if q['type']=='pcb_trace'}
for q in r:
 if q['type']=='pcb_trace':
  z=oldtr[q['pcb_trace_id']];strip=lambda row:[{k:v for k,v in x.items() if k not in ['start_pcb_port_id','end_pcb_port_id']} for x in row['route']];assert strip(z)==strip(q) and z['net_name']==q['net_name']
here=Path(__file__).resolve().parent;spec=importlib.util.spec_from_file_location('ddr',here.parents[2]/'source/pipeline/module/ddr/check-reference-revision.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.check(r);lookup={(q['type'],q.get(q['type']+'_id')):q for q in r};fixed={k for k,c in pcs.items() if c['source_component_id'] in ['source_component_0','source_component_1','source_component_2','source_component_3']};fixed_count=0
for q in before:
 if q.get('pcb_component_id') in fixed or q['type'] in ['pcb_board','pcb_hole','pcb_via'] or q['type']=='pcb_trace' and q.get('net_name','').startswith('DDR_'):assert lookup[(q['type'],q.get(q['type']+'_id'))]==q;fixed_count+=1
b=json.dumps(r,separators=(',',':')).encode();a.output.mkdir(parents=True,exist_ok=False);(a.output/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);patch=m.create(a.base_native.read_bytes(),b);assert m.restore(a.base_native.read_bytes(),patch)==b;(a.output/'candidate.delta.json.gz').write_bytes(gzip.compress(m.encode(patch),mtime=0));labels={q['subcircuit_connectivity_map_key']:q['name'] for q in r if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key')};labels.update({q['subcircuit_connectivity_map_key']:q['net_name'] for q in r if q['type']=='pcb_trace' and q.get('subcircuit_connectivity_map_key')});placed=[q for q in json.loads((a.directory/'placed-pads.json').read_bytes()) if q['ref'] not in selected]
for q in r:
 if q['type']=='pcb_smtpad' and q['pcb_component_id'] in moving:
  po=sp[pp[q['pcb_port_id']]['source_port_id']];ref=sc[pcs[q['pcb_component_id']]['source_component_id']];placed.append(dict(pcbSmtpadId=q['pcb_smtpad_id'],ref=ref,pin=str(po['pin_number']),net=labels.get(po.get('subcircuit_connectivity_map_key'),'NC:'+ref+'.'+po['name']),layer=q['layer'],x=q['x'],y=q['y'],width=q.get('width'),height=q.get('height'),shape=q['shape']))
(a.output/'placed-pads.json').write_text(json.dumps(placed,indent=2)+'\n');receipt=dict(inputSha256=sha(raw),candidateSha256=sha(b),posesSha256=sha(a.poses.read_bytes()),poses=poses['selected'],changedPhysicalRecords=changed,detachedOldTraceTerminalMetadata=detached,allSourceObjectsUnchanged=True,allViasAndPoursUnchanged=True,allOldTraceCopperUnchanged=True,protectedInputObjectsUnchanged=fixed_count,approvedDdrLedgerPassed=True,activeCplCanonicalConventionStillUnqualified=True,bottomCapHeightProof={'C_CM4_1V8_OUT':dict(mpn='CL10A106KP8NNNC',heightMaxMm=.90,manufacturerPdfSha256='242f2b2edbb8890c19fe91ba0165a509c5706fa2051f345b04b5844354a46eef'),'C_CPU_COLD':dict(mpn='CL05B104KO5NNNC',heightMaxMm=.55)},actualMinimumMatedClearanceQualified=False,routeExtensionsRequired=True,fullNativeElectricalPassed=False,manufacturingHold=True);(a.output/'body-move-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k not in ['poses','changedPhysicalRecords','detachedOldTraceTerminalMetadata']},indent=2))
