#!/usr/bin/env python3
"""Actual bore diameter and scoped hole-to-foreign-copper checks, with analytic line/circle distances."""
import argparse,hashlib,json,math
from pathlib import Path
from shapely.geometry import Point,LineString,Polygon,box
from shapely import STRtree
p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('--expected-native-sha256',required=True);a=p.parse_args();raw=a.native.read_bytes();digest=hashlib.sha256(raw).hexdigest()
if digest!=a.expected_native_sha256:raise SystemExit('Native digest mismatch')
c=json.loads(raw);vias=[r for r in c if r['type']=='pcb_via'];records=[];bounds=[];findings=[]
def add(kind,net,layer,geometry,radius,ident):
 records.append((kind,net,layer,geometry,radius,ident));x,y,z,w=geometry.bounds;bounds.append(box(x-radius,y-radius,z+radius,w+radius))
for r in c:
 if r['type']=='pcb_trace':
  for i,(x,y) in enumerate(zip(r['route'],r['route'][1:])):
   if x['route_type']==y['route_type']=='wire' and x['layer']==y['layer']:
    add('trace',r['net_name'],x['layer'],LineString([(x['x'],x['y']),(y['x'],y['y'])]),x['width']/2,r['pcb_trace_id']+':'+str(i))
 elif r['type']=='pcb_copper_pour' and r['layer'].startswith('inner'):
  b=r['brep_shape'];g=Polygon([(v['x'],v['y']) for v in b['outer_ring']['vertices']], [[(v['x'],v['y']) for v in h['vertices']] for h in b.get('inner_rings',[])])
  if not g.is_valid:raise ValueError('Invalid inner pour '+r['pcb_copper_pour_id'])
  add('innerPour',r['net_name'],r['layer'],g,0,r['pcb_copper_pour_id'])
 elif r['type']=='pcb_via':
  for layer in r['layers']:
   if layer.startswith('inner'):add('innerViaLand',r['net_name'],layer,Point(r['x'],r['y']),r['outer_diameter']/2,r['pcb_via_id'])
tree=STRtree(bounds);minimum={};layers={'top','inner1','inner2','inner3','inner4','bottom'}
for v in vias:
 radius=v['hole_diameter']/2
 if v['outer_diameter']<.25-1e-9:findings.append({'via':v['pcb_via_id'],'rule':'minimumViaOuterDiameter0.250mm','observedMm':v['outer_diameter']})
 if v['hole_diameter']<.15-1e-9:findings.append({'via':v['pcb_via_id'],'rule':'minimumDrill0.150mm','observedMm':v['hole_diameter']})
 if set(v['layers'])!=layers:findings.append({'via':v['pcb_via_id'],'rule':'throughOnlySixLayer'})
 point=Point(v['x'],v['y']);reach=radius+.2
 for i in tree.query(box(v['x']-reach,v['y']-reach,v['x']+reach,v['y']+reach)):
  kind,net,layer,g,r,ident=records[i]
  if net==v['net_name']:continue
  distance=point.distance(g)-r-radius;minimum[kind]=min(minimum.get(kind,math.inf),distance)
  if distance<.2-1e-6:findings.append({'via':v['pcb_via_id'],'foreign':ident,'kind':kind,'layer':layer,'clearanceMm':distance,'rule':'holeToForeignTraceOrInnerCopper0.200mm'})
wall=min((math.hypot(x['x']-y['x'],x['y']-y['y'])-(x['hole_diameter']+y['hole_diameter'])/2 for i,x in enumerate(vias) for y in vias[i+1:]),default=None)
if wall is not None and wall<.2-1e-6:findings.append({'rule':'viaHoleWallToWall0.200mm','observedMm':wall})
if any(r['type']=='pcb_plated_hole' for r in c):findings.append({'rule':'Non-via plated pad-hole rule requires explicit implementation; no blanket via-rule waiver'})
r={'nativeSha256':digest,'checkerSha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'viaCount':len(vias),'minimumActualDrillMm':min((v['hole_diameter'] for v in vias),default=None),'minimumScopedClearanceMm':minimum,'minimumViaWallToWallMm':wall,'nominalRulesSource':'https://jlcpcb.com/capabilities/Capabilities','findings':findings,'passed':bool(vias) and not findings,'scope':'0.150/0.250mm nominal actual via drill/land diameters, six-layer through vias, 0.200mm via-hole wall spacing, 0.200mm bore-wall to foreign traces/all layers and inner pours/via lands. Analytic capsule/circle distances; outer-pour/pad and non-via plated pad-hole rules are separate. Supplier positional/process tolerances are not qualified by nominal CAD. Not manufacturing approval.','manufacturingApproval':False};print(json.dumps(r,indent=2));raise SystemExit(not r['passed'])
