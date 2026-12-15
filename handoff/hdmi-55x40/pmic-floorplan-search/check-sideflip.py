#!/usr/bin/env python3
"""Independent brute-force C_BULK_CORE1 sideflip opportunity screen, not native adoption."""
import argparse,pathlib,json,gzip,hashlib
from shapely.geometry import Point,LineString,box
from shapely.affinity import rotate,scale
p=argparse.ArgumentParser();p.add_argument('native',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();raw=gzip.decompress(a.native.read_bytes());sha=hashlib.sha256(raw).hexdigest();assert sha=='8e7deae0f92fe9152d22b1a14088e6738e155ceba486d223dd8f4ff8834b87d3';c=json.loads(raw);src={q['source_component_id']:q['name'] for q in c if q['type']=='source_component'};pc={q['pcb_component_id']:q for q in c if q['type']=='pcb_component'};name={k:src[q['source_component_id']] for k,q in pc.items()};cid=next(k for k in pc if name[k]=='C_BULK_CORE1');center=pc[cid]['center'];assert pc[cid]['layer']=='top';members={k for k in pc if name[k]=='U_PMIC' or name[k].startswith(('C_PMIC_','L_PMIC'))}
def shape(q):
 x,y=q['x'],q['y']
 if q['shape']=='circle':return Point(x,y),q['radius']
 if q['shape'] in ['rect','rotated_rect']:return rotate(box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2),q.get('ccw_rotation',0),origin=(x,y)),0
 if q['shape']=='rotated_pill':
  r=min(q['width'],q['height'])/2;d=abs(q['width']-q['height'])/2;g=Point(x,y) if d==0 else LineString([(x-d,y),(x+d,y)]) if q['width']>=q['height'] else LineString([(x,y-d),(x,y+d)]);return rotate(g,q.get('ccw_rotation',0),origin=(x,y)),r
 raise ValueError(q['shape'])
selected=[];find=[];via=[]
for q in c:
 if q['type']=='pcb_smtpad' and q['pcb_component_id']==cid:
  core,r=shape(q);selected.append((q['pcb_smtpad_id'],core,r))
assert len(selected)==2
for ident,g,r in selected:
 for q in c:
  if q['type']=='pcb_smtpad' and q['layer']=='bottom' and q['pcb_component_id'] not in members|{cid} and not name[q['pcb_component_id']].startswith('TP_'):
   other,rad=shape(q);d=g.distance(other)-r-rad
   if d<.15-1e-9:find.append(dict(kind='fixedPad',pad=ident,fixed=q['pcb_smtpad_id'],ref=name[q['pcb_component_id']],distanceMm=d))
  if q['type']=='pcb_via':
   d=g.distance(Point(q['x'],q['y']))-r-q['outer_diameter']/2
   if d<(.5 if q['net_name'].startswith('DDR_') else .15)-1e-9:via.append(dict(pad=ident,via=q['pcb_via_id'],net=q['net_name'],distanceMm=d,role='DDRhardguard' if q['net_name'].startswith('DDR_') else 'routingWitnessNotAutomaticallyMovable'))
  if q['type']=='pcb_hole':
   d=g.distance(Point(q['x'],q['y']))-r-q['hole_diameter']/2
   if d<.2-1e-9:find.append(dict(kind='npth',pad=ident,hole=q['pcb_hole_id'],distanceMm=d))
  if q['type']=='pcb_trace' and q['net_name'].startswith('DDR_'):
   for i,(s,t) in enumerate(zip(q['route'],q['route'][1:])):
    if s['route_type']==t['route_type']=='wire' and s['layer']==t['layer'] and (s['x'],s['y'])!=(t['x'],t['y']):
     d=g.distance(LineString([(s['x'],s['y']),(t['x'],t['y'])]))-r-s['width']/2
     if d<.5-1e-9:find.append(dict(kind='projectedDdr',pad=ident,trace=q['pcb_trace_id'],segment=i,distanceMm=d))
 if not box(-27.3+r,-19.8+r,27.3-r,19.8-r).covers(g):find.append(dict(kind='edge',pad=ident))
b=pc[cid];x,y=center['x'],center['y'];body=box(x-max(b['width'],1.8)/2,y-max(b['height'],1.0)/2,x+max(b['width'],1.8)/2,y+max(b['height'],1.0)/2)
for k,q in pc.items():
 if k in members|{cid} or q['layer']!='bottom' or name[k].startswith('TP_'):continue
 x,y=q['center']['x'],q['center']['y'];other=box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2);d=body.distance(other)
 if d<.1-1e-9:find.append(dict(kind='conservativeBody',ref=name[k],distanceMm=d))
for q in c:
 if q['type']=='pcb_hole' and body.distance(Point(q['x'],q['y']))-q['hole_diameter']/2<.5-1e-9:find.append(dict(kind='bodyMount',hole=q['pcb_hole_id']))
pp={q['pcb_port_id']:q for q in c if q['type']=='pcb_port'};sp={q['source_port_id']:q for q in c if q['type']=='source_port'};padmap={q['pcb_smtpad_id']:q for q in c if q['type']=='pcb_smtpad'};labels={q['subcircuit_connectivity_map_key']:q['name'] for q in c if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key')}
for v in via:
 key=sp[pp[padmap[v['pad']]['pcb_port_id']]['source_port_id']]['subcircuit_connectivity_map_key'];v['padNet']=labels[key];v['sameNet']=v['padNet']==v['net']
 if not v['sameNet']:v['role']='foreignViaRoutingRequired'
find.extend(dict(kind='projectedDdrVia',**q) for q in via if q['role']=='DDRhardguard');result=dict(nativeSha256=sha,scriptSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),scope=__doc__,ref='C_BULK_CORE1',centerMm=[center['x'],center['y']],fromLayer='top',proposedLayer='bottom',relativeRotationDeg=180,globalPadAndPortXyUnchanged=True,componentMpnUnchanged=True,padBodyEdgeNpthDdrOpportunityPassed=not find,findings=find,otherViaRoutingWitnesses=via,undersideHeightAndThermalQualified=False,retainedViaNetCompatibilityPassed=all(q['sameNet'] for q in via),wholeCopperConnectivityPassed=False,inputNativeModified=False,manufacturingApproval=False);a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

raise SystemExit(bool(find) or any(not q['sameNet'] for q in via))
