#!/usr/bin/env python3
"""Held nonpolar bulk-cap sideflip; keep all source/pad/via XY identities and clear only real local foreign pours."""
import copy,gzip,hashlib,importlib.util,json,math,os,sys
from pathlib import Path
from shapely.geometry import Point,Polygon,box
from shapely.ops import unary_union
h=lambda b:hashlib.sha256(b).hexdigest();here=Path(__file__).resolve().parent;src=Path('/workspace/hdmi-adv-cpu-cap-route-v49');out=Path('/workspace/hdmi-adv-bulk1v8-bottom-v50');assert os.statvfs('/workspace').f_bavail*os.statvfs('/workspace').f_frsize>2147483648;raw=gzip.decompress((src/'native-floorplan.circuit.json.gz').read_bytes());assert h(raw)=='fac367c5948ec0fc3dfefa2310c153261a3b96e4be2f9d9b7338611596c704df';r=json.loads(raw);before=copy.deepcopy(r);sc=next(q for q in r if q['type']=='source_component' and q['name']=='C_BULK_1V8');assert sc['manufacturer_part_number']=='CL10A106KP8NNNC';c=next(q for q in r if q['type']=='pcb_component' and q['source_component_id']==sc['source_component_id']);cid=c['pcb_component_id'];assert c['layer']=='top' and c['rotation']==0 and abs(c['center']['x']-15.8)<1e-9 and c['center']['y']==-11;cx,cy=c['center']['x'],c['center']['y'];changed=[]
def trans(v,key=None):
 if key=='rotation':return copy.deepcopy(v)
 if isinstance(v,list):return [trans(x) for x in v]
 if not isinstance(v,dict):return copy.deepcopy(v)
 z={k:trans(x,k) for k,x in v.items()}
 if 'x' in v and 'y' in v:z['y']=2*cy-v['y']
 return z
for i,q in enumerate(r):
 if q.get('pcb_component_id')!=cid:continue
 z=trans(q)
 if 'layer' in q:z['layer']='bottom'
 if 'layers' in q:z['layers']=['bottom']
 if q['type']=='pcb_component':z['rotation']=180
 if q['type']=='cad_component':z['position']['z']=-abs(q['position']['z']);z['rotation']=dict(x=180,y=0,z=-180)
 r[i]=z;changed.append(dict(type=q['type'],id=q.get(q['type']+'_id')))
pp={q['pcb_port_id']:q for q in r if q['type']=='pcb_port'};sp={q['source_port_id']:q for q in r if q['type']=='source_port'};labels={q['subcircuit_connectivity_map_key']:q['name'] for q in r if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key')};pads=[q for q in r if q['type']=='pcb_smtpad' and q['pcb_component_id']==cid];original={q['pcb_smtpad_id']:q for q in before if q['type']=='pcb_smtpad' and q['pcb_component_id']==cid};witness=[]
for p in pads:
 assert (p['x'],p['y'],p['width'],p['height'],p['pcb_port_id'])==tuple(original[p['pcb_smtpad_id']][k] for k in ['x','y','width','height','pcb_port_id']);po=sp[pp[p['pcb_port_id']]['source_port_id']];net=labels[po['subcircuit_connectivity_map_key']];g=box(p['x']-p['width']/2,p['y']-p['height']/2,p['x']+p['width']/2,p['y']+p['height']/2);vias=[q for q in r if q['type']=='pcb_via' and q['net_name']==net and 'bottom' in q['layers'] and g.intersects(Point(q['x'],q['y']).buffer(q['outer_diameter']/2))];assert vias,('No retained through-via contact',po);witness.append(dict(pin=po['pin_number'],net=net,pad=p['pcb_smtpad_id'],port=p['pcb_port_id'],xy=[p['x'],p['y']],retainedThroughVias=vias))
# Detach only TOP terminal hints; source graph and original trace conductor geometry stay unchanged.
owned_ports={p['pcb_port_id'] for p in pads};detached=[]
for q in r:
 if q['type']!='pcb_trace':continue
 fields=[]
 for t in q['route']:
  for k in ['start_pcb_port_id','end_pcb_port_id']:
   if t.get(k) in owned_ports:fields.append(k);t.pop(k)
 if isinstance(q.get('connectsTo'),list):
  old=q['connectsTo'];q['connectsTo']=[v for v in old if v not in owned_ports]
  if old!=q['connectsTo']:fields.append('connectsTo')
 if fields:detached.append(dict(id=q['pcb_trace_id'],fields=fields))
assert [q for q in before if q['type'].startswith('source_')]==[q for q in r if q['type'].startswith('source_')];assert [q for q in before if q['type']=='pcb_via']==[q for q in r if q['type']=='pcb_via'];out.mkdir(exist_ok=False);(out/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(json.dumps(r,separators=(',',':')).encode(),mtime=0));placed=[q for q in json.load(open(src/'placed-pads.json')) if q['ref']!='C_BULK_1V8']
for p in pads:
 po=sp[pp[p['pcb_port_id']]['source_port_id']];placed.append(dict(pcbSmtpadId=p['pcb_smtpad_id'],ref='C_BULK_1V8',pin=str(po['pin_number']),net=labels[po['subcircuit_connectivity_map_key']],layer='bottom',x=p['x'],y=p['y'],width=p['width'],height=p['height'],shape=p['shape']))
(out/'placed-pads.json').write_text(json.dumps(placed,indent=2)+'\n');argv=sys.argv;sys.argv=['extract',str(out)];ns={'__name__':'extract'};exec(compile((here/'audit-native-floorplan.py').read_text().split('tree=STRtree')[0],'audit-native-floorplan.py','exec'),ns);sys.argv=argv;ddr=unary_union([g for g,m in zip(ns['geom'],ns['meta']) if (m['net'].startswith('DDR_') or m['net']=='VDDS_DDR') and m['type'] in ['pcb_smtpad','pcb_trace','pcb_via']]);target=[q for q in placed if q['ref']=='C_BULK_1V8'];cut=[];zero=[];new=[]
for q in r:
 if q['type']!='pcb_copper_pour' or q['layer']!='bottom':new.append(q);continue
 z=q['brep_shape'];g=Polygon([(v['x'],v['y']) for v in z['outer_ring']['vertices']], [[(v['x'],v['y']) for v in ring['vertices']] for ring in z['inner_rings']]);masks=unary_union([box(p['x']-p['width']/2,p['y']-p['height']/2,p['x']+p['width']/2,p['y']+p['height']/2) for p in target if p['net']!=q['net_name']])
 if g.is_empty or g.area==0:zero.append(q['pcb_copper_pour_id']);new.append(q);continue
 if masks.is_empty or g.distance(masks)>=.1-1e-10:new.append(q);continue
 assert not(q['net_name'].startswith('DDR_') or q['net_name']=='VDDS_DDR'),'Protected plane cannot be cut';removed=g.intersection(masks.buffer(.101));assert not removed.is_empty and math.isfinite(removed.area) and removed.area>0;distance=removed.distance(ddr);assert math.isfinite(distance) and distance>=.5;remain=g.difference(masks.buffer(.101));assert remain.is_valid;pieces=[remain] if remain.geom_type=='Polygon' else list(remain.geoms) if remain.geom_type=='MultiPolygon' else [];pieces=[x for x in pieces if x.area>0];cut.append(dict(id=q['pcb_copper_pour_id'],net=q['net_name'],removedAreaMm2=removed.area,removedDdrDistanceMm=distance,pieces=len(pieces)))
 for i,poly in enumerate(sorted(pieces,key=lambda x:-x.area)):
  qq=copy.deepcopy(q)
  if i:qq['pcb_copper_pour_id']=q['pcb_copper_pour_id']+'_bulk1v8_'+h(raw)[:8]+'_'+str(i)
  qq['brep_shape']=dict(outer_ring=dict(vertices=[dict(x=x,y=y) for x,y in list(poly.exterior.coords)[:-1]]),inner_rings=[dict(vertices=[dict(x=x,y=y) for x,y in list(ring.coords)[:-1]]) for ring in poly.interiors]);new.append(qq)
r=new;assert [q for q in before if q['type']=='pcb_copper_pour' and (q['net_name'].startswith('DDR_') or q['net_name']=='VDDS_DDR')]==[q for q in r if q['type']=='pcb_copper_pour' and (q['net_name'].startswith('DDR_') or q['net_name']=='VDDS_DDR')];spec=importlib.util.spec_from_file_location('ddr',here.parents[2]/'source/pipeline/module/ddr/check-reference-revision.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.check(r);b=json.dumps(r,separators=(',',':')).encode();(out/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);original=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json').read_bytes();patch=m.create(original,b);assert m.restore(original,patch)==b;(out/'candidate.delta.json.gz').write_bytes(gzip.compress(m.encode(patch),mtime=0));receipt=dict(inputSha256=h(raw),candidateSha256=h(b),producerSha256=h(Path(__file__).read_bytes()),sideflip='TOPR0 toBOTTOMR180 withglobalpad/portXY preserved',changedOwnedRows=changed,retainedPinViaWitnesses=witness,detachedTerminalHintsOnly=detached,scopedForeignPourCuts=cut,originalZeroAreaPoursPreserved=zero,allSourcesAndExistingViasUnchanged=True,approvedDdrLedgerPassed=True,protectedDdrPlanesUnchanged=True,bulkHeightMaxMm=.9,matedClearancePasteCplAndPdnNotQualified=True,requiredFutureQuietA0OverrideSha256='99e3a59dc2b2b8d5cb16630dfc2967fffa56e0fcd46c67b9a74e8e9f1b5062bb',quietPowerFragmentNotAdopted=True,fullNativeElectricalPassed=False,manufacturingHold=True);(out/'bulk-sideflip-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(h(b),cut)
