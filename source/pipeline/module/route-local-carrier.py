"""Route added carrier connections outside the DDR lock; keep all saved copper elsewhere."""
import json,heapq,math,hashlib,sys,os
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
import shapely
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
ROOT=Path(__file__).resolve().parent
pending=json.loads((ROOT/'local-carrier-pending.json').read_text());plan=pending['plan'];routes=pending['routes']
import gzip
original=json.loads(gzip.decompress((ROOT/'frozen-inputs/baseline-model.json.gz').read_bytes()))['pours'];shapes={}
for p in original:shapes.setdefault((p['layer'],p['net']),[]).append(Polygon([(q['x'],q['y']) for q in p['outer']], [[(q['x'],q['y']) for q in r] for r in p['holes']]))
shapes={k:unary_union(v) for k,v in shapes.items()}
if pending.get('gpio'):
 import importlib.util
 spec=importlib.util.spec_from_file_location('gpio_planes',ROOT/'gpio-power-planes.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 shapes=module.partition(shapes,pending)
# The retained carrier SD-power tail remains physical reference copper beneath SD_DAT3.
# Its old pull-up was relocated to the CPU input side; all remaining contacts are output-side.
key=('inner4','SD_PWR_ON')
if pending.get('gpio') and key in shapes:
 tail=shapes[key]
 contacts=[v['net'] for v in plan['vias']+[dict(v,net=n) for n,r in routes['nets'].items() for v in r['vias']] if tail.distance(Point(v['x'],v['y']))<v['d']/2-1e-7]
 assert contacts and set(contacts)=={'SD_PWR_ON_OUT'}, 'SD power tail still touches the raw CPU domain'
 shapes[('inner4','SD_PWR_ON_OUT')]=shapes.pop(key)
original_shapes=dict(shapes)
immutable_power_nets={'VDDS_DDR','VDD_CORE','VDD_MPU','VDD_1V8','VDDS_RTC','DDR_VREF','VIN_5V','VSYS'}
strict_repair=False
power_nets={'VIN_5V','VSYS','VDD_3V3','VDD_1V8','VDD_CORE','VDD_MPU','VDDS_DDR','CM4_3V3','CM4_1V8','GPIO_IO','GPIO_1V8','PMIC_LDO2','VDDS_RTC'}
# Remove stale manufacturing candidates before beginning a new transaction.
for name in ('plan','routes','pours'):(ROOT/(name+'.json.pending-ddr-freeze')).unlink(missing_ok=True)
(ROOT/'local-candidate-success.json').unlink(missing_ok=True)
fingerprint=hashlib.sha256(json.dumps({k:pending[k] for k in ('plan','routes','additions','innerLinks')},sort_keys=True).encode()+Path(__file__).read_bytes()+(ROOT/'frozen-inputs/protected-secondary.json').read_bytes()+(ROOT/'power-spines.py').read_bytes()).hexdigest()
new=pending['additions']
if pending.get('gpio'):
 for v in pending['gpio']['changes']:new.append({k:val for k,val in dict(v,net=v['newNet'],_reclassified=True).items() if k not in ('oldNet','newNet')})
if pending.get('gpio'):
 known={v['name'] for v in new}
 for v in plan['vias']:
  if v['net'] in ('VDD_3V3','PMIC_LDO2') and v['name'] not in known:new.append(dict(v,_unchanged=True))
layers=['inner4','inner1','inner3','inner2','top','bottom'];edge=plan['edge'];P=.05
nx=int(round((edge['x1']-edge['x0'])/P));ny=int(round((edge['y1']-edge['y0'])/P));xs=edge['x0']+(np.arange(nx)+.5)*P;ys=edge['y0']+(np.arange(ny)+.5)*P;X,Y=np.meshgrid(xs,ys)
box=json.loads((ROOT/'ddr/frozen-layout.json').read_text())['protectedBoxMm']
secondary=json.loads((ROOT/'frozen-inputs/protected-secondary.json').read_text())
base=(X>edge['x0']+.35)&(X<edge['x1']-.35)&(Y>edge['y0']+.35)&(Y<edge['y1']-.35)
base &= ~((X<=box[2]+.225)&(X>=box[0]-.225)&(Y>=box[1]-.225)&(Y<=box[3]+.225))
for h in plan['holes']:base &= (X-h['x'])**2+(Y-h['y'])**2 >= (h['d']/2+.5)**2
reference_free={}
for ly in layers:
 shield=unary_union([Polygon([(v['x'],v['y']) for v in w['polygon']]) for w in secondary['windows'] if w['layer']==ly])
 for width in (.1,.15,.3):reference_free[(ly,width)]=~shapely.contains_xy(shield.buffer(width/2+.15),X,Y)
# Existing DDR vias are immutable and must also be kept clear on every inner layer.
vias=plan['vias']+[dict(v,net=n) for n,r in routes['nets'].items() for v in r['vias']]
ddr=json.loads((ROOT/'ddr/ddr-cpu-ram.routed.json').read_text());names=json.loads((ROOT/'ddr/net-names.json').read_text())
for t in ddr['traces']:
 if t['pcb_trace_id'].startswith('ddr_lane_'):
  for v in t['route']:
   if v['route_type']=='via':vias.append(dict(x=v['x'],y=v['y'],d=v.get('via_diameter',.3),net=names[t['connection_name']]))
by_name={v['name']:v for v in plan['vias']};lines=[]
def checkpoint(exc_type,exc,tb):
 data=dict(fingerprint=fingerprint,plan=plan,routes=routes,new=new,lines=lines,shapes=[dict(layer=k[0],net=k[1],wkb=shapely.to_wkb(g,hex=True)) for k,g in shapes.items()])
 (ROOT/'routing-progress.json').write_text(json.dumps(data))
 sys.__excepthook__(exc_type,exc,tb)
sys.excepthook=checkpoint
if os.environ.get('RESUME')=='1' and (ROOT/'routing-progress.json').exists():
 saved=json.loads((ROOT/'routing-progress.json').read_text())
 if saved['fingerprint']==fingerprint:
  plan=saved['plan'];routes=saved['routes'];new=saved['new'];lines=saved['lines'];shapes={(q['layer'],q['net']):shapely.from_wkb(q['wkb']) for q in saved['shapes']}
  vias=plan['vias']+[dict(v,net=n) for n,r in routes['nets'].items() for v in r['vias']];by_name={v['name']:v for v in plan['vias']}
  print('Resuming local copper transaction',flush=True)
# New through-via antipads are cut only outside the preserved DDR region.
for v in new:
 if v.get('_unchanged') or v.get('_reclassified'):continue
 if box[0]<=v['x']<=box[2] and box[1]<=v['y']<=box[3]:continue
 hole=Point(v['x'],v['y']).buffer(v['d']/2+.125,quad_segs=16)
 for key in list(shapes):
  if key[1]!=v['net']:shapes[key]=shapes[key].difference(hole)
# Reused signal drills retain every original foreign-power antipad. Only their old signal net is isolated.
for v in pending.get('reclassifiedVias',[]):
 hole=Point(v['x'],v['y']).buffer(.275,quad_segs=16)
 for key in list(shapes):
  if key[1]==v['oldNet']:shapes[key]=shapes[key].difference(hole)
critical_after_drills={k:g for k,g in shapes.items() if k[1] in immutable_power_nets}
import importlib.util
spec=importlib.util.spec_from_file_location('power_spines',ROOT/'power-spines.py');spine_module=importlib.util.module_from_spec(spec);spec.loader.exec_module(spine_module)
power_keep=spine_module.reserve({k:g for k,g in original_shapes.items() if k[1] in power_nets},vias,layers,X,Y,P,edge)
power_keep_distance={k:distance_transform_edt(~a)*P for k,a in power_keep.items()}
def cell(v):return int((v['y']-edge['y0'])/P)*nx+int((v['x']-edge['x0'])/P)
def point(c):return (float(xs[c%nx]),float(ys[c//nx]))
def trace_width(net):
 if net=='CM4_1V8' and globals().get('routing_target')=='V_U_CM4_PG1_pin5':return .1 # microamp supervisor sense spur
 return .3 if net=='CM4_DUMP_DRAIN' else .15 if net in power_nets or net=='GND' else .1
def free_grid(net,layer):
 clearance=trace_width(net)/2+.105
 free=base & reference_free[(layer,trace_width(net))]
 if clearance+.025>.225:
  margin=clearance+.025;free &= ~((X<=box[2]+margin)&(X>=box[0]-margin)&(Y>=box[1]-margin)&(Y<=box[3]+margin))
 for v in vias:
  if v['net']==net:continue
  radius=v['d']/2+clearance
  i0=max(0,int((v['x']-radius-edge['x0'])/P));i1=min(nx,int((v['x']+radius-edge['x0'])/P)+2);j0=max(0,int((v['y']-radius-edge['y0'])/P));j1=min(ny,int((v['y']+radius-edge['y0'])/P)+2)
  free[j0:j1,i0:i1] &= (X[j0:j1,i0:i1]-v['x'])**2+(Y[j0:j1,i0:i1]-v['y'])**2 >= radius**2
 # Keep existing non-ground control copper intact. Power planes are not used on L5 except small feeds.
 blockers=[]
 for (ly,n),g in shapes.items():
  if ly!=layer or n==net or n=='GND':continue
  # Middle-layer power planes can accept local clearance slots outside the lock. Whole-board
  # connectivity and IR-drop checks, rather than an inflexible plane mask, gate acceptance.
  if not globals().get('strict_repair',False) and n in power_nets:
   if (ly,n) in power_keep_distance:free &= power_keep_distance[(ly,n)]>=clearance+.025
   continue
  blockers.append(g.buffer(clearance))
 blockers.extend(LineString([(p['x'],p['y']) for p in ln['pts']]).buffer(clearance+ln.get('width',.15)/2) for ln in lines if ln['layer']==layer and ln['net']!=net)
 blockers.extend(g.buffer(clearance) for (ly,n),g in globals().get('outer_obstacles',{}).items() if ly==layer and n!=net)
 if blockers:free &= ~shapely.contains_xy(unary_union(blockers),X,Y)
 return free
# Preserve physical outer pads/traces while using free surface copper for added connections.
outer_obstacles={}
for it in pending.get('model',{}).get('items',[]):
 if it.get('kind') not in ('pad','ball') or not it.get('layers'):continue
 pts=[(q['x'],q['y']) for q in it['pts']];r=it.get('r',0)
 g=Point(*pts[0]).buffer(r) if len(pts)==1 else Polygon(pts).buffer(r)
 outer_obstacles.setdefault((it['layers'][0],it['net']),[]).append(g)
for q in plan['paths']:
 if q['layer'] in ('top','bottom'):outer_obstacles.setdefault((q['layer'],q['net']),[]).append(LineString([(v['x'],v['y']) for v in q['pts']]).buffer(q['w']/2))
for net,r in routes['nets'].items():
 for q in r['segs']:
  if q['layer'] in ('top','bottom') and len(q['pts'])>1:outer_obstacles.setdefault((q['layer'],net),[]).append(LineString([(v['x'],v['y']) for v in q['pts']]).buffer(.05))
outer_obstacles={k:unary_union(v) for k,v in outer_obstacles.items()}
D=[(-1,0,1),(1,0,1),(0,-1,1),(0,1,1),(-1,-1,1.41421356),(1,-1,1.41421356),(-1,1,1.41421356),(1,1,1.41421356)]
def search(start,goals,free,copper=None):
 s=cell(start);targets={cell(v) for v in goals};targets.discard(s)
 field=None;goal_mask=None
 if copper is not None:
  goal_mask=(shapely.contains_xy(copper.buffer(-.075),X,Y)&free&base).ravel();goal_mask[s]=False
  if not np.any(goal_mask):return None
  field=distance_transform_edt(~goal_mask.reshape(ny,nx)).ravel();targets={s+1} # nonempty sentinel, geometry decides the end
 if not targets:return None
 allowed=free.ravel();allowed[s]=True
 targets={c for c in targets if allowed[c]} if field is None else targets
 if not targets:return None
 if field is None:
  goal_distance=np.ones((ny,nx),bool)
  for c in targets:goal_distance[c//nx,c%nx]=False
  goal_distance=distance_transform_edt(goal_distance).ravel()
 else:goal_distance=field
 dist={s:0.};prev={};queue=[(0.,0.,s)];end=None
 while queue:
  _,d,c=heapq.heappop(queue)
  if d>dist.get(c,1e99):continue
  if goal_mask[c] if field is not None else c in targets:end=c;break
  i,j=c%nx,c//nx
  for di,dj,cost in D:
   ii,jj=i+di,j+dj
   if not (0<=ii<nx and 0<=jj<ny):continue
   k=jj*nx+ii
   if not allowed[k] or di and dj and (not allowed[j*nx+ii] or not allowed[jj*nx+i]):continue
   nd=d+cost
   if nd>=dist.get(k,1e99):continue
   dist[k]=nd;prev[k]=c
   h=float(goal_distance[k])*.999999
   heapq.heappush(queue,(nd+h,nd,k))
 if end is None:return None
 cells=[end]
 while cells[-1]!=s:cells.append(prev[cells[-1]])
 cells.reverse();target=min(goals,key=lambda v:abs(cell(v)-end)) if field is None else dict(zip(('x','y'),point(end)));pts=[(start['x'],start['y'])]+[point(c) for c in cells]+[(target['x'],target['y'])]
 simple=[pts[0]]
 for i in range(1,len(pts)-1):
  a,b,c=pts[i-1:i+2]
  if abs((b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0]))>1e-9:simple.append(b)
 simple.append(pts[-1]);return simple,target

def add_line(net,layer,pts):
 w=trace_width(net);wire=LineString(pts);copper=wire.buffer(w/2,cap_style=1,join_style=1,quad_segs=8)
 for k in list(shapes):
  if k[0]==layer and k[1]!=net:shapes[k]=shapes[k].difference(wire.buffer(w/2+.105,cap_style=1,join_style=1,quad_segs=8))
 k=(layer,net);shapes[k]=shapes.get(k,Polygon()).union(copper)
 if layer in ('top','bottom'):plan['paths'].append(dict(net=net,layer=layer,w=w,pts=[dict(x=x,y=y) for x,y in pts]))
 lines.append(dict(net=net,layer=layer,width=w,pts=[dict(x=x,y=y) for x,y in pts]));print('routed',net,layer,round(wire.length,2),'mm',flush=True)
 return lines[-1]
def multilayer(start, goals, net):
 grids=[free_grid(net,ly).ravel() for ly in layers];N=nx*ny;s=cell(start);target_map={cell(v):v for v in goals}
 if not target_map:return False
 candidates=pending['transitionSites'];coords=np.array([(v['x'],v['y']) for v in candidates])
 keep=cKDTree(np.array([(v['x'],v['y']) for v in vias])).query(coords)[0]>=.4-1e-7
 # A through drill crosses every layer, including existing outer reference-layer supply feeds.
 feeds=unary_union([g for (ly,n),g in critical_after_drills.items() if ly in ('inner1','inner4') and n!=net]).buffer(.3)
 if not feeds.is_empty:keep &= ~shapely.intersects(shapely.points(coords),feeds)
 controls=unary_union([g for (ly,n),g in original_shapes.items() if n not in power_nets and n not in ('GND',net)]).buffer(.3)
 if not controls.is_empty:keep &= ~shapely.intersects(shapely.points(coords),controls)
 for (ly,n),distance in power_keep_distance.items():
  if n!=net:
   cells_=np.array([cell(v) for v in candidates]);keep &= distance.ravel()[cells_]>=.325
 foreign=unary_union([LineString([(p['x'],p['y']) for p in ln['pts']]).buffer(.3+ln.get('width',.15)/2) for ln in lines if ln['net']!=net])
 if not foreign.is_empty:keep &= ~shapely.intersects(shapely.points(coords),foreign)
 sites={cell(v):v for v,ok in zip(candidates,keep) if ok}
 goal_distance=np.ones((ny,nx),bool)
 for c in target_map:goal_distance[c//nx,c%nx]=False
 goal_distance=distance_transform_edt(goal_distance).ravel()
 for k in range(len(layers)):grids[k][s]=True
 allowed_targets={c for c in target_map if any(g[c] for g in grids)}
 if not allowed_targets:return False
 queue=[(0.,0.,k*N+s) for k in range(len(layers))];heapq.heapify(queue);dist={q[2]:0. for q in queue};prev={};end=None
 while queue:
  _,d,q=heapq.heappop(queue)
  if d>dist.get(q,1e99):continue
  layer,c=divmod(q,N)
  if c in allowed_targets and grids[layer][c]:end=q;break
  i,j=c%nx,c//nx
  moves=[]
  for di,dj,cost in D:
   ii,jj=i+di,j+dj
   if not(0<=ii<nx and 0<=jj<ny):continue
   cc=jj*nx+ii
   if grids[layer][cc] and (not(di and dj) or grids[layer][j*nx+ii] and grids[layer][jj*nx+i]):moves.append((layer*N+cc,cost))
  if c in sites:
   moves.extend((ly*N+c,30.) for ly in range(len(layers)) if ly!=layer and grids[ly][c])
  for qq,cost in moves:
   nd=d+cost
   if nd>=dist.get(qq,1e99):continue
   dist[qq]=nd;prev[qq]=q;cc=qq%N
   h=float(goal_distance[cc])*.999999
   heapq.heappush(queue,(nd+h,nd,qq))
 if end is None:return False
 path=[end]
 while path[-1] in prev:path.append(prev[path[-1]])
 path.reverse();ly=path[0]//N;pts=[(start['x'],start['y'])]
 for a,b in zip(path,path[1:]):
  al,ac=divmod(a,N);bl,bc=divmod(b,N)
  if al==bl:pts.append(point(bc));continue
  v=dict(sites[ac],net=net,d=.3,hole=.1,name='V_LOCAL_HOP_'+str(len(plan['vias'])))
  pts.append((v['x'],v['y']));add_line(net,layers[al],pts);pts=[(v['x'],v['y'])];ly=bl
  new.append(v);vias.append(v);plan['vias'].append(v);by_name[v['name']]=v
  hole=Point(v['x'],v['y']).buffer(.275,quad_segs=16)
  for key in list(shapes):
   if key[1]!=net:shapes[key]=shapes[key].difference(hole)
 target=target_map[end%N];pts.append((target['x'],target['y']));add_line(net,layers[ly],pts)
 return True

# Join the selector output to existing bank copper before adding control-net detours.
# This retains the original bank plane; it never treats an isolated selector land as an established supply.
if pending.get('gpio') and not lines:
 seed=by_name['V_R_GPIO_3V3_pin2'];done=False
 for ly in layers:
  own=shapes.get((ly,'GPIO_IO'),Polygon())
  if own.is_empty:continue
  route=search(seed,[],free_grid('GPIO_IO',ly),own)
  if route:
   pts,_=route;add_line('GPIO_IO',ly,pts);done=True;break
 if not done:
  goals=[v for v in vias if v['net']=='GPIO_IO' and v['name']!=seed['name'] and base.ravel()[cell(v)]]
  done=multilayer(seed,goals,'GPIO_IO')
 if not done:raise RuntimeError('Selector cannot reach existing GPIO bank copper')

# Complete the preserved processor warm-reset route to the new supervisor.
for link in pending['innerLinks']:
 if link.get('branch'):continue # Connected by the same net graph as all other new pins, after supply routing.
 start=link.get('fromPoint') or by_name[link['from']];target=by_name[link['to']];done=False
 for layer in layers:
  route=search(start,[target],free_grid(link['net'],layer))
  if not route:continue
  pts,_=route;added=add_line(link['net'],layer,pts)
  if not link.get('branch'):
   r=routes['nets'][link['routeKey']];r['segs'].append(dict(layer=layer,pts=added['pts']));r['segs'].append(dict(layer='top',pts=[dict(x=target['x'],y=target['y'])]*2))
  done=True;break
 if not done and link.get('branch'):done=multilayer(start,[target],link['net'])
 if not done:raise RuntimeError('No legal local route for '+link['net'])
parent={}
def find(n):
 parent.setdefault(n,n)
 while parent[n]!=n:n=parent[n]
 return n
for a,b in pending.get('outerTies',[]):parent[find(a)]=find(b)
# Each added pin reaches an existing via or another pin already connected to its net.
new_names={v.get('name') for v in new}
base_vias=[v for v in vias if v.get('name') not in new_names]
# Include outer lands and short wires when tracing a supply back to its source.
outer_power={}
for it in pending.get('model',{}).get('items',[]):
 if it.get('kind') not in ('pad','ball') or not it.get('net'):continue
 pts=[(p['x'],p['y']) for p in it['pts']];r=it.get('r',0)
 g=Point(*pts[0]).buffer(r) if len(pts)==1 else Polygon(pts).buffer(r)
 outer_power.setdefault((it['layers'][0],it['net']),[]).append(g)
for q in plan['paths']:
 if q['layer'] in ('top','bottom'):outer_power.setdefault((q['layer'],q['net']),[]).append(LineString([(p['x'],p['y']) for p in q['pts']]).buffer(q['w']/2))
for net,r in routes['nets'].items():
 for seg in r['segs']:
  if seg['layer'] in ('top','bottom') and len(seg['pts'])>1:
   outer_power.setdefault((seg['layer'],net),[]).append(LineString([(q['x'],q['y']) for q in seg['pts']]).buffer(.05))
outer_power={k:unary_union(v) for k,v in outer_power.items()}
# Include the actual retained outer wiring when deciding whether a new escape already reaches its source.
# A via added on a saved surface trace is connected to every original via on that trace.
def via_name(v):return v.get('name','old-'+str(v['x'])+':'+str(v['y']))
for (ly,net),g in outer_power.items():
 vs=[v for v in vias if v['net']==net]
 for poly in list(g.geoms) if hasattr(g,'geoms') else [g]:
  hit=[via_name(v) for v in vs if poly.distance(Point(v['x'],v['y']))<v['d']/2-1e-7]
  for name in hit[1:]:parent[find(name)]=find(hit[0])

power_sources={'VDD_3V3':'V_SRC_VDD_3V3','PMIC_LDO2':'V_PMIC_LDO2','GPIO_1V8':'V_U_GPIO_1V8_pin1','GPIO_IO':'V_R_GPIO_3V3_pin2'}
def source_connected(net,source_name=None):
 vs=[v for v in vias if v['net']==net];source=next((i for i,v in enumerate(vs) if via_name(v)==(source_name or power_sources.get(net))),None)
 if source is None:return []
 par=list(range(len(vs)))
 def f(i):
  while par[i]!=i:i=par[i]
  return i
 for (ly,n),g in list(shapes.items())+list(outer_power.items()):
  if n!=net:continue
  for poly in list(g.geoms) if hasattr(g,'geoms') else [g]:
   covered=[i for i,v in enumerate(vs) if poly.distance(Point(v['x'],v['y']))<v['d']/2-1e-7]
   for i in covered[1:]:par[f(i)]=f(covered[0])
 for i,a in enumerate(vs):
  for j,b in enumerate(vs[:i]):
   if find(a.get('name','unnamed'+str(i)))==find(b.get('name','unnamed'+str(j))):par[f(i)]=f(j)
 return [v for i,v in enumerate(vs) if f(i)==f(source)]
for net in sorted(set(v['net'] for v in new),key=lambda n:(0 if n=='GND' else .2 if n in power_nets else .21 if n in ('CM4_EN1V8','CM4_DUMP_DRAIN','CM4_DUMP_GATE','CPU_PORZ','NEXTRST_MR') else .25 if n=='SCL0_OUT' else .3 if n=='SD_PWR_ON_OUT' else .5 if n=='SDA0_OUT' else 1 if n.endswith('_OUT') else 2,n)):
 mine=sorted([v for v in new if v['net']==net],key=lambda v: not base.ravel()[cell(v)]);connected=[v for v in base_vias if v['net']==net and base.ravel()[cell(v)]]
 if pending.get('gpio') and net in power_sources:connected=source_connected(net)
 if not connected and mine:connected.append(mine.pop(0))
 anchor=via_name(connected[0]) if connected else None
 for v in mine:
  routing_target=v['name']
  print('connecting',net,v['name'],flush=True)
  connected=source_connected(net) if pending.get('gpio') and net in power_sources else source_connected(net,anchor)
  if any(q.get('name')==v['name'] for q in connected):continue
  # Copper already covering both the new via and any established net needs no extra trace.
  found=any(find(v['name'])==find(q.get('name','old-'+str(q['x'])+':'+str(q['y']))) for q in connected)
  for ly in layers:
   own=shapes.get((ly,net),Polygon())
   if any(poly.contains(Point(v['x'],v['y'])) and any(poly.contains(Point(q['x'],q['y'])) for q in connected) for poly in (list(own.geoms) if hasattr(own,'geoms') else [own])):found=True;break
  if not found and net in power_nets:
   for ly in layers:
    own=shapes.get((ly,net),Polygon());polys=list(own.geoms) if hasattr(own,'geoms') else [own]
    established=unary_union([p for p in polys if any(p.contains(Point(q['x'],q['y'])) for q in connected)])
    choices=[]
    if not established.is_empty:choices.append((v,established))
    island=unary_union([p for p in polys if p.contains(Point(v['x'],v['y']))])
    if not island.is_empty:choices.extend((q,island) for q in connected[:4])
    grid=free_grid(net,ly)
    for start,goal_copper in choices:
     route=search(start,[],grid.copy(),goal_copper)
     if route:
      pts,_=route;add_line(net,ly,pts);found=True;break
    if found:break
  if not found:
   for ly in layers:
    route=search(v,connected,free_grid(net,ly))
    if not route:continue
    pts,_=route;add_line(net,ly,pts);found=True;break
  if not found:found=multilayer(v,connected,net)
  if not found:raise RuntimeError('No legal connection for '+v['name'])
  connected.append(v)
for key,expected in critical_after_drills.items():
 if key[0] in ('inner1','inner4') and expected.difference(shapes[key]).area>1e-8:raise RuntimeError('Routing changed a protected supply feed: '+str(key))
# New geometry is written to pending files; the DDR guard runs before it can replace active files.
output=[]
for (ly,net),g in shapes.items():
 if ly in ('top','bottom'):continue # surface routes are emitted as plan.paths wires
 for p in list(g.geoms) if hasattr(g,'geoms') else [g]:
  if p.is_empty or p.area<1e-8:continue
  output.append(dict(layer=ly,net=net,outer=[dict(x=x,y=y) for x,y in list(p.exterior.coords)[:-1]],holes=[[dict(x=x,y=y) for x,y in list(r.coords)[:-1]] for r in p.interiors],area=p.area))
(ROOT/'plan.json.pending-ddr-freeze').write_text(json.dumps(plan,indent=1));(ROOT/'routes.json.pending-ddr-freeze').write_text(json.dumps(routes));(ROOT/'pours.json.pending-ddr-freeze').write_text(json.dumps(output));(ROOT/'local-carrier-routing.json').write_text(json.dumps(lines,indent=1))
(ROOT/'local-candidate-success.json').write_text(json.dumps(dict(fingerprint=fingerprint,pendingSha256=hashlib.sha256((ROOT/'local-carrier-pending.json').read_bytes()).hexdigest())))
(ROOT/'routing-progress.json').unlink(missing_ok=True)
print('Prepared local routing; active DDR and saved board files have not been replaced.',flush=True)
