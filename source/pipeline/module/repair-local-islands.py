"""Reconnect native-check copper islands without drills, placements or existing-route changes.

Uses the local router's search helpers, with all foreign supply copper blocked.
The preservation guard must accept all pending files before they become active.
"""
import ast,gzip,json,heapq,math,hashlib
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt
import shapely
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union

ROOT=Path(__file__).resolve().parent
plan=json.loads((ROOT/'plan.json').read_text());routes=json.loads((ROOT/'routes.json').read_text())
edge=plan['edge'];P=.05
nx=round((edge['x1']-edge['x0'])/P);ny=round((edge['y1']-edge['y0'])/P)
xs=edge['x0']+(np.arange(nx)+.5)*P;ys=edge['y0']+(np.arange(ny)+.5)*P;X,Y=np.meshgrid(xs,ys)
box=json.loads((ROOT/'ddr/frozen-layout.json').read_text())['protectedBoxMm']
layers=['inner4','inner1','inner3','inner2','top','bottom']
base=(X>edge['x0']+.35)&(X<edge['x1']-.35)&(Y>edge['y0']+.35)&(Y<edge['y1']-.35)
base &= ~((X<=box[2]+.225)&(X>=box[0]-.225)&(Y>=box[1]-.225)&(Y<=box[3]+.225))
for h in plan['holes']:base &= (X-h['x'])**2+(Y-h['y'])**2 >= (h['d']/2+.5)**2
secondary=json.loads((ROOT/'frozen-inputs/protected-secondary.json').read_text());reference_free={}
for ly in layers:
 shield=unary_union([Polygon([(v['x'],v['y']) for v in w['polygon']]) for w in secondary['windows'] if w['layer']==ly])
 for width in (.1,.15,.3):reference_free[(ly,width)]=~shapely.contains_xy(shield.buffer(width/2+.15),X,Y)
power_nets={'VIN_5V','VSYS','VDD_3V3','VDD_1V8','VDD_CORE','VDD_MPU','VDDS_DDR','CM4_3V3','CM4_1V8','GPIO_IO','GPIO_1V8','PMIC_LDO2','VDDS_RTC'}
immutable_power_nets=power_nets;strict_repair=True
vias=plan['vias']+[dict(v,net=n) for n,r in routes['nets'].items() for v in r['vias']]
ddr=json.loads((ROOT/'ddr/ddr-cpu-ram.routed.json').read_text());names=json.loads((ROOT/'ddr/net-names.json').read_text())
for t in ddr['traces']:
 if t['pcb_trace_id'].startswith('ddr_lane_'):
  for v in t['route']:
   if v['route_type']=='via':vias.append(dict(x=v['x'],y=v['y'],d=v.get('via_diameter',.3),net=names[t['connection_name']]))
def poly(q):return Polygon([(v['x'],v['y']) for v in q['outer']], [[(v['x'],v['y']) for v in h] for h in q['holes']])
shapes={}
for q in json.loads((ROOT/'pours.json').read_text()):shapes.setdefault((q['layer'],q['net']),[]).append(poly(q))
shapes={k:unary_union(gs) for k,gs in shapes.items()}
lines=json.loads((ROOT/'local-carrier-routing.json').read_text())
# Outer repairs must also clear actual pads (including NC lands) and existing traces.
cj=json.loads((ROOT/'dist/module.circuit.json').read_text());cx=(edge['x0']+edge['x1'])/2;cy=(edge['y0']+edge['y1'])/2
components={q['source_component_id']:q['name'] for q in cj if q['type']=='source_component'}
pc={q['pcb_component_id']:components.get(q.get('source_component_id')) for q in cj if q['type']=='pcb_component'}
sp={q['source_port_id']:q for q in cj if q['type']=='source_port'};pp={q['pcb_port_id']:sp[q['source_port_id']] for q in cj if q['type']=='pcb_port'}
padnet=dict(plan['ballNet'])
for q in plan['parts']:
 for pin,net in q['nets'].items():padnet[q['name']+'.'+pin]=net
for q in plan['pins']:
 if q['role']!='SIG':padnet[q['conn']+'.'+q['pin']]=q['role']
for net,q in routes['nets'].items():padnet[q['conn']+'.'+q['pin']]=net
outer_shapes={}
from shapely.affinity import rotate
from shapely.geometry import box as make_box
for q in cj:
 if q['type']=='pcb_smtpad':
  ref=pc[q['pcb_component_id']]
  if ref.startswith('TP_'):continue
  port=pp.get(q.get('pcb_port_id'),{});hints=[port.get('name','')]+port.get('port_hints',[])
  net=next((padnet[ref+'.'+h] for h in hints if ref+'.'+h in padnet),'NC:'+ref+'.'+port.get('name',''))
  x,y=q['x']+cx,q['y']+cy
  g=Point(x,y).buffer(q['radius']) if q['shape']=='circle' else rotate(make_box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2),q.get('ccw_rotation',0),origin=(x,y))
  outer_shapes.setdefault((q['layer'],net),[]).append(g)
 elif q['type']=='pcb_trace':
  for a,b in zip(q['route'],q['route'][1:]):
   if a['route_type']==b['route_type']=='wire' and a['layer']==b['layer'] and a['layer'] in ('top','bottom'):
    outer_shapes.setdefault((a['layer'],q['net_name']),[]).append(LineString([(a['x']+cx,a['y']+cy),(b['x']+cx,b['y']+cy)]).buffer(a['width']/2))
outer_shapes={k:unary_union(v) for k,v in outer_shapes.items()}

# Reuse pure helpers only; importing the router would start a new transaction.
tree=ast.parse((ROOT/'route-local-carrier.py').read_text())
helpers={'cell','point','trace_width','free_grid','search','add_line'}
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in helpers],type_ignores=[]),str(ROOT/'route-local-carrier.py'),'exec'))
native_width=trace_width
def trace_width(net):return .1 if net=='GND' else native_width(net)
D=[(-1,0,1),(1,0,1),(0,-1,1),(0,1,1),(-1,-1,1.41421356),(1,-1,1.41421356),(-1,1,1.41421356),(1,1,1.41421356)]
def group_shapes(g):
 by={ly:[] for ly in layers}
 for q in g['pours']:
  if q['layer'] in by:by[q['layer']].append(poly(q))
 for v in g['vias']:
  for ly in layers:by[ly].append(Point(v['x'],v['y']).buffer(.15))
 for ly in ('top','bottom'):
  copper=outer_shapes.get((ly,net),Polygon())
  pads=list(copper.geoms) if hasattr(copper,'geoms') else [copper]
  for q in pads:
   if any(q.distance(Point(v['x'],v['y']))<.15-1e-7 for v in g['vias']):by[ly].append(q)
 return {ly:unary_union(gs) for ly,gs in by.items()}
native=json.loads((ROOT/'dist/native-connectivity.json').read_text());repairs=0;unresolved=[]
for row in sorted(native,key=lambda q:q['net']!='GND'):
 if len(row['groups'])<2:continue
 net=row['net'];groups=sorted(row['groups'],key=lambda g:len(g['vias']),reverse=True)
 live=group_shapes(groups[0])
 for group in groups[1:]:
  own=group_shapes(group);done=False
  for ly in layers:
   free=free_grid(net,ly)
   if ly in ('top','bottom'):
    obstacles=unary_union([g for (l,n),g in outer_shapes.items() if l==ly and n!=net]).buffer(trace_width(net)/2+.125)
    free &= ~shapely.contains_xy(obstacles,X,Y)
   starts=shapely.contains_xy(own[ly].buffer(-.075),X,Y)&free
   goals=shapely.contains_xy(live[ly].buffer(-.075),X,Y)&free
   if not starts.any() or not goals.any():continue
   field=distance_transform_edt(~goals)
   first=int(np.argmin(np.where(starts,field,np.inf)));x,y=point(first)
   route=search(dict(x=x,y=y),[],free,live[ly])
   if route:
    pts,_=route
    # No foreign non-ground copper may be removed by a repair.
    cut=LineString(pts).buffer(trace_width(net)/2+.125,cap_style=1,join_style=1,quad_segs=8)
    if any(n not in (net,'GND') and l==ly and g.intersection(cut).area>1e-8 for (l,n),g in shapes.items()):continue
    add_line(net,ly,pts);repairs+=1;done=True
    for l in layers:live[l]=live[l].union(own[l])
    live[ly]=live[ly].union(LineString(pts).buffer(trace_width(net)/2))
    break
  if not done:
   unresolved.append(dict(net=net,vias=group['vias']));print('UNRESOLVED',net,group['vias'][:2],flush=True)
out=[]
for (ly,net),g in shapes.items():
 for q in list(g.geoms) if hasattr(g,'geoms') else [g]:
  if q.is_empty or q.area<1e-8:continue
  out.append(dict(layer=ly,net=net,outer=[dict(x=x,y=y) for x,y in list(q.exterior.coords)[:-1]],holes=[[dict(x=x,y=y) for x,y in list(h.coords)[:-1]] for h in q.interiors],area=q.area))
for kind,value in [('plan',plan),('routes',routes),('pours',out)]:(ROOT/(kind+'.json.pending-ddr-freeze')).write_text(json.dumps(value))
(ROOT/'local-carrier-routing.json').write_text(json.dumps(lines,indent=1))
(ROOT/'local-candidate-success.json').write_text(json.dumps(dict(pendingSha256=hashlib.sha256((ROOT/'local-carrier-pending.json').read_bytes()).hexdigest(),nativeIslandRepairs=repairs,unresolved=unresolved)))
print('Prepared',repairs,'local island repairs; preservation and native checks still required.',flush=True)
