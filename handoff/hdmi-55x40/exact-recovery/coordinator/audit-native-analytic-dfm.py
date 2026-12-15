#!/usr/bin/env python3
"""Analytic native copper clearance screen. Circle/round-track distances use core distance minus radii.
Broad-phase polygons only select candidates; they do not determine acceptance distances.
Drill-specific, CAM, physical assembly/body and electrical checks remain separate.
"""
import argparse,hashlib,json,math
from pathlib import Path
from collections import defaultdict
import shapely
from shapely import STRtree
from shapely.geometry import Point,LineString,Polygon,box
from shapely.affinity import rotate
p=argparse.ArgumentParser(description=__doc__);p.add_argument('native',type=Path);p.add_argument('module',type=Path);p.add_argument('--expected-native-sha256',choices=['957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8','850e9f8cc33b0cdf3b561b5e075b5fe397d9cb824be2870e47b9d67b235aee33','5f0dbdccd268ae7019fff969cc395c500adc8f9d9bc7bdc8e57471a0b83cc53e'],default='957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8');a=p.parse_args()
raw=a.native.read_bytes();sha=hashlib.sha256(raw).hexdigest()
if sha!=a.expected_native_sha256:raise SystemExit('BLOCKED: native SHA mismatch')
c=json.loads(raw);plan=json.loads((a.module/'plan.json').read_text());routes=json.loads((a.module/'routes.json').read_text());edge=plan['edge'];cx=(edge['x0']+edge['x1'])/2;cy=(edge['y0']+edge['y1'])/2
padnet=dict(plan['ballNet'])
for q in plan['parts']:
 for pin,n in q['nets'].items():padnet[q['name']+'.'+pin]=n
for q in plan['pins']:
 if q['role']!='SIG':padnet[q['conn']+'.'+q['pin']]=q['role']
for n,q in routes['nets'].items():padnet[q['conn']+'.'+q['pin']]=n
sc={r['source_component_id']:r['name'] for r in c if r['type']=='source_component'};pc={r['pcb_component_id']:sc[r['source_component_id']] for r in c if r['type']=='pcb_component'};sp={r['source_port_id']:r for r in c if r['type']=='source_port'};pp={r['pcb_port_id']:sp[r['source_port_id']] for r in c if r['type']=='pcb_port'}
rows=defaultdict(list);widths=[];transitions=[];omitted_tp=[];maxradius=0

def add(layer,net,kind,identity,core,radius=0,ref=None):
 global maxradius
 if not core.is_valid:raise ValueError('Invalid geometry:'+identity)
 maxradius=max(maxradius,radius)
 broad=core.buffer(radius,quad_segs=32) if radius else core
 rows[layer].append(dict(net=net,kind=kind,id=identity,core=core,radius=radius,broad=broad,ref=ref))
for q in c:
 t=q['type']
 if t=='pcb_smtpad':
  ref=pc[q['pcb_component_id']]
  if ref.startswith('TP_'):omitted_tp.append(q['pcb_smtpad_id']);continue
  port=pp.get(q.get('pcb_port_id'),{});hints=[port.get('name','')]+port.get('port_hints',[]);key=next((ref+'.'+h for h in hints if ref+'.'+h in padnet),ref+'.'+port.get('name',''));net=padnet.get(key,'NC:'+key);x,y=q['x']+cx,q['y']+cy
  if q['shape']=='circle':add(q['layer'],net,'pad',q['pcb_smtpad_id'],Point(x,y),q['radius'],ref)
  elif q['shape'] in ('rect','rotated_rect'):add(q['layer'],net,'pad',q['pcb_smtpad_id'],rotate(box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2),q.get('ccw_rotation',0),origin=(x,y)),ref=ref)
  elif q['shape']=='rotated_pill':
   radius=min(q['width'],q['height'])/2
   if abs(q['radius']-radius)>1e-9:raise ValueError('Non-capsule pill radius')
   delta=abs(q['width']-q['height'])/2
   core=Point(x,y) if delta==0 else LineString([(x-delta,y),(x+delta,y)]) if q['width']>=q['height'] else LineString([(x,y-delta),(x,y+delta)])
   add(q['layer'],net,'pad',q['pcb_smtpad_id'],rotate(core,q.get('ccw_rotation',0),origin=(x,y)),radius,ref)
  else:raise ValueError('Unsupported pad:'+q['shape'])
 elif t=='pcb_trace':
  for i,(x,y) in enumerate(zip(q['route'],q['route'][1:])):
   if x.get('route_type')==y.get('route_type')=='wire' and x['layer']==y['layer']:
    if (x['x'],x['y'])==(y['x'],y['y']):continue
    widths.append((x['width'],q['pcb_trace_id'],i));add(x['layer'],q['net_name'],'track',q['pcb_trace_id']+':'+str(i),LineString([(x['x']+cx,x['y']+cy),(y['x']+cx,y['y']+cy)]),x['width']/2)
   elif {x.get('route_type'),y.get('route_type')}=={'wire','via'}:transitions.append(q['pcb_trace_id'])
   else:raise ValueError('Unsupported route transition:'+q['pcb_trace_id'])
 elif t=='pcb_via':
  for ly in q['layers']:add(ly,q['net_name'],'via',q['pcb_via_id'],Point(q['x']+cx,q['y']+cy),q['outer_diameter']/2)
 elif t=='pcb_copper_pour':
  b=q['brep_shape'];g=Polygon([(v['x']+cx,v['y']+cy) for v in b['outer_ring']['vertices']], [[(v['x']+cx,v['y']+cy) for v in ring['vertices']] for ring in b.get('inner_rings',[])])
  add(q['layer'],q['net_name'],'pour',q['pcb_copper_pour_id'],g)
mins={};counts=defaultdict(int);bad=[];tol=1e-6

def result(rule,d,minimum,where):
 counts[rule]+=1
 if rule not in mins or d<mins[rule]['minimumMm']:mins[rule]=dict(minimumMm=d,requiredMm=minimum,witness=where)
 if d<minimum-tol:bad.append(dict(rule=rule,distanceMm=d,requiredMm=minimum,**where))
def spacing(x,y):return max(0,x['core'].distance(y['core'])-x['radius']-y['radius'])
for ly,r in rows.items():
 tree=STRtree([q['broad'] for q in r])
 for i,x in enumerate(r):
  # .201mm broad collar exceeds the largest .15mm pair rule by .051mm.
  # The maximum inward approximation bound is computed below and must be smaller.
  for j in tree.query(x['broad'],predicate='dwithin',distance=.201):
   if j<=i:continue
   y=r[j]
   if x['net']==y['net']:continue
   d=spacing(x,y);w=dict(layer=ly,objects=[x['id'],y['id']],kinds=[x['kind'],y['kind']],nets=[x['net'],y['net']]);result('foreignCopperSpacing',d,.09,w)
   if x['kind']==y['kind']=='pad':result('differentNetSmdPadSpacing',d,.15,w)
   elif {x['kind'],y['kind']}=={'pad','track'}:
    pad=x if x['kind']=='pad' else y;bga=pad['ref'] in ('U1','U_DDR');result('bgaPadToTrack' if bga else 'smdPadToTrack',d,.09 if bga else .1,w)
board=next(q for q in c if q['type']=='pcb_board');outline=Polygon([(v['x']+cx,v['y']+cy) for v in board['outline']])
for ly,r in rows.items():
 for x in r:
  d=x['core'].distance(outline.boundary)-x['radius'] if outline.covers(x['core']) else -1
  result('copperToRoutedBoardEdge',d,.2,dict(layer=ly,object=x['id'],kind=x['kind'],net=x['net']))
for width,ident,index in widths:result('traceWidth',width,.09,dict(trace=ident,segment=index))
for hole in (q for q in c if q['type']=='pcb_hole'):
 point=Point(hole['x']+cx,hole['y']+cy)
 for ly,r in rows.items():
  for x in r:
   if x['kind']=='track':result('npthToTrack',point.distance(x['core'])-x['radius']-hole['hole_diameter']/2,.2,dict(hole=hole['pcb_hole_id'],layer=ly,track=x['id']))
# Verify every skipped wire/via hint capsule is contained by an actual same-net land.
vias=[q for q in c if q['type']=='pcb_via'];uncovered=[];hintpairs=0
for q in c:
 if q['type']!='pcb_trace':continue
 for x,y in zip(q['route'],q['route'][1:]):
  if {x.get('route_type'),y.get('route_type')}!={'wire','via'}:continue
  hintpairs+=1;wire=x if x['route_type']=='wire' else y;hint=y if y['route_type']=='via' else x
  def inside(v):return v['net_name']==q['net_name'] and wire['layer'] in v['layers'] and all(math.hypot(z['x']-v['x'],z['y']-v['y'])+wire['width']/2<=v['outer_diameter']/2+1e-9 for z in (wire,hint))
  if not any(inside(v) for v in vias):uncovered.append(q['pcb_trace_id'])
error=maxradius*(1-math.cos(math.pi/128))
assert .201-.15>2*error,'Broad-phase collar insufficient'
report=dict(nativeSha256=sha,checkerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),inputSha256={n:hashlib.sha256((a.module/n).read_bytes()).hexdigest() for n in ['plan.json','routes.json']},shapelyVersion=shapely.__version__,toleranceMm=tol,traceSegments=len(widths),physicalPrimitives=sum(map(len,rows.values())),omittedTpPads=omitted_tp,wireViaHintPairsCovered=hintpairs,uncoveredWireViaHints=sorted(set(uncovered)),maxBroadPhaseInwardErrorMm=error,broadPhaseCollarMm=.201,minimumByRule=mins,comparisonsByRule=dict(counts),findingCount=len(bad),findings=bad,passed=not bad and not uncovered,scope=__doc__,manufacturingApproval=False,limitations=['Signed distances use native BREP polygons, analytic discs/capsules (including pill pads) and rotated rectangles; process tolerances are not modeled.','Rules checked are general multilayer1oz spacing, pad/track, pad/pad, trace width, routed edge and NPTH-to-track only.','Drill-specific classes, finished CAM mask/paste/artwork, bodies, supplier process acceptance and electrical qualification remain separate.','The existing production convention omitting TP_ pads is explicit; no native bytes are changed.'])
print(json.dumps(report,indent=2));raise SystemExit(0 if report['passed'] else 1)
