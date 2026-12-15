#!/usr/bin/env python3
"""Bounded retained-cohort reconnection, explicit old-port/main-surface goals, strict protected-DDR guards."""
import argparse,copy,gzip,hashlib,heapq,importlib.util,json,math,os,sys,time
from pathlib import Path
import numpy as np
import shapely
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('output',type=Path);p.add_argument('--reference',required=True);p.add_argument('--goal-mode',choices=['old-port','largest','nearest-existing'],required=True);p.add_argument('--anchor-reference-native',type=Path,required=True);p.add_argument('--anchor-reference-sha',required=True);p.add_argument('--name-reference-native',type=Path,required=True);p.add_argument('--name-reference-sha',required=True);p.add_argument('--goal-exclude-refs',nargs='+',default=[]);p.add_argument('--goal-reference-native',type=Path);p.add_argument('--goal-reference-sha');p.add_argument('--existing-placement',action='store_true');p.add_argument('--route-pins',nargs='+');p.add_argument('--bottom-right',action='store_true');p.add_argument('--center',nargs=2,type=float);p.add_argument('--refill-all-surface-pours',action='store_true');p.add_argument('--base-native',type=Path,default=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json'));a=p.parse_args();assert a.existing_placement;assert a.reference in ['U_RUNPG','C_RUNPG','R_PU_RUN_PG','C_CM4_1V8_IN','C_CM4_1V8_OUT','C_CPU_COLD','U_CM4_PG3','R_ADV_REXT'];assert os.statvfs(a.output.parent).f_bavail*os.statvfs(a.output.parent).f_frsize>2_147_483_648;raw=gzip.decompress((a.directory/'native-floorplan.circuit.json.gz').read_bytes());r=json.loads(raw);sha=lambda b:hashlib.sha256(b).hexdigest();old=copy.deepcopy(r);here=Path(__file__).resolve().parent;sc={q['source_component_id']:q['name'] for q in r if q['type']=='source_component'};pc=next(q for q in r if q['type']=='pcb_component' and sc[q['source_component_id']]==a.reference);cid=pc['pcb_component_id'];assert a.existing_placement or (a.reference=='U_CARRIER_I2C' and pc['center']==dict(x=23.6,y=-11));target=tuple(a.center) if a.center else ((17.5,-15.5) if a.bottom_right else (-17.3,-11.5));layer='bottom' if a.bottom_right else 'top';
if a.existing_placement:target=(pc['center']['x'],pc['center']['y']);layer=pc['layer']
dx,dy=target[0]-23.6,target[1]+11;changed=[]
for q in ([] if a.existing_placement else r):
 if q.get('pcb_component_id')!=cid:continue
 changed.append((q['type'],q.get(q['type']+'_id')))
 for key in ['center','footprint_origin','position']:
  if isinstance(q.get(key),dict) and 'x' in q[key] and 'y' in q[key]:q[key]['x']=target[0]-(q[key]['x']-23.6) if a.bottom_right else q[key]['x']+dx;q[key]['y']+=dy
 if 'x' in q and 'y' in q:q['x']=target[0]-(q['x']-23.6) if a.bottom_right else q['x']+dx;q['y']+=dy
 if 'layer' in q:q['layer']=layer
 if 'layers' in q:q['layers']=[layer]
 if q['type']=='cad_component' and a.bottom_right:q['rotation']['x']=180;q['position']['z']=-.5
 if q['type']=='pcb_component':
  q['display_offset_x']=str(target[0]-50.2)+'mm';q['display_offset_y']=str(target[1]+17)+'mm';q['pin1_location']='rightside_top' if a.bottom_right else 'leftside_top'
# The native's CAD record is bookkeeping only; preserve its z/rotation.
nameRaw=gzip.decompress(a.name_reference_native.read_bytes());assert sha(nameRaw)==a.name_reference_sha;nameRows=json.loads(nameRaw);nameSP={q['source_port_id']:q for q in nameRows if q['type']=='source_port'};nameST={q['source_trace_id']:q for q in nameRows if q['type']=='source_trace'};currentSP={q['source_port_id']:q for q in r if q['type']=='source_port'};currentST={q['source_trace_id']:q for q in r if q['type']=='source_trace'}
def named_labels(rows):
 out={q['subcircuit_connectivity_map_key']:q['name'] for q in rows if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key')};st={q['source_trace_id']:q for q in rows if q['type']=='source_trace'}
 for q in rows:
  if q['type']=='pcb_trace':
   k=q.get('subcircuit_connectivity_map_key') or st.get(q.get('source_trace_id'),{}).get('subcircuit_connectivity_map_key')
   if k:
    assert k not in out or out[k]==q['net_name'];out[k]=q['net_name']
 return out
oldNames=named_labels(nameRows);nowNames=named_labels(r);restoredNames=[]
for po in list(currentSP.values()):
 if po['source_component_id']!=pc['source_component_id']:continue
 k=po.get('subcircuit_connectivity_map_key')
 if not k or k in nowNames:continue
 assert k in oldNames,'Connected native key lacks a frozen name';members=[q for q in currentSP.values() if q.get('subcircuit_connectivity_map_key')==k];traces=[q for q in currentST.values() if q.get('subcircuit_connectivity_map_key')==k];assert members and traces
 assert all(nameSP[q['source_port_id']]==q for q in members) and all(nameST[q['source_trace_id']]==q for q in traces),'Native membership differs from name reference'
 label=oldNames[k];z=dict(type='source_net',source_net_id='source_net_body_restored_'+label,name=label,member_source_group_ids=[],is_ground=label=='GND',is_power=False,is_positive_voltage_source=False,subcircuit_id='subcircuit_source_group_1',subcircuit_connectivity_map_key=k);assert not any(q.get('source_net_id')==z['source_net_id'] for q in r);r.append(z);nowNames[k]=label;restoredNames.append(dict(record=z,referenceNativeSha256=a.name_reference_sha,unchangedSourcePortIds=[q['source_port_id'] for q in members],unchangedSourceTraceIds=[q['source_trace_id'] for q in traces]))
ports={q['source_port_id']:q for q in r if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in r if q['type']=='pcb_port'};netkeys=named_labels(r);pads=[q for q in r if q['type']=='pcb_smtpad' and q['pcb_component_id']==cid];assert len(pads)==(5 if a.reference=='U_RUNPG' else 6 if a.reference=='U_CM4_PG3' else 2);moved_ids={q['pcb_smtpad_id'] for q in pads};newpads=[]
for q in pads:
 po=ports[pp[q['pcb_port_id']]['source_port_id']];newpads.append(dict(pcbSmtpadId=q['pcb_smtpad_id'],ref=a.reference,pin=str(po['pin_number']),net=netkeys.get(po.get('subcircuit_connectivity_map_key'),'NC:'+a.reference+'.'+po['name']),layer=q['layer'],x=q['x'],y=q['y'],width=q['width'],height=q['height'],shape=q['shape']))
anchorRaw=gzip.decompress(a.anchor_reference_native.read_bytes());assert sha(anchorRaw)==a.anchor_reference_sha;anchorRows=json.loads(anchorRaw);anchorPP={q['pcb_port_id']:q for q in anchorRows if q['type']=='pcb_port'};anchorSP={q['source_port_id']:q for q in anchorRows if q['type']=='source_port'};goalAnchors={}
if a.goal_mode=='old-port':
 for pad in newpads:
  if pad['net'].startswith('NC:'):continue
  po=pp[next(q['pcb_port_id'] for q in pads if q['pcb_smtpad_id']==pad['pcbSmtpadId'])];oldpo=anchorPP[po['pcb_port_id']];assert anchorSP[po['source_port_id']]==ports[po['source_port_id']];goalAnchors[pad['pin']]=dict(x=oldpo['x'],y=oldpo['y'],net=pad['net'],sourcePortId=po['source_port_id'],sourcePcbPortSha256=sha(json.dumps(oldpo,sort_keys=True).encode()))
retiredPriorRoutes=[]
if a.route_pins:
 prefix='pcb_trace_body_repair_'+a.reference+'_'
 retiredPriorRoutes=[q for q in r if q['type']=='pcb_trace' and q['pcb_trace_id'] in {prefix+n for n in a.route_pins}]
 r=[q for q in r if q not in retiredPriorRoutes]
excludePc={q['pcb_component_id'] for q in r if q['type']=='pcb_component' and sc[q['source_component_id']] in set(a.goal_exclude_refs)|{'U_RUNPG','C_RUNPG','R_PU_RUN_PG','C_CM4_1V8_IN','C_CM4_1V8_OUT','C_CPU_COLD'}};excludeGoals={q['pcb_smtpad_id'] for q in r if q['type']=='pcb_smtpad' and q['pcb_component_id'] in excludePc}|{q['pcb_trace_id'] for q in r if q['type']=='pcb_trace' and any(q['pcb_trace_id'].startswith('pcb_trace_adv_local_'+n+'_') for n in a.goal_exclude_refs)}
a.output.mkdir(parents=True,exist_ok=False);placed=[q for q in json.loads((a.directory/'placed-pads.json').read_bytes()) if q['ref']!=a.reference]+newpads;(a.output/'placed-pads.json').write_text(json.dumps(placed,indent=2)+'\n');(a.output/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(json.dumps(r,separators=(',',':')).encode(),mtime=0))
# Reuse the preserved actual-copper extractor, not hypothetical source geometry.
source=(here/'audit-native-floorplan.py').read_text().split('tree=STRtree')[0];saved=sys.argv;sys.argv=['extract',str(a.output)];ns={'__name__':'extract'};exec(compile(source,'audit-native-floorplan.py','exec'),ns);sys.argv=saved;geoms,meta=ns['geom'],ns['meta'];metal=[]
for g,m in zip(geoms,meta):metal.append((m['layer'],m['net'],g,m['type'],m['ref']))
ddrBase=unary_union([g for ly,n,g,t,i in metal if (n.startswith('DDR_') or n=='VDDS_DDR') and t in ['pcb_trace','pcb_via']]);ddr=ddrBase.buffer(.5);holes=unary_union([Point(q['x'],q['y']).buffer(q['hole_diameter']/2+.2+.045) for q in r if q['type']=='pcb_via']+[Point(q['x'],q['y']).buffer(q['hole_diameter']/2+.2+.045) for q in r if q['type']=='pcb_hole' and 'x' in q and 'hole_diameter' in q]);step=.1;xs=np.arange(-27.2,27.201,step);ys=np.arange(-19.7,19.701,step);nx,ny=len(xs),len(ys);xx,yy=np.meshgrid(xs,ys);points=shapely.points(xx.ravel(),yy.ravel());paths=[];fail=[];reports=[];start_time=time.monotonic()
for pad in [q for q in newpads if not q['net'].startswith('NC:') and (not a.route_pins or q['pin'] in a.route_pins)]:
 assert time.monotonic()-start_time<240
 net=pad['net'];start=(pad['x'],pad['y']);net_holes=unary_union([Point(q['x'],q['y']).buffer(q['hole_diameter']/2+.2+.045) for q in r if q['type']=='pcb_via' and q['net_name']!=net]+[Point(q['x'],q['y']).buffer(q['hole_diameter']/2+.2+.045) for q in r if q['type']=='pcb_hole' and 'x' in q and 'hole_diameter' in q]);foreign=unary_union([g.buffer(.146) for ly,n,g,t,i in metal if ly==layer and n!=net and not(t=='pcb_copper_pour' and (n=='GND' or a.refill_all_surface_pours) and not(n.startswith('DDR_') or n=='VDDS_DDR'))]+[ddr.buffer(.146),net_holes]);own=unary_union([g for ly,n,g,t,i in metal if ly==layer and n==net and i not in moved_ids and i not in excludeGoals]);
 if a.goal_mode=='largest' and not own.is_empty:
  choices=list(own.geoms) if hasattr(own,'geoms') else [own];choices=[x for x in choices if x.area>0];assert choices;own=max(choices,key=lambda x:x.area)
 shapely.prepare(foreign);shapely.prepare(own);blocked=shapely.intersects(points,foreign).reshape(ny,nx);owngoal=own.buffer(.015)
 if pad['pin'] in goalAnchors:
  anchor=goalAnchors[pad['pin']];assert anchor['net']==net;anchorPoint=Point(anchor['x'],anchor['y']);assert own.distance(anchorPoint)<1e-8,'Reference anchor no longer touches actual same-net metal';owngoal=own.intersection(anchorPoint.buffer(.025)).buffer(.015)
 shapely.prepare(owngoal);goal=shapely.intersects(points,owngoal).reshape(ny,nx)&~blocked
 # Exact pad-to-grid connector is checked, never rounded silently.
 ix=int(round((start[0]-xs[0])/step));iy=int(round((start[1]-ys[0])/step));starts=[]
 for y in range(max(0,iy-3),min(ny,iy+4)):
  for x in range(max(0,ix-3),min(nx,ix+4)):
   if not blocked[y,x] and not LineString([start,(xs[x],ys[y])]).intersects(foreign):starts.append((math.hypot(start[0]-xs[x],start[1]-ys[y]),y*nx+x))
 if not starts or not goal.any():fail.append(dict(pin=pad['pin'],net=net,reason='No clear exact pad escape or clear existing-net target',escapeCount=len(starts),targetCount=int(goal.sum())));print(json.dumps(fail[-1]),flush=True);continue
 dist={i:d for d,i in starts};prev={i:None for d,i in starts};heap=[(d,i) for d,i in starts];heapq.heapify(heap);done=set();end=None;steps=0
 while heap and steps<250000:
  cost,i=heapq.heappop(heap)
  if i in done:continue
  done.add(i);steps+=1;y,x=divmod(i,nx)
  if goal[y,x]:end=i;break
  for ox,oy in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
   u,v=x+ox,y+oy
   if not(0<=u<nx and 0<=v<ny) or blocked[v,u] or (ox and oy and (blocked[y,u] or blocked[v,x])):continue
   j=v*nx+u;new=cost+step*(math.sqrt(2) if ox and oy else 1)
   if new<dist.get(j,float('inf')):dist[j]=new;prev[j]=i;heapq.heappush(heap,(new,j))
 if end is None:fail.append(dict(pin=pad['pin'],net=net,reason='No surface-layer path within bounded grid',expandedNodes=steps));print(json.dumps(fail[-1]),flush=True);continue
 chain=[];i=end
 while i is not None:y,x=divmod(i,nx);chain.append((float(xs[x]),float(ys[y])));i=prev[i]
 chain.reverse();chain=[start]+chain;compact=[chain[0]]
 for j in range(1,len(chain)-1):
  u,v,w=chain[j-1:j+2]
  if abs((v[0]-u[0])*(w[1]-v[1])-(v[1]-u[1])*(w[0]-v[0]))>1e-10:compact.append(v)
 compact.append(chain[-1]);line=LineString(compact);assert not line.intersects(foreign),'Grid corner crosses foreign copper guard';g=line.buffer(.045);assert g.intersects(own),'Route does not touch actual own-net copper';route=dict(type='pcb_trace',pcb_trace_id=('pcb_trace_body_repair_'+a.reference+'_')+pad['pin'],net_name=net,route=[dict(route_type='wire',x=x,y=y,width=.09,layer=layer) for x,y in compact],subcircuit_id='subcircuit_source_group_1');r.append(route);metal.append((layer,net,g,'pcb_trace',route['pcb_trace_id']));paths.append((net,g));reports.append(dict(pin=pad['pin'],net=net,lengthMm=line.length,vertices=len(compact),expandedNodes=steps,foreignGuardPassed=True));print(json.dumps(reports[-1]),flush=True)
# Refill foreign ground pours around only actual new pads and accepted routes.
cutters=unary_union([box(p['x']-p['width']/2,p['y']-p['height']/2,p['x']+p['width']/2,p['y']+p['height']/2).buffer(.101) for p in newpads if p['net']!='GND']+[g.buffer(.101) for net,g in paths if net!='GND']);assert not cutters.intersects(ddr);out=[];carved=[]
for q in r:
 if q['type']=='pcb_copper_pour' and q['layer']==layer and (q['net_name']=='GND' or a.refill_all_surface_pours) and not(q['net_name'].startswith('DDR_') or q['net_name']=='VDDS_DDR'):
  z=q['brep_shape'];g=Polygon([(v['x'],v['y']) for v in z['outer_ring']['vertices']], [[(v['x'],v['y']) for v in h['vertices']] for h in z['inner_rings']]);qcutters=unary_union([box(p['x']-p['width']/2,p['y']-p['height']/2,p['x']+p['width']/2,p['y']+p['height']/2).buffer(.101) for p in newpads if p['net']!=q['net_name']]+[h.buffer(.101) for net,h in paths if net!=q['net_name']]);physicalMasks=[box(p['x']-p['width']/2,p['y']-p['height']/2,p['x']+p['width']/2,p['y']+p['height']/2) for p in newpads if not p['net'].startswith('NC:') and p['net']!=q['net_name']]+[h for net,h in paths if net!=q['net_name']]
  if not physicalMasks or min(g.distance(x) for x in physicalMasks)>=.1-1e-8:out.append(q);continue
  h=g.difference(qcutters);removed=g.difference(h);distance=removed.distance(ddrBase);assert removed.area>0 and math.isfinite(distance) and distance>=.5-1e-8,'Required cut violates finite projected-DDR guard'
  if not h.equals(g):
   carved.append(q['pcb_copper_pour_id']);parts=[h] if h.geom_type=='Polygon' else list(h.geoms) if h.geom_type=='MultiPolygon' else []
   for i,h in enumerate(sorted(parts,key=lambda z:(-z.area,z.bounds))):
    z=copy.deepcopy(q);z['pcb_copper_pour_id']=q['pcb_copper_pour_id']+('_body_'+sha(raw)[:8]+'_'+str(i) if i else '');z['brep_shape']=dict(outer_ring=dict(vertices=[dict(x=x,y=y) for x,y in list(h.exterior.coords)[:-1]]),inner_rings=[dict(vertices=[dict(x=x,y=y) for x,y in list(ring.coords)[:-1]]) for ring in h.interiors]);out.append(z)
   continue
 out.append(q)
r=out;assert [q for q in old if q['type']=='pcb_copper_pour' and (q['net_name'].startswith('DDR_') or q['net_name']=='VDDS_DDR')]==[q for q in r if q['type']=='pcb_copper_pour' and (q['net_name'].startswith('DDR_') or q['net_name']=='VDDS_DDR')];spec=importlib.util.spec_from_file_location('ddr',here.parents[2]/'source/pipeline/module/ddr/check-reference-revision.py');d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d);d.check(r);b=json.dumps(r,separators=(',',':')).encode();(a.output/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d);base=a.base_native.read_bytes();patch=d.create(base,b);assert d.restore(base,patch)==b;(a.output/'candidate.delta.json.gz').write_bytes(gzip.compress(d.encode(patch),mtime=0));receipt=dict(inputSha256=sha(raw),candidateSha256=sha(b),component=a.reference,movedComponent=a.reference if not a.existing_placement else None,newCenterMm=list(target),side=layer,retainedMpn=next(q['manufacturer_part_number'] for q in r if q['type']=='source_component' and q['name']==a.reference),changedPhysicalRecords=changed,routes=reports,unrouted=fail,carvedGroundPours=carved,approvedDdrLedgerPassed=True,addedDrills=0,singleSurfaceLayerOnly=True,requestedPins=a.route_pins,goalReferenceNativeSha256=a.anchor_reference_sha,goalMode=a.goal_mode,restoredSavedNativeNetNames=restoredNames,intentionallyUnroutedNcPins=[x['pin'] for x in newpads if x['net'].startswith('NC:')],explicitGoalAnchors=goalAnchors,goalExcludedReferences=a.goal_exclude_refs,goalExcludedMetalIds=sorted(excludeGoals),retiredPriorRoutes=[dict(id=q['pcb_trace_id'],net=q['net_name'],sha256=sha(json.dumps(q,sort_keys=True).encode())) for q in retiredPriorRoutes],existingPlacement=a.existing_placement,refillAllSurfacePours=a.refill_all_surface_pours,gridMm=step,maxExpandedNodesPerPin=250000,elapsedSeconds=time.monotonic()-start_time,promoted=False,manufacturingHold=True);(a.output/'carrier-routing-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
