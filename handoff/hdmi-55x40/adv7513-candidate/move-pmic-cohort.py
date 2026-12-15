#!/usr/bin/env python3
"""Rigid PMIC/three-coil native floorplan increment, with explicit unrouted boundaries."""
import argparse,collections,copy,gzip,hashlib,importlib.util,json,math
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('output',type=Path);p.add_argument('--center',nargs=2,type=float,required=True);p.add_argument('--rotation',type=int,choices=[0,90,180,270],required=True);p.add_argument('--ldo2-center',nargs=2,type=float);p.add_argument('--out2-center',nargs=2,type=float);p.add_argument('--flip-core-bulk',action='store_true');p.add_argument('--base-native',type=Path,default=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json'));a=p.parse_args();raw=gzip.decompress((a.directory/'native-floorplan.circuit.json.gz').read_bytes());r=json.loads(raw);before=copy.deepcopy(r);sha=lambda b:hashlib.sha256(b).hexdigest();sc={q['source_component_id']:q['name'] for q in r if q['type']=='source_component'};members={sid for sid,n in sc.items() if n=='U_PMIC' or n.startswith(('C_PMIC','L_PMIC'))};pcs={q['pcb_component_id']:q for q in r if q['type']=='pcb_component'};cohort_pc={k for k,q in pcs.items() if q['source_component_id'] in members};assert len(cohort_pc)==21;cohort_ports={q['pcb_port_id'] for q in r if q['type']=='pcb_port' and q['pcb_component_id'] in cohort_pc};pmic=next(q for q in pcs.values() if sc[q['source_component_id']]=='U_PMIC');pivot=copy.deepcopy(pmic['center']);theta=math.radians(a.rotation);cs,ss=round(math.cos(theta)),round(math.sin(theta));
def point(x,y):return (a.center[0]+cs*(x-pivot['x'])-ss*(y-pivot['y']),a.center[1]+ss*(x-pivot['x'])+cs*(y-pivot['y']))
def transform(v,key=None):
 if key=='rotation':return copy.deepcopy(v)
 if isinstance(v,list):return [transform(x) for x in v]
 if not isinstance(v,dict):return v
 out={k:transform(x,k) for k,x in v.items()}
 if 'x' in v and 'y' in v:out['x'],out['y']=point(v['x'],v['y'])
 return out
changed=[]
overrides={}
for ref,target in [('C_PMIC_LDO2',a.ldo2_center),('C_PMIC_OUT2',a.out2_center)]:
 if target:
  pc=next(q for q in pcs.values() if sc[q['source_component_id']]==ref);rigid=point(pc['center']['x'],pc['center']['y']);overrides[pc['pcb_component_id']]=(target[0]-rigid[0],target[1]-rigid[1])
def shift(v,delta):
 if isinstance(v,list):return [shift(x,delta) for x in v]
 if not isinstance(v,dict):return v
 out={k:(copy.deepcopy(x) if k=='rotation' else shift(x,delta)) for k,x in v.items()}
 if 'x' in v and 'y' in v:out['x']+=delta[0];out['y']+=delta[1]
 return out
for i,q in enumerate(r):
 if q.get('pcb_component_id') not in cohort_pc:continue
 z=transform(q)
 if q.get('pcb_component_id') in overrides:z=shift(z,overrides[q['pcb_component_id']])
 changed.append(dict(type=q['type'],id=q.get(q['type']+'_id')))
 if q['type']=='pcb_component':
  z['rotation']=(q['rotation']+a.rotation)%360
  if a.rotation in [90,270]:z['width'],z['height']=q['height'],q['width']
  if a.rotation==180 and q.get('pin1_location'):z['pin1_location']={'leftside_top':'rightside_bottom','rightside_bottom':'leftside_top','rightside_top':'leftside_bottom','leftside_bottom':'rightside_top','topside_left':'bottomside_right','bottomside_right':'topside_left','topside_right':'bottomside_left','bottomside_left':'topside_right'}.get(q['pin1_location'],q['pin1_location'])
  z['display_offset_x']=str(z['center']['x']-50.2)+'mm';z['display_offset_y']=str(z['center']['y']+17)+'mm'
 elif q['type']=='cad_component':z['rotation']['z']=(q['rotation']['z']+a.rotation)%360
 elif q['type'] in ['pcb_smtpad','pcb_solder_paste'] and a.rotation in [90,270] and q.get('shape')!='circle' and 'width' in q:z['width'],z['height']=q['height'],q['width']
 r[i]=z
# Prove exclusive switch/BYP paths from actual authored connectivity keys, then
# transform only their single-layer trace metal. No via or global plane moves.
labels=collections.defaultdict(set);st={q['source_trace_id']:q for q in before if q['type']=='source_trace'}
for q in before:
 if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key'):labels[q['subcircuit_connectivity_map_key']].add(q['name'])
 if q['type']=='pcb_trace':
  k=q.get('subcircuit_connectivity_map_key') or st.get(q.get('source_trace_id'),{}).get('subcircuit_connectivity_map_key')
  if k:labels[k].add(q['net_name'])
assert all(len(v)==1 for v in labels.values());netports=collections.defaultdict(list)
for q in before:
 if q['type']=='source_port' and q.get('subcircuit_connectivity_map_key') in labels:netports[next(iter(labels[q['subcircuit_connectivity_map_key']]))].append((q['source_component_id'],q['source_port_id']))
private={n for n,ps in netports.items() if ps and all(s in members for s,p in ps) and n in ['PMIC_SW1','PMIC_SW2','PMIC_SW3','PMIC_BYPASS','PMIC_INTLDO','PMIC_BAT']};assert {'PMIC_SW1','PMIC_SW2','PMIC_SW3'}<=private;ledger=json.loads((Path(__file__).resolve().parents[3]/'source/pipeline/module/ddr/reference-revision.json').read_bytes());protected={(q['type'],q['id']) for q in ledger['nativeChanges']};loops=[];removed=[];out=[]
def wire_length(q):return sum(math.hypot(v['x']-u['x'],v['y']-u['y']) for u,v in zip(q['route'],q['route'][1:]) if u['route_type']==v['route_type']=='wire' and u['layer']==v['layer'])
for q in r:
 if q['type']=='pcb_trace' and q.get('net_name') in private:
  assert all(v['route_type']=='wire' and v['layer']=='top' for v in q['route']),'Private path needs explicit interlayer reconstruction';z=transform(q);oldlength=wire_length(q);newlength=wire_length(z);assert abs(oldlength-newlength)<1e-9;loops.append(dict(id=q['pcb_trace_id'],net=q['net_name'],beforeLengthMm=oldlength,afterLengthMm=newlength));out.append(z);continue
 if q['type']=='pcb_trace' and (set(q.get('connectsTo',[]))&cohort_ports or any(v.get('start_pcb_port_id') in cohort_ports or v.get('end_pcb_port_id') in cohort_ports for v in q['route'])) and (q['type'],q[q['type']+'_id']) not in protected:
  removed.append(dict(id=q['pcb_trace_id'],net=q['net_name'],sha256=sha(json.dumps(q,sort_keys=True).encode())));continue
 out.append(q)
r=out
# A nonpolar CORE bulk can change side with a relative180deg CPL rotation while
# retaining its exact global electrical land/port coordinates and four via nets.
flipped=[]
if a.flip_core_bulk:
 core=next(q for q in r if q['type']=='pcb_component' and sc[q['source_component_id']]=='C_BULK_CORE1');assert core['layer']=='top';cid=core['pcb_component_id']
 for q in r:
  if q.get('pcb_component_id')!=cid:continue
  flipped.append(dict(type=q['type'],id=q.get(q['type']+'_id')))
  if 'layer' in q:q['layer']='bottom'
  if 'layers' in q:q['layers']=['bottom']
  if q['type']=='pcb_component':q['rotation']=(q['rotation']+180)%360
  if q['type']=='cad_component':q['position']['z']=-abs(q['position']['z']);q['rotation']['x']=180;q['rotation']['z']=(q['rotation']['z']+180)%360
# Validate source objects are unchanged, fixed component lands/ports and all
# original vias/plane records are identical, including approved DDR delta bytes.
source_before=[q for q in before if q['type'].startswith('source_')];assert source_before==[q for q in r if q['type'].startswith('source_')];orig=json.loads(a.base_native.read_bytes());frozen=[q for q in orig if q['type'] in ['pcb_board','pcb_hole'] or q['type'] in ['pcb_trace','pcb_via'] and q.get('net_name','').startswith('DDR_') or q['type'] in ['pcb_smtpad','pcb_port'] and q.get('pcb_component_id') in ['pcb_component_0','pcb_component_1','pcb_component_2','pcb_component_3']];lookup={(q['type'],q.get(q['type']+'_id')):q for q in r};# Some obsolete nonDDR vias were intentionally retired in earlier committed increments.
before_ids={(v['type'],v.get(v['type']+'_id')) for v in before};frozen=[q for q in frozen if (q['type'],q.get(q['type']+'_id')) in before_ids];assert all(lookup.get((q['type'],q.get(q['type']+'_id')))==q for q in frozen);assert [q for q in before if q['type'] in ['pcb_via','pcb_copper_pour']]==[q for q in r if q['type'] in ['pcb_via','pcb_copper_pour']];here=Path(__file__).resolve().parent;spec=importlib.util.spec_from_file_location('ddr',here.parents[2]/'source/pipeline/module/ddr/check-reference-revision.py');d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d);d.check(r)
# Publish moved-pad audit metadata with actual authored names, never old plan labels.
sourceports={q['source_port_id']:q for q in r if q['type']=='source_port'};pcbports={q['pcb_port_id']:q for q in r if q['type']=='pcb_port'};refby_pc={q['pcb_component_id']:sc[q['source_component_id']] for q in r if q['type']=='pcb_component'};refs={sc[sid] for sid in members}|({'C_BULK_CORE1'} if a.flip_core_bulk else set());pads=[q for q in json.loads((a.directory/'placed-pads.json').read_bytes()) if q['ref'] not in refs]
for q in r:
 if q['type']=='pcb_smtpad' and refby_pc[q['pcb_component_id']] in refs:
  po=sourceports[pcbports[q['pcb_port_id']]['source_port_id']];names=labels.get(po.get('subcircuit_connectivity_map_key'),{'NC:'+refby_pc[q['pcb_component_id']]+'.'+po['name']});assert len(names)==1;pad=dict(pcbSmtpadId=q['pcb_smtpad_id'],ref=refby_pc[q['pcb_component_id']],pin=str(po['pin_number']),net=next(iter(names)),layer=q['layer'],x=q['x'],y=q['y'],shape=q['shape']);pad.update(dict(width=2*q['radius'],height=2*q['radius']) if q['shape']=='circle' else dict(width=q['width'],height=q['height']));pads.append(pad)
a.output.mkdir(parents=True,exist_ok=False);b=json.dumps(r,separators=(',',':')).encode();(a.output/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));(a.output/'placed-pads.json').write_text(json.dumps(pads,indent=2)+'\n');spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d);base=a.base_native.read_bytes();patch=d.create(base,b);assert d.restore(base,patch)==b;(a.output/'candidate.delta.json.gz').write_bytes(gzip.compress(d.encode(patch),mtime=0));receipt=dict(inputNativeSha256=sha(raw),candidateSha256=sha(b),pmicCenter=a.center,ldo2OverrideCenter=a.ldo2_center,out2OverrideCenter=a.out2_center,rotationAboutOriginalPmicDeg=a.rotation,cohortRefs=sorted(sc[s] for s in members),changedPhysicalRecords=changed,exclusiveTopLoopTraces=loops,retiredStaleGlobalEndpointTraces=removed,coreBulkSideFlipKeepingPadXY=a.flip_core_bulk,coreBulkChangedRecords=flipped,allSourceObjectsUnchanged=True,allInputViasAndCopperPoursUnchanged=True,protectedOriginalObjectsUnchanged=len(frozen),approvedDdrLedgerPassed=True,vsysInterlayerAndGlobalPowerReconnectionPending=True,controlCohortRelocationPending=True,fullNativeElectricalPassed=False,manufacturingHold=True);(a.output/'pmic-move-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k not in ['changedPhysicalRecords','coreBulkChangedRecords','retiredStaleGlobalEndpointTraces']},indent=2))
