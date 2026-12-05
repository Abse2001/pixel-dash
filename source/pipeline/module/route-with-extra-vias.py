"""Route a blocked added net with new through vias outside every copper lock.

Uses exact free-space components and a portal graph. Only pending progress is
written; original vias/copper remain fixed and all release checks must follow.
"""
from pathlib import Path
import gzip
import os
R=Path(__file__).resolve().parent
exec(compile((R/'route-geometric-repairs.py').read_text().split('order=[')[0],str(R/'route-geometric-repairs.py'),'exec'))
progress_sha=hashlib.sha256(progress.read_bytes()).hexdigest()
net=os.environ.get('EXTRA_VIA_NET','CM4_EN1V8');gs=groups_for(net)
print('Electrical group terminals',[[q for q in g['terminals'] if q['kind']!='hardCopper'] for g in gs],flush=True)
if os.environ.get('EXTRA_VIA_GROUPS'):
 indices=[int(i) for i in os.environ['EXTRA_VIA_GROUPS'].split(',')]
 if len(indices)!=2 or indices[0]==indices[1]:raise RuntimeError('Select two distinct electrical groups')
 gs=[gs[i] for i in indices]
width=float(os.environ.get('EXTRA_VIA_WIDTH','.1'))
if os.environ.get('EXTRA_VIA_SOURCE'):
 artificial=[]
 for tag,radius in [(os.environ['EXTRA_VIA_SOURCE'],float(os.environ.get('EXTRA_VIA_SOURCE_RADIUS','2'))),(os.environ['EXTRA_VIA_TARGET'],float(os.environ.get('EXTRA_VIA_TARGET_RADIUS','5')))]:
  v=next(v for v in p['vias'] if v['name']==tag and v['net']==net)
  disc=Point(v['x'],v['y']).buffer(radius)
  artificial.append(dict(metal={ly:metal.get((ly,net),Polygon()).intersection(disc) for ly in layers}))
 gs=artificial
 if os.environ.get('EXTRA_VIA_TARGET_ROBUST')=='1':
  # Analysis only: remove narrow sense traces from the target model so the
  # new feed lands on the broad header-connected distribution, including
  # unchanged copper transiting a frozen region.
  radius=float(os.environ.get('EXTRA_VIA_ROBUST_RADIUS','.125'))
  target=next(v for v in p['vias'] if v['name']==os.environ['EXTRA_VIA_TARGET'])
  robust={ly:metal.get((ly,net),Polygon()).buffer(-radius).buffer(radius) for ly in layers}
  polys=[];ids={};rt={}
  for ly in layers:
   shapes=pieces(robust[ly]);ids[ly]=list(range(len(polys),len(polys)+len(shapes)));polys.extend((ly,g) for g in shapes);rt[ly]=STRtree(shapes)
  d=DSU(len(polys));seeds=[]
  for v in (v for v in vias if v['net']==net):
   found=[];point=Point(v['x'],v['y'])
   for ly in layers:found.extend(ids[ly][int(i)] for i in rt[ly].query(point,predicate='intersects'))
   for i in found[1:]:d.union(found[0],i)
   if math.dist((v['x'],v['y']),(target['x'],target['y']))<1e-6:seeds.extend(found)
  if not seeds:raise RuntimeError('Header has no broad target copper')
  roots={d.find(i) for i in seeds}
  gs[1]=dict(metal={ly:unary_union([g for i,(l,g) in enumerate(polys) if l==ly and d.find(i) in roots]) for ly in layers})
  print('Robust target copper area',sum(g.area for g in gs[1]['metal'].values()),'mm2',flush=True)
if len(gs)!=2:raise RuntimeError('Expected two electrical groups, got '+str(len(gs)))
regions=[];trees={};offsets={};contacts=[{},{}]
clearable=set(filter(None,os.environ.get('CLEAR_ROUTABLE_PLANES','').split(',')))
cache_key=hashlib.sha256(json.dumps(dict(inputs=inputs,progress=hashlib.sha256(progress.read_bytes()).hexdigest() if progress.exists() else '',router=hashlib.sha256((R/'route-geometric-repairs.py').read_bytes()).hexdigest(),reader=hashlib.sha256((R/'check-locked-routing-feasibility.py').read_bytes()).hexdigest(),net=net,width=width,allow=os.environ.get('ALLOW_FROZEN_OWN'),clear=sorted(clearable)),sort_keys=True).encode()).hexdigest()
cache=R/'dist/via-free-cache'/cache_key;cache.mkdir(parents=True,exist_ok=True)
for ly in layers:
 if ly in os.environ.get('EXTRA_VIA_AVOID_LAYERS','').split(','):
  offsets[ly]=len(regions);trees[ly]=STRtree([])
  print('Avoiding new route on layer',ly,flush=True)
  continue
 cache_file=cache/(ly+'.json.gz')
 if cache_file.exists():fs=[shapely.from_wkb(w) for w in json.loads(gzip.decompress(cache_file.read_bytes()))]
 else:
  free,_=constraints(net,ly,width);fs=pieces(free)
  cache_file.write_bytes(gzip.compress(json.dumps([shapely.to_wkb(g,hex=True) for g in fs]).encode()))
 print('Free layer',ly,len(fs),'components',flush=True)
 offsets[ly]=len(regions);regions.extend((ly,g) for g in fs);trees[ly]=STRtree(fs)
 for k,group in enumerate(gs):
  own=group['metal'].get(ly,Polygon()).buffer(width/2-.03)
  for i in trees[ly].query(own,predicate='intersects'):
   touch=unary_union(pieces(own.intersection(fs[i]))).buffer(-1e-7)
   if not touch.is_empty:contacts[k][offsets[ly]+int(i)]=touch
print('Via-portal search',net,'regions',len(regions),'source/target contacts',list(map(len,contacts)),flush=True)
# A new drill clears all fixed foreign copper and every timing/reference window.
# Plane antipads outside all timing locks are permitted on unused layers.
# Signal/switch-node/RTC route pours remain drill obstacles.
hole_planes={'VDD_CORE','VDD_MPU','VDD_1V8','VDD_3V3','GPIO_IO','GPIO_1V8','PMIC_LDO2','VSYS','VDDS_DDR','CM4_3V3','CM4_1V8','VIN_5V'}
fixed=unary_union([g for (ly,n),g in hard.items() if n!=net]+[g for (ly,n),g in pours.items() if n not in (net,'GND') and n not in hole_planes]).buffer(.261,quad_segs=16)
protected=box(*lock).union(unary_union([Polygon([(v['x'],v['y']) for v in w['polygon']]) for w in secondary['windows']])).buffer(.31)
holes=unary_union([Point(v['x'],v['y']).buffer(v['hole']/2+.05+.301) for v in vias]+[Point(h['x'],h['y']).buffer(h['d']/2+.651) for h in p['holes']])
allowed=box(edge['x0']+.351,edge['y0']+.351,edge['x1']-.351,edge['y1']-.351).difference(protected).difference(fixed).difference(holes)
pitch=float(os.environ.get('EXTRA_VIA_GRID','.25'))
xx=np.arange(edge['x0']+.4,edge['x1']-.35,pitch);yy=np.arange(edge['y0']+.4,edge['y1']-.35,pitch);xx,yy=np.meshgrid(xx,yy)
mask=shapely.contains_xy(allowed,xx,yy);points=list(zip(xx[mask],yy[mask]));adj={};portals={};existing=set();node=len(regions)
for x,y in points:
 pt=Point(x,y);hit=[]
 for ly in layers:
  hit.extend(offsets[ly]+int(i) for i in trees[ly].query(pt,predicate='intersects'))
 if len(hit)<2:continue
 portals[node]=(float(x),float(y))
 for i in hit:adj.setdefault(i,[]).append(node)
 adj[node]=hit;node+=1
print('Legal new-via portals',len(portals),flush=True)
for v in (v for v in vias if v['net']==net):
 hit=[];pt=Point(v['x'],v['y'])
 for ly in layers:hit.extend(offsets[ly]+int(i) for i in trees[ly].query(pt,predicate='intersects'))
 if len(hit)<2:continue
 portals[node]=(v['x'],v['y']);existing.add(node)
 for i in hit:adj.setdefault(i,[]).append(node)
 adj[node]=hit;node+=1
goals=set(contacts[1]);heap=[(0.,i) for i in contacts[0]];heapq.heapify(heap);costs={i:0. for i in contacts[0]};prev={};end=None
while heap:
 cost,i=heapq.heappop(heap)
 if cost>costs[i]:continue
 if i in goals:end=i;break
 for j in adj.get(i,[]):
  d=cost+(1. if j in portals and j not in existing else 0.)
  if d<costs.get(j,float('inf')):costs[j]=d;prev[j]=i;heapq.heappush(heap,(d,j))
if end is None:raise RuntimeError('No through-via portal path outside locked copper')
chain=[end]
while chain[-1] in prev:chain.append(prev[chain[-1]])
chain.reverse();new_points=[portals[i] for i in chain if i in portals and i not in existing]
if len(new_points)>4:raise RuntimeError('More than four new vias needed; revise placement/routing')
print('Construct via route',net,new_points,flush=True)
# Validate every segment before committing any pending mutation.
segments=[]
for pos,i in enumerate(chain):
 if i in portals:continue
 ly,poly=regions[i]
 if len(chain)==1:
  a,b=nearest_points(contacts[0][i],contacts[1][i]);u=a.coords[0];v=b.coords[0]
 elif pos==0:
  v=portals[chain[pos+1]];u=nearest_points(contacts[0][i],Point(v))[0].coords[0]
 elif pos==len(chain)-1:
  u=portals[chain[pos-1]];v=nearest_points(contacts[1][i],Point(u))[0].coords[0]
 else:u=portals[chain[pos-1]];v=portals[chain[pos+1]]
 if math.dist(u,v)<1e-8:continue
 pts=path_inside(poly,u,v)
 if pts is None:raise RuntimeError('Portal segment could not be constructed')
 segments.append((ly,pts))
assert hashlib.sha256(progress.read_bytes()).hexdigest()==progress_sha, 'Pending geometry changed during search'
for kind,sha in inputs.items():
 assert hashlib.sha256((R/(kind+'.json')).read_bytes()).hexdigest()==sha, 'Base input changed during search'
if os.environ.get('EXTRA_VIA_DIAGNOSTIC')=='1':
 diagnostic=dict(net=net,inputs=inputs,progressSha256=progress_sha,newVias=new_points,segments=[dict(layer=ly,pts=pts) for ly,pts in segments],diagnosticOnly=True)
 (R/'dist'/('via-diagnostic-'+net+'.json')).write_text(json.dumps(diagnostic,indent=2)+'\n')
 print('Read-only via route constructed; pending candidate unchanged',flush=True)
 raise SystemExit(0)
for x,y in new_points:
 v=dict(name='V_EXTRA_'+net+'_'+str(len(added_vias)),x=x,y=y,net=net,d=.3,hole=.1)
 if not allowed.covers(Point(x,y)):raise RuntimeError('Illegal new drill')
 added_vias.append(v);p['vias'].append(v);vias.append(dict(v,layers=list(layers)))
 for ly in layers:
  key=(ly,net);hard[key]=hard.get(key,Polygon()).union(Point(x,y).buffer(.15,quad_segs=32))
  for other,g in list(pours.items()):
   if other[0]==ly and other[1]!=net:pours[other]=g.difference(Point(x,y).buffer(.26,quad_segs=32))
 rebuild()
for ly,pts in segments:
 if os.environ.get('ALLOW_FROZEN_OWN')!=net:
  add_path(net,ly,pts,width);continue
 wire=LineString(pts).buffer(width/2,quad_segs=32)
 protected=box(*lock).union(unary_union([Polygon([(v['x'],v['y']) for v in w['polygon']]) for w in secondary['windows'] if w['layer']==ly]))
 if wire.intersection(protected).difference(metal.get((ly,net),Polygon())).area>1e-10:raise RuntimeError('Feed would add copper inside a lock')
 extra=wire.difference(protected)
 if extra.intersection(protected).area>1e-12:raise RuntimeError('Feed clipping changed locked copper')
 key=(ly,net);pours[key]=pours.get(key,Polygon()).union(extra)
 cut=extra.buffer(.11,quad_segs=32).difference(protected)
 for other,g in list(pours.items()):
  if other[0]==ly and (other[1]=='GND' or other[1] in clearable):
   changed=g.intersection(cut).area
   if changed>1e-10:
    pours[other]=g.difference(cut);rebuild([other])
    print('Cleared unlocked plane for feed',other,changed,'mm2',flush=True)
 rebuild([key,(ly,'GND')])
 print('Power feed using unchanged frozen own-metal',ly,'new area outside locks',extra.area,'mm2',flush=True)
 poured_paths.append(dict(net=net,layer=ly,width=width,pts=[dict(x=float(x),y=float(y)) for x,y in pts]))

checkpoint('new-via route '+net+'; all checks required')
print('Pending new-via route constructed; remaining groups',len(groups_for(net)),flush=True)
