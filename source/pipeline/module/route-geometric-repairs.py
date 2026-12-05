"""Construct local repair traces in exact free-space polygons, with copper locks retained.

Starts by removing only the added CM4_3V3/GPIO_IO route copper identified by the
feasibility study. No active board files are written; output requires preservation,
native, DC and CAM verification before it can become manufacturing data.
"""
import os,json,hashlib,heapq,math
from pathlib import Path
import numpy as np
import shapely
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,nearest_points
from shapely import STRtree

R=Path(__file__).resolve().parent
os.environ['MOVE_ADDED_NETS']='CM4_3V3,GPIO_IO'
source=(R/'check-locked-routing-feasibility.py').read_text()
exec(compile(source.split('results=[];nets=')[0],str(R/'check-locked-routing-feasibility.py'),'exec'))
inputs={k:hashlib.sha256((R/(k+'.json')).read_bytes()).hexdigest() for k in ['plan','routes','pours']}
base_hard=dict(hard)
progress=Path(os.environ.get('GEOMETRIC_PROGRESS_PATH',str(R/'dist/geometric-repair-progress.json')));newpaths=[];added_vias=[];poured_paths=[];relocated_nets=[]
def rebuild(keys=None):
 global metal
 keys=keys or (hard.keys()|pours.keys())
 for key in keys:metal[key]=unary_union([hard.get(key,Polygon()),pours.get(key,Polygon())])
if progress.exists() and os.environ.get('GEOMETRIC_FRESH')!='1':
 saved=json.loads(progress.read_text())
 if saved['inputs']==inputs:
  pours={(q['layer'],q['net']):shapely.from_wkb(q['wkb']) for q in saved['pours']}
  newpaths=saved['paths']
  poured_paths=saved.get('pouredPaths',[]);relocated_nets=saved.get('relocatedNets',[])
  added_vias=saved.get('addedVias',[])
  p['vias'].extend(added_vias)
  for v in added_vias:
   vias.append(dict(v,layers=list(layers)))
   for ly in layers:
    key=(ly,v['net']);hard[key]=hard.get(key,Polygon()).union(Point(v['x'],v['y']).buffer(v['d']/2,quad_segs=32))
    base_hard[key]=hard[key]
  if os.environ.get('GEOMETRIC_RIP_INDEX'):
   index=int(os.environ['GEOMETRIC_RIP_INDEX']);removed=newpaths.pop(index);print('Relocate added repair',index,removed['net'],removed['layer'],flush=True)
  if os.environ.get('GEOMETRIC_RIP_ALL'):
   target=os.environ['GEOMETRIC_RIP_ALL'];newpaths=[q for q in newpaths if q['net']!=target];print('Rip up added repairs for',target,flush=True)
  rip=os.environ.get('GEOMETRIC_RIP_NET')
  if rip:
   choices=[(LineString([(v['x'],v['y']) for v in q['pts']]).length,i) for i,q in enumerate(newpaths) if q['net']==rip]
   if choices:
    length,index=max(choices);newpaths.pop(index);print('Rip up longest added repair',rip,length,'mm',flush=True)
  p['paths'].extend(newpaths)
  for q in newpaths:
   key=(q['layer'],q['net']);hard[key]=hard.get(key,Polygon()).union(LineString([(v['x'],v['y']) for v in q['pts']]).buffer(q['w']/2,quad_segs=32))
  rebuild();print('Resumed',len(newpaths),'geometric repair traces',flush=True)
def checkpoint(note):
 progress.write_text(json.dumps(dict(inputs=inputs,note=note,paths=newpaths,pouredPaths=poured_paths,relocatedNets=relocated_nets,addedVias=added_vias,pours=[dict(layer=ly,net=net,wkb=shapely.to_wkb(g,hex=True)) for (ly,net),g in pours.items()])))
def constraints(net,ly,width=.1):
 allowed=box(edge['x0']+.35,edge['y0']+.35,edge['x1']-.35,edge['y1']-.35)
 blocked_lock=box(*lock).buffer(width/2+.125,join_style=2)
 shields=unary_union([Polygon([(q['x'],q['y']) for q in w['polygon']]) for w in secondary['windows'] if w['layer']==ly])
 blocked_lock=blocked_lock.union(shields.buffer(width/2+.125))
 if os.environ.get('ALLOW_FROZEN_OWN')==net:
  # Search may reuse existing same-net copper inside a lock. The dedicated
  # power-feed emitter clips all added metal/clearances outside the lock.
  protected=box(*lock).union(shields)
  blocked_lock=protected.difference(metal.get((ly,net),Polygon())).buffer(width/2+.001)

 mounts=unary_union([Point(h['x'],h['y']).buffer(h['d']/2+.5+width/2,quad_segs=32) for h in p['holes']])
 clearable=set(filter(None,os.environ.get('CLEAR_ROUTABLE_PLANES','').split(','))) if os.environ.get('ALLOW_FROZEN_OWN')==net else set()
 if not clearable.issubset({'VDD_CORE','VDD_MPU','VDD_1V8','VDD_3V3','GPIO_IO','GPIO_1V8','PMIC_LDO2','VSYS','VIN_5V','CM4_3V3','CM4_1V8'}):raise RuntimeError('Unsupported clearable plane')
 protected=box(*lock).union(shields)
 foreign=unary_union([g for (l,n),g in hard.items() if l==ly and n!=net]+[g.intersection(protected) if n in clearable else g for (l,n),g in pours.items() if l==ly and n not in (net,'GND')])
 free=allowed.difference(blocked_lock).difference(mounts).difference(foreign.buffer(.11+width/2,quad_segs=16)).buffer(-.001)
 return free,foreign
def path_inside(poly,a,b):
 direct=LineString([a,b])
 if poly.covers(direct):return [a,b]
 # Cropping keeps triangulation manageable without discarding legal local detours.
 selected=None
 for margin in (.5,1,2,4,8,16,64):
  window=box(min(a[0],b[0])-margin,min(a[1],b[1])-margin,max(a[0],b[0])+margin,max(a[1],b[1])+margin)
  for q in pieces(poly.intersection(window)):
   if q.covers(Point(a)) and q.covers(Point(b)):selected=q;break
  if selected is not None:break
 if selected is None:return None
 ts=pieces(shapely.constrained_delaunay_triangles(selected));tree=STRtree(ts)
 starts=list(tree.query(Point(a),predicate='intersects'));goals=set(tree.query(Point(b),predicate='intersects'))
 if not starts or not goals:return None
 centres=[q.centroid.coords[0] for q in ts];adj=[[] for _ in ts];edges={}
 for i,t in enumerate(ts):
  v=list(t.exterior.coords)[:3]
  for u,w in zip(v,v[1:]+v[:1]):
   key=tuple(sorted((tuple(round(x,10) for x in u),tuple(round(x,10) for x in w))))
   if key in edges:
    j=edges[key];portal=((u[0]+w[0])/2,(u[1]+w[1])/2);adj[i].append((j,portal));adj[j].append((i,portal))
   else:edges[key]=i
 costs={int(i):0. for i in starts};prev={};heap=[(0.,int(i)) for i in starts];heapq.heapify(heap);end=None
 while heap:
  cost,i=heapq.heappop(heap)
  if cost>costs[i]:continue
  if i in goals:end=i;break
  for j,portal in adj[i]:
   d=cost+math.dist(centres[i],centres[j])
   if d<costs.get(j,float('inf')):costs[j]=d;prev[j]=(i,portal);heapq.heappush(heap,(d,j))
 if end is None:return None
 route=[b];i=end
 while i in prev:i,portal=prev[i];route.append(portal)
 route.append(a);route.reverse()
 # Every shortcut is checked against the original exact corridor.
 safe=poly.buffer(1e-9);shapely.prepare(safe);out=[route[0]];i=0
 while i<len(route)-1:
  j=len(route)-1
  while j>i+1 and not safe.covers(LineString([route[i],route[j]])):j-=1
  out.append(route[j]);i=j
 return out
def add_path(net,ly,pts,width=.1):
 wire=LineString(pts)
 _,foreign=constraints(net,ly,width)
 if wire.distance(foreign)<width/2+.109999:raise RuntimeError('Repair clearance failed: '+net+' '+ly)
 cut=wire.buffer(width/2+.11,quad_segs=32)
 protected=box(*lock).union(unary_union([Polygon([(q['x'],q['y']) for q in w['polygon']]) for w in secondary['windows'] if w['layer']==ly]))
 if cut.intersection(protected).area>1e-10:raise RuntimeError('Repair would alter locked copper: '+net+' '+ly)
 key=(ly,net);hard[key]=hard.get(key,Polygon()).union(wire.buffer(width/2,quad_segs=32))
 changed=[key]
 if net!='GND' and (ly,'GND') in pours:pours[(ly,'GND')]=pours[(ly,'GND')].difference(cut);changed.append((ly,'GND'))
 q=dict(net=net,layer=ly,w=width,pts=[dict(x=float(x),y=float(y)) for x,y in pts]);p['paths'].append(q);newpaths.append(q);rebuild(changed)
 print('geometric route',net,ly,round(wire.length,3),'mm',len(pts),'points',flush=True)
def repair_one(net):
 gs=groups_for(net)
 if len(gs)<2:return False
 candidates=[]
 for ly in ['inner4','inner1','top','bottom','inner3','inner2']:
  free,_=constraints(net,ly);fs=pieces(free);tree=STRtree(fs);contacts={};touch={}
  for i,g in enumerate(gs):
   own=g['metal'].get(ly,Polygon())
   # Prefer a centre on existing copper; permit at least 30 um overlap at narrow ends.
   extent=own.buffer(.02,quad_segs=16)
   for j in tree.query(extent,predicate='intersects'):
    contact=unary_union(pieces(extent.intersection(fs[j]))).buffer(-1e-7)
    if contact.is_empty or contact.area<1e-9:continue
    contacts[(int(j),i)]=contact;touch.setdefault(int(j),[]).append(i)
  for j,hit in touch.items():
   for k,i in enumerate(hit):
    for other in hit[k+1:]:
     a,b=nearest_points(contacts[(j,i)],contacts[(j,other)])
     # Move a boundary sample slightly into its contact region when practical.
     ap=a.coords[0];bp=b.coords[0];candidates.append((math.dist(ap,bp),ly,fs[j],ap,bp))
 print('corridor opportunities',net,len(candidates),flush=True)
 # Evaluate a few nearest opportunities to avoid committing a large detour first.
 candidates.sort(key=lambda q:q[0]);best=None
 for lower,ly,poly,a,b in candidates[:8]:
  if best and lower>=best[0]:break
  pts=path_inside(poly,a,b)
  if pts is None:continue
  length=LineString(pts).length
  if best is None or length<best[0]:best=(length,ly,pts)
 if best is None:return None
 _,ly,pts=best;add_path(net,ly,pts);checkpoint('routed '+net)
 if len(groups_for(net))>=len(gs):raise RuntimeError('Added trace did not join physical groups: '+net)
 return True
order=['GPIO_IO','VDD_CORE','VDD_1V8','VDDS_DDR','VDD_MPU','VIN_5V','VSYS','VDD_3V3','GPIO_IO','CM4_3V3','PMIC_POWER_EN','EXT_WAKEUP']
for net in order:
 for iteration in range(100):
  count=len(groups_for(net));print('repairing',net,count,'groups',flush=True)
  if count<=1:break
  if not repair_one(net):checkpoint('unresolved '+net);raise RuntimeError('No exact corridor for '+net)
# Finish remaining nets, including ground after all supply/control clearances exist.
for net in sorted({q['net'] for q in pads if not q['net'].startswith('NC:')}):
 for iteration in range(100):
  if len(groups_for(net))<=1:break
  if not repair_one(net):checkpoint('unresolved '+net);raise RuntimeError('No exact corridor for '+net)
# Preserve exact legacy vertex coordinates where boolean operations introduced only
# floating-point drift. Never change the frozen baseline or snap new routing to it.
from scipy.spatial import cKDTree
legacy={}
for q in json.loads((R/'pours.json').read_text()):
 legacy.setdefault((q['layer'],q['net']),[]).extend((v['x'],v['y']) for ring in [q['outer']]+q['holes'] for v in ring)
legacy={key:(np.array(coords),cKDTree(coords)) for key,coords in legacy.items()}
def stable_point(key,x,y):
 if key in legacy:
  coords,tree=legacy[key];distance,index=tree.query([x,y])
  if distance<1e-10:x,y=coords[index]
 return dict(x=float(x),y=float(y))
out=[]
for (ly,net),g in pours.items():
 for q in pieces(g):out.append(dict(layer=ly,net=net,outer=[stable_point((ly,net),x,y) for x,y in list(q.exterior.coords)[:-1]],holes=[[stable_point((ly,net),x,y) for x,y in list(h.coords)[:-1]] for h in q.interiors],area=q.area))
for kind,value in [('plan',p),('routes',routes),('pours',out)]:(R/(kind+'.json.pending-ddr-freeze')).write_text(json.dumps(value))
old=json.loads((R/'active-local-lines.json').read_text());kept=[q for q in old if q['net'] not in {'CM4_3V3','GPIO_IO',*relocated_nets}]
(R/'local-carrier-routing.json').write_text(json.dumps(kept+poured_paths+[dict(net=q['net'],layer=q['layer'],width=q['w'],pts=q['pts']) for q in newpaths]))
(R/'local-candidate-success.json').write_text(json.dumps(dict(pendingSha256=hashlib.sha256((R/'local-carrier-pending.json').read_bytes()).hexdigest(),geometricRepairs=len(newpaths),sourceInputs=inputs)))
checkpoint('all physical nets connected; pending verification')
print('All physical nets connected in the geometric model; pending guard/native/DC/CAM checks.',flush=True)
