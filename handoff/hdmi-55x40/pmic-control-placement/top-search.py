#!/usr/bin/env python3
"""Read-only source-bound control packing screen; no native routing or release pass."""
import argparse, pathlib, gzip, json, hashlib, math
from shapely.geometry import Point, LineString, box
from shapely.affinity import rotate, translate
from shapely.ops import unary_union
from shapely import STRtree
p=argparse.ArgumentParser(); p.add_argument('native',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
b=gzip.decompress(a.native.read_bytes());sha=hashlib.sha256(b).hexdigest()
assert sha=='3affd4be60dfaaf688ce864dfecb53839efc0b195a40b239ec826f3ed772ee73',sha
r=json.loads(b);src={q['source_component_id']:q['name'] for q in r if q['type']=='source_component'}
pcs={src[q['source_component_id']]:q for q in r if q['type']=='pcb_component'}
names={q['pcb_component_id']:src[q['source_component_id']] for q in r if q['type']=='pcb_component'}
refs=['U_LS','C_LS_IN','C_LS_CT','R_GLOBAL_EN','U_CM4_PG3','R_PU_ID_SC','R_PU_GPIO2','R_PU_GPIO3','R_PU_SDA0','R_PU_WAKE']
def shape(q):
 x,y=q['x'],q['y'];w,h=q.get('width'),q.get('height')
 if q['shape']=='circle':return Point(x,y).buffer(q['radius'],quad_segs=16)
 if q['shape'] in ['rect','rotated_rect']:return rotate(box(x-w/2,y-h/2,x+w/2,y+h/2),q.get('ccw_rotation',0),origin=(x,y))
 if q['shape']=='rotated_pill':
  rad=min(w,h)/2;d=abs(w-h)/2;g=Point(x,y) if d==0 else LineString([(x-d,y),(x+d,y)]) if w>=h else LineString([(x,y-d),(x,y+d)])
  return rotate(g.buffer(rad,quad_segs=16),q.get('ccw_rotation',0),origin=(x,y))
 raise ValueError(q['shape'])
fixedpads=[];fixedbodies=[];ddr=[];holes=[];drills=[]
for q in r:
 t=q['type']
 if t=='pcb_smtpad' and q['layer']=='top' and names[q['pcb_component_id']] not in refs:fixedpads.append(shape(q))
 if t=='pcb_component' and q['layer']=='top' and names[q['pcb_component_id']] not in refs and not names[q['pcb_component_id']].startswith('TP_'):
  x,y=q['center']['x'],q['center']['y'];fixedbodies.append(box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2))
 if t=='pcb_hole':holes.append(Point(q['x'],q['y']).buffer(q['hole_diameter']/2));drills.append(holes[-1])
 if t=='pcb_via':
  drills.append(Point(q['x'],q['y']).buffer(q['hole_diameter']/2))
  if q['net_name'].startswith('DDR_'):ddr.append(Point(q['x'],q['y']).buffer(q['outer_diameter']/2))
 if t=='pcb_trace' and q['net_name'].startswith('DDR_'):
  for s,t in zip(q['route'],q['route'][1:]):
   if s['route_type']==t['route_type']=='wire' and s['layer']==t['layer'] and (s['x'],s['y'])!=(t['x'],t['y']):ddr.append(LineString([(s['x'],s['y']),(t['x'],t['y'])]).buffer(s['width']/2))
# Reservation for separately proposed LT3045 output capacitors: not native adoption.
reservations=[box(x-.9,.8-1.7,x+.9,.8+1.7) for x in [21,24]]
pb=unary_union(fixedpads).buffer(.15);bb=unary_union(fixedbodies+reservations).buffer(.1)
dg=unary_union(ddr).buffer(.5);dr=unary_union(drills).buffer(.2)
hb=unary_union(holes).buffer(.5);head=unary_union([Point(q['x'],q['y']).buffer(2.45) for q in r if q['type']=='pcb_hole'])
edge=box(-27.3,-19.8,27.3,19.8)
targets={'U_LS':(14.6,-.2,90),'C_LS_IN':(17.2,-.6,0),'C_LS_CT':(13.8,3.,90),'R_GLOBAL_EN':(14.7,2.6,90),'U_CM4_PG3':(20,16,0),'R_PU_ID_SC':(14.5,14,0),'R_PU_GPIO2':(13,16,0),'R_PU_GPIO3':(15,16,90),'R_PU_SDA0':(12,14,90),'R_PU_WAKE':(14,4,270)}
results={};selected=[];placedpads=[];placedbodies=[]
for ref in refs:
 c=pcs[ref];cx,cy=c['center']['x'],c['center']['y'];pads=[shape(q) for q in r if q['type']=='pcb_smtpad' and q['pcb_component_id']==c['pcb_component_id']]
 basebody=box(cx-c['width']/2,cy-c['height']/2,cx+c['width']/2,cy+c['height']/2)
 tx,ty,tr=targets[ref];candidates=[]
 # Grid sorted by proximity so a bounded result needs no million-placement materialization.
 poses=[(xi/5,yi/5,rot) for xi in range(55,131) for yi in range(-18,91) for rot in [0,90,180,270]]
 poses.sort(key=lambda z:(z[0]-tx)**2+(z[1]-ty)**2+(.1 if z[2]!=tr else 0))
 for x,y,rot in poses:
  angle=(rot-c['rotation'])%360
  body=translate(rotate(basebody,angle,origin=(cx,cy)),x-cx,y-cy)
  if not edge.covers(body) or body.intersects(bb) or body.intersects(hb) or body.intersects(head):continue
  if any(body.distance(t)<.1-1e-8 for t in placedbodies):continue
  pp=[translate(rotate(g,angle,origin=(cx,cy)),x-cx,y-cy) for g in pads]
  if any(not edge.covers(g) or g.intersects(pb) or g.intersects(dg) or g.intersects(dr) or any(g.distance(t)<.15-1e-8 for t in placedpads) for g in pp):continue
  cand=dict(centerMm=[x,y],rotationDeg=rot,side='top',distanceFromPreferredMm=round(math.hypot(x-tx,y-ty),4),bodyPadEdgeDrillProjectedDdrScreenPassed=True)
  candidates.append(cand)
  if len(candidates)==8:break
 if candidates:
  best=candidates[0];x,y=best['centerMm'];ang=(best['rotationDeg']-c['rotation'])%360
  placedbodies.append(translate(rotate(basebody,ang,origin=(cx,cy)),x-cx,y-cy));placedpads.extend(translate(rotate(g,ang,origin=(cx,cy)),x-cx,y-cy) for g in pads);selected.append(dict(ref=ref,**best))
 results[ref]=candidates
out=dict(nativeSha256=sha,scriptSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),scope=__doc__,fixedPadCount=len(fixedpads),fixedBodyCount=len(fixedbodies),ddrPrimitives=len(ddr),movingRefs=refs,selected=selected,candidates=results,
 algorithm='Sequential nearest-preferred greedy grid 0.2mm, all four TOP rotations, earlier selected parts fixed; not a complete or optimal search',
 extraReservation='Two hypothetical TOP1206 bodies1.8x3.4 at21/24,+.8 for separate LT3045 proposal',
 screwHeadKeepout='Engineering4.5mm diameter plus.2mm radial assembly target, not a vendor requirement',
 scopeLimitations=['Native component envelopes only; no complete primary body/height proof','Retained non-DDR traces, vias outer copper and pours not treated as movable here or qualified','No control routes added or source/native records changed','Underlying v17 smallLDO2/body conflict and PMIC routing remain unresolved','Capacitor electrical loop and ULS/PG3 sequence not qualified'],
 allRequestedPacked=len(selected)==len(refs),inputNativeModified=False,wholeBoardConnectivityPassed=False,manufacturingHold=True)
a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'sha':sha,'selected':selected,'allRequestedPacked':out['allRequestedPacked']},indent=2))
