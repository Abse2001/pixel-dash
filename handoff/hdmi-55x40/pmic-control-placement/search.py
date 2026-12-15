#!/usr/bin/env python3
"""Read-only source-bound control packing screen; no native routing or release pass."""
import argparse, pathlib, gzip, json, hashlib, math
from shapely.geometry import Point, LineString, box
from shapely.affinity import rotate, translate, scale
from shapely.ops import unary_union
from shapely import STRtree
p=argparse.ArgumentParser(); p.add_argument('native',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--reserve',type=pathlib.Path,action='append',default=[]);p.add_argument('--body-facts',type=pathlib.Path,default=pathlib.Path(__file__).resolve().parent.parent/'package-body-facts/reviewed-package-facts.json');a=p.parse_args()
factsraw=a.body_facts.read_bytes();facts_sha=hashlib.sha256(factsraw).hexdigest();assert facts_sha=='e3f800d3a55c4b27930d988bc27126ef08a99edb971efe037639e8669096b765';facts=json.loads(factsraw);assert facts['families']['DBV0006A']['conservativeBodyXYIncludingFlashMaxMm']==[2.25,3.55]
b=gzip.decompress(a.native.read_bytes());sha=hashlib.sha256(b).hexdigest()
assert sha=='3affd4be60dfaaf688ce864dfecb53839efc0b195a40b239ec826f3ed772ee73',sha
r=json.loads(b);src={q['source_component_id']:q['name'] for q in r if q['type']=='source_component'}
pcs={src[q['source_component_id']]:q for q in r if q['type']=='pcb_component'}
names={q['pcb_component_id']:src[q['source_component_id']] for q in r if q['type']=='pcb_component'}
refs=['U_LS','C_LS_IN','C_LS_CT','R_GLOBAL_EN','U_CM4_PG3','C_CM4_PG3','R_PU_ID_SC','R_PU_GPIO2','R_PU_GPIO3','R_PU_SDA0','R_PU_WAKE']
def shape(q):
 x,y=q['x'],q['y'];w,h=q.get('width'),q.get('height')
 if q['shape']=='circle':return Point(x,y).buffer(q['radius'],quad_segs=16)
 if q['shape'] in ['rect','rotated_rect']:return rotate(box(x-w/2,y-h/2,x+w/2,y+h/2),q.get('ccw_rotation',0),origin=(x,y))
 if q['shape']=='rotated_pill':
  rad=min(w,h)/2;d=abs(w-h)/2;g=Point(x,y) if d==0 else LineString([(x-d,y),(x+d,y)]) if w>=h else LineString([(x,y-d),(x,y+d)])
  return rotate(g.buffer(rad,quad_segs=16),q.get('ccw_rotation',0),origin=(x,y))
 raise ValueError(q['shape'])
fixedpads={'top':[],'bottom':[]};fixedbodies={'top':[],'bottom':[]};ddr=[];holes=[];drills=[]
for q in r:
 t=q['type']
 if t=='pcb_smtpad' and names[q['pcb_component_id']] not in refs:fixedpads[q['layer']].append(shape(q))
 if t=='pcb_component' and names[q['pcb_component_id']] not in refs and not names[q['pcb_component_id']].startswith('TP_'):
  x,y=q['center']['x'],q['center']['y'];fixedbodies[q['layer']].append(box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2))
 if t=='pcb_hole':holes.append(Point(q['x'],q['y']).buffer(q['hole_diameter']/2));drills.append(holes[-1])
 if t=='pcb_via':
  drills.append(Point(q['x'],q['y']).buffer(q['hole_diameter']/2))
  if q['net_name'].startswith('DDR_'):ddr.append(Point(q['x'],q['y']).buffer(q['outer_diameter']/2))
 if t=='pcb_trace' and q['net_name'].startswith('DDR_'):
  for s,t in zip(q['route'],q['route'][1:]):
   if s['route_type']==t['route_type']=='wire' and s['layer']==t['layer'] and (s['x'],s['y'])!=(t['x'],t['y']):ddr.append(LineString([(s['x'],s['y']),(t['x'],t['y'])]).buffer(s['width']/2))
# Reservations are independent source-only proposals, not native adoption.
reserved=[]
for f in a.reserve:
 raw=f.read_bytes();rr=json.loads(raw);reserved.append(dict(file=f.name,sha256=hashlib.sha256(raw).hexdigest()))
 for q in rr:
  if q['type']=='pcb_smtpad':fixedpads[q['layer']].append(shape(q))
  if q['type']=='pcb_component':
   x,y=q['center']['x'],q['center']['y'];fixedbodies[q['layer']].append(box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2))
reservations=[box(x-.9,.8-1.7,x+.9,.8+1.7) for x in [21,24]]
pb={k:unary_union(v).buffer(.15) for k,v in fixedpads.items()};bb={k:unary_union(v+(reservations if k=='top' else [])).buffer(.1) for k,v in fixedbodies.items()}
dg=unary_union(ddr).buffer(.5);dr=unary_union(drills).buffer(.2)
hb=unary_union(holes).buffer(.5);head=unary_union([Point(q['x'],q['y']).buffer(2.45) for q in r if q['type']=='pcb_hole'])
edge=box(-27.3,-19.8,27.3,19.8)
targets={'U_LS':(14.6,-.2,90),'C_LS_IN':(17.2,-.6,0),'C_LS_CT':(13.8,3.,90),'R_GLOBAL_EN':(14.7,2.6,90),'U_CM4_PG3':(20,16,0),'C_CM4_PG3':(21.3,18.4,90),'R_PU_ID_SC':(14.5,14,0),'R_PU_GPIO2':(13,16,0),'R_PU_GPIO3':(15,16,90),'R_PU_SDA0':(12,14,90),'R_PU_WAKE':(14,4,270)}
results={};selected=[];placedpads={'top':[],'bottom':[]};placedbodies={'top':[],'bottom':[]}
def transform(g,cx,cy,x,y,rot,old,side):
 z=rotate(g,(rot-old)%360,origin=(cx,cy))
 if side=='bottom':z=scale(z,xfact=-1,yfact=1,origin=(cx,cy))
 return translate(z,x-cx,y-cy)
for ref in refs:
 c=pcs[ref];cx,cy=c['center']['x'],c['center']['y'];pads=[shape(q) for q in r if q['type']=='pcb_smtpad' and q['pcb_component_id']==c['pcb_component_id']]
 # Native DBV land extents are not resin bodies. Primary DBV0006A allows
 # 0.25mm flash/protrusion PER SIDE beyond 1.75x3.05mm barebody.
 bw,bh=(2.25,3.55) if ref in ['U_LS','U_CM4_PG3'] else (c['width'],c['height'])
 assert ref not in ['U_LS','U_CM4_PG3'] or c['rotation']==0
 basebody=box(cx-bw/2,cy-bh/2,cx+bw/2,cy+bh/2)
 tx,ty,tr=targets[ref];candidates=[]
 preferred_side=None
 owner={'C_LS_IN':('U_LS',1),'C_LS_CT':('U_LS',4),'C_CM4_PG3':('U_CM4_PG3',4)}.get(ref)
 if owner:
  ownerref,pin=owner;pose=next((z for z in selected if z['ref']==ownerref),None)
  if pose:
   oc=pcs[ownerref];sps={q['source_port_id']:q for q in r if q['type']=='source_port'};pps={q['pcb_port_id']:q for q in r if q['type']=='pcb_port'}
   op=next(q for q in r if q['type']=='pcb_smtpad' and q['pcb_component_id']==oc['pcb_component_id'] and sps[pps[q['pcb_port_id']]['source_port_id']]['pin_number']==pin)
   g=transform(Point(op['x'],op['y']),oc['center']['x'],oc['center']['y'],*pose['centerMm'],pose['rotationDeg'],oc['rotation'],pose['side'])
   tx,ty=g.x,g.y;preferred_side=pose['side']
 # Grid sorted by proximity so a bounded result needs no million-placement materialization.
 poses=[(xi/5,yi/5,rot,side) for xi in range(-130,131) for yi in range(-90,91) for rot in [0,90,180,270] for side in ['top','bottom']]
 poses.sort(key=lambda z:(z[0]-tx)**2+(z[1]-ty)**2+(.1 if z[2]!=tr else 0)+(.25 if z[3]=='bottom' else 0))
 for x,y,rot,side in poses:
  if preferred_side and side!=preferred_side:continue
  body=transform(basebody,cx,cy,x,y,rot,c['rotation'],side)
  if not edge.covers(body) or body.intersects(bb[side]) or body.intersects(hb) or body.intersects(head):continue
  if any(body.distance(t)<.1-1e-8 for t in placedbodies[side]):continue
  pp=[transform(g,cx,cy,x,y,rot,c['rotation'],side) for g in pads]
  if any(not edge.covers(g) or g.intersects(pb[side]) or g.intersects(dg) or g.intersects(dr) or any(g.distance(t)<.15-1e-8 for t in placedpads[side]) for g in pp):continue
  cand=dict(centerMm=[x,y],rotationDeg=rot,side=side,distanceFromPreferredMm=round(math.hypot(x-tx,y-ty),4),bodyPadEdgeDrillProjectedDdrScreenPassed=True)
  candidates.append(cand)
  if len(candidates)==8:break
 if candidates:
  best=candidates[0];x,y=best['centerMm'];side=best['side']
  placedbodies[side].append(transform(basebody,cx,cy,x,y,best['rotationDeg'],c['rotation'],side));placedpads[side].extend(transform(g,cx,cy,x,y,best['rotationDeg'],c['rotation'],side) for g in pads);selected.append(dict(ref=ref,**best))
 results[ref]=candidates
out=dict(nativeSha256=sha,scriptSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),scope=__doc__,fixedPadCount={k:len(v) for k,v in fixedpads.items()},fixedBodyCount={k:len(v) for k,v in fixedbodies.items()},ddrPrimitives=len(ddr),movingRefs=refs,selected=selected,candidates=results,
 algorithm='Sequential nearest-preferred fullboard grid0.2mm/both sides/four rotations. C_LS_IN/C_LS_CT/C_CM4_PG3 same side as owner IC, ranked by VIN/CT pin distance. Earlier selected parts fixed; no guarantee of completeness/optimum.',
 extraReservation='Two hypothetical TOP1206 bodies1.8x3.4 at21/24,+.8 for separate LT3045 proposal',
 reservedSourceFragments=reserved,
 selectedDbv6BodyOverride=dict(refs=['U_LS','U_CM4_PG3'],canonicalXyMm=[2.25,3.55],bareXyMm=[1.75,3.05],flashEachSideMm=.25,heightMaxMm=1.45,factsSha256=facts_sha,factsRepoPath='handoff/hdmi-55x40/package-body-facts/reviewed-package-facts.json',basis='PrimaryTI DBV0006A conservative flash-inclusive body, canonicalpin1lefttop atrotation0; independent power-agent review'),
 screwHeadKeepout='Engineering4.5mm diameter plus.2mm radial assembly target, not a vendor requirement',
 scopeLimitations=['Native component envelopes only; no complete primary body/height proof','Retained non-DDR traces, vias outer copper and pours not treated as movable here or qualified','No control routes added or source/native records changed','Underlying v17 smallLDO2/body conflict and PMIC routing remain unresolved','Capacitor electrical loop and ULS/PG3 sequence not qualified'],
 allRequestedPacked=len(selected)==len(refs),inputNativeModified=False,wholeBoardConnectivityPassed=False,manufacturingHold=True)
a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'sha':sha,'selected':selected,'allRequestedPacked':out['allRequestedPacked']},indent=2))
