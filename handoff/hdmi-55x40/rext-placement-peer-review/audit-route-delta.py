#!/usr/bin/env python3
"""Bind the separately named v44/v45 two-route/pour deltas; not a full-native release check."""
import argparse,gzip,json,hashlib,math,sys
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
p=argparse.ArgumentParser();p.add_argument('module',type=Path);p.add_argument('before_gzip',type=Path);p.add_argument('after_gzip',type=Path);p.add_argument('output',type=Path);a=p.parse_args();sys.path.insert(0,str(a.module));from native_pad_geometry import smtpad_polygon,IMPLEMENTATION_SHA256
sha=lambda b:hashlib.sha256(b).hexdigest();raw=gzip.decompress(a.before_gzip.read_bytes());after=gzip.decompress(a.after_gzip.read_bytes());assert sha(raw)=='f9f7d1402e41c27145ae42e486847cb9d764f2415b4e16e37acc0a009ee9c608';assert sha(after) in ['a1e16426c1f4e83f4a84eeb7f6b376edf2fdffb572db46328e40797524b630a3','9f4cbaf9c92c8c3ee85f7e16fa26d9869d01c21a3f542b0f31513f80625af1a7'];final=sha(after).startswith('9f4cbaf9');before=json.loads(raw);n=json.loads(after);key=lambda q:(q['type'],q[q['type']+'_id']);old={key(q):q for q in before};new={key(q):q for q in n};assert not(set(old)-set(new));changed={k for k in old if old[k]!=new[k]};expected={'m_pour_2987'} if final else {'m_pour_2965','m_pour_2987','m_pour_3243','m_pour_3530'};assert changed=={('pcb_copper_pour',i) for i in expected};added={k for k in new if k not in old};routes=[new[k] for k in added if k[0]=='pcb_trace'];newpours=[new[k] for k in added if k[0]=='pcb_copper_pour'];assert len(routes)==2 and len(newpours)==len(expected) and len(added)==len(expected)+2
sp={q['source_port_id']:q for q in n if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in n if q['type']=='pcb_port'};pads={q['pcb_smtpad_id']:q for q in n if q['type']=='pcb_smtpad'};routed=[]
for i,net,target in [(1,'ADV_REXT',14),(2,'GND',65)]:
 trace=next(q for q in routes if q['pcb_trace_id']=='pcb_trace_body_repair_R_ADV_REXT_'+str(i));assert trace['net_name']==net;points=trace['route'];assert all(q['route_type']=='wire' and q['layer']=='top' and q['width']==.09 for q in points);pad=pads['pcb_smtpad_adv_R_ADV_REXT_'+str(i)];targetpad=next(q for q in pads.values() if q.get('pcb_port_id') in pp and pp[q['pcb_port_id']].get('source_port_id')=='source_port_adv_U_HDMI_ADV_'+str(target));ground_nearest=final and i==2;metal=LineString([(q['x'],q['y']) for q in points]).buffer(.045,quad_segs=32);assert metal.intersection(smtpad_polygon(pad)).area>0;assert ground_nearest or metal.intersection(smtpad_polygon(targetpad)).area>0;assert sp[pp[pad['pcb_port_id']]['source_port_id']]['subcircuit_connectivity_map_key']==sp[pp[targetpad['pcb_port_id']]['source_port_id']]['subcircuit_connectivity_map_key'];routed.append(dict(trace=trace['pcb_trace_id'],net=net,lengthMm=sum(math.dist((u['x'],u['y']),(v['x'],v['y'])) for u,v in zip(points,points[1:])),landsOnActualRextPadAndAdvTarget=not ground_nearest,advTargetPin=target if not ground_nearest else None,traceSha256=sha(json.dumps(trace,sort_keys=True,separators=(',',':')).encode())))
if final:
 endpoint=Point(routes[[q['net_name'] for q in routes].index('GND')]['route'][-1]['x'],routes[[q['net_name'] for q in routes].index('GND')]['route'][-1]['y']).buffer(.045,quad_segs=32);donors=[]
 for q in before:
  if q['type']!='pcb_trace' or q.get('net_name')!='GND':continue
  for j,(u,v) in enumerate(zip(q['route'],q['route'][1:])):
   if u['route_type']==v['route_type']=='wire' and u['layer']==v['layer']=='top':
    line=LineString([(u['x'],u['y']),(v['x'],v['y'])])
    if endpoint.intersects(line.buffer(u['width']/2,quad_segs=32)):donors.append({'trace':q['pcb_trace_id'],'segment':j})
 for q in before:
  if q['type']=='pcb_smtpad' and q.get('layer')=='top' and q.get('pcb_port_id') in pp:
   source=sp.get(pp[q['pcb_port_id']].get('source_port_id'),{})
   if source.get('subcircuit_connectivity_map_key')==sp['source_port_adv_R_ADV_REXT_2']['subcircuit_connectivity_map_key'] and endpoint.intersects(smtpad_polygon(q)):donors.append({'pad':q['pcb_smtpad_id'],'sourcePort':source['source_port_id']})
 assert donors,'Nearest GND endpoint lacks an actual retained source-bound GND-metal contact'
 routed[1]['retainedGroundEndpointDonors']=donors
def poly(q):
 b=q['brep_shape'];return Polygon([(v['x'],v['y']) for v in b['outer_ring']['vertices']], [[(v['x'],v['y']) for v in ring['vertices']] for ring in b.get('inner_rings',[])])
ddr=[]
for q in before:
 if q['type']=='pcb_trace' and q.get('net_name','').startswith('DDR_'):
  for u,v in zip(q['route'],q['route'][1:]):
   if u['route_type']==v['route_type']=='wire' and u['layer']==v['layer']:ddr.append(LineString([(u['x'],u['y']),(v['x'],v['y'])]).buffer(u['width']/2,quad_segs=32))
 if q['type']=='pcb_via' and q.get('net_name','').startswith('DDR_'):ddr.append(Point(q['x'],q['y']).buffer(q['outer_diameter']/2,quad_segs=32))
assert ddr;ddrmetal=unary_union(ddr);cuts=[]
for ident in sorted(expected):
 parent=old[('pcb_copper_pour',ident)];pieces=[new[('pcb_copper_pour',ident)]]+[q for q in newpours if q['pcb_copper_pour_id'].startswith(ident+'_body_f9f7d140_')];assert len(pieces)==2;assert parent['layer']=='top' and not parent['net_name'].startswith('DDR_')
 for q in pieces:assert {k:v for k,v in q.items() if k not in ['brep_shape','pcb_copper_pour_id']}=={k:v for k,v in parent.items() if k not in ['brep_shape','pcb_copper_pour_id']}
 original=poly(parent);result=unary_union([poly(q) for q in pieces]);assert original.is_valid and result.is_valid and not result.is_empty;addedarea=result.difference(original).area;removed=original.difference(result);assert addedarea<1e-9 and math.isfinite(removed.area) and removed.area>0;distance=removed.distance(ddrmetal);assert math.isfinite(distance) and distance>=.5;cuts.append(dict(parent=ident,net=parent['net_name'],layer='top',removedAreaMm2=removed.area,noAddedCopperAboveTolerance=True,distanceToDdrTraceViaMetalMm=distance,scope='DDR trace/via distance only; source-pad and return-path qualification remain separate'))
out=dict(beforeSha256=sha(raw),afterSha256=sha(after),checkerSha256=sha(Path(__file__).read_bytes()),padGeometrySha256=IMPLEMENTATION_SHA256,allExistingNonPourRecordsByteCanonicalEqual=True,removedNativeRecords=0,addedTraces=2,addedPourPieces=len(expected),changedOriginalPours=len(expected),drillsChangedOrAdded=0,routes=routed,cuts=cuts,previousV44RejectedByFullConnectivity=not final,padShapeSourcePackageConformitySeparate=True,fullNativeElectricalOrCamPass=False,nativeWritten=False,manufacturingHold=True);a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(routes=2,cuts=len(expected),minimumDdrTraceViaDistance=min(q['distanceToDdrTraceViaMetalMm'] for q in cuts))))
