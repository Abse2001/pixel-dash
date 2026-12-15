#!/usr/bin/env python3
"""Bounded single-layer repair of independently enumerated old via attachment roles."""
import copy,gzip,heapq,importlib.util,json,math,os,time
from pathlib import Path
from shapely.geometry import Point,LineString,box
from shapely.ops import unary_union,nearest_points
from shapely.prepared import prep
from shapely.strtree import STRtree
from via_diagnostic_geometry import SHA,model,protection,assert_exterior,padded
here=Path(__file__).parent;src=Path('/workspace/hdmi-adv-four-via-reconnected-v56');out=Path('/workspace/hdmi-adv-four-via-reconnected-v58');assert not out.exists();assert os.statvfs('/workspace').f_bavail*os.statvfs('/workspace').f_frsize>2147483648
raw=gzip.decompress((src/'native-floorplan.circuit.json.gz').read_bytes());assert SHA(raw)=='42378c988ac6c9827068aa7a6ebedfc544391f2c97fd62e73771067de082f762';rows=json.loads(raw);before=copy.deepcopy(rows);obs,holes=model(rows);regions=protection(rows,'/workspace/hdmi-adv-bulk1v8-bottom-v50/connectivity-r4/plan.json');via={q['pcb_via_id']:q for q in rows if q['type']=='pcb_via'};old={q['pcb_via_id']:q for q in json.loads(gzip.decompress(Path('/workspace/hdmi-adv-avc-fine-projection-v53/native-floorplan.circuit.json.gz').read_bytes())) if q['type']=='pcb_via'};targets=[('m_via_870','bottom','m_via_836',None,.1)];receipts=[]
def component_graph(objects,net):
 a=[o for o in objects if o['net']==net];par=list(range(len(a)))
 def root(i):
  while par[i]!=i:par[i]=par[par[i]];i=par[i]
  return i
 def join(i,j):
  u,v=root(i),root(j)
  if u!=v:par[u]=v
 by={};vi={}
 for i,o in enumerate(a):
  by.setdefault(o['layer'],[]).append(i)
  if o['kind']=='via':
   if o['id'] in vi:join(i,vi[o['id']])
   else:vi[o['id']]=i
 for ids in by.values():
  tree=STRtree([a[i]['geometry'] for i in ids])
  for i in ids:
   for k in tree.query(a[i]['geometry']):
    j=ids[int(k)]
    if j>i and a[i]['core'].distance(a[j]['core'])<=a[i]['radius']+a[j]['radius']+1e-8:join(i,j)
 return a,root
for vid,ly,tid,seg,width in targets:
 v=via[vid];net=v['net_name'];anchor=next(o for o in obs if o['id']==tid and o['layer']==ly and o['segment']==seg);aa,root=component_graph(obs,net);ai=next(i for i,o in enumerate(aa) if o['id']==tid and o['layer']==ly and o['segment']==seg);vi=next(i for i,o in enumerate(aa) if o['id']==vid);oldcomp=[o for i,o in enumerate(aa) if root(i)==root(ai) and o['layer']==ly];newcomp=[o for i,o in enumerate(aa) if root(i)==root(vi) and o['layer']==ly];half=width/2
 pairs=[]
 for u in oldcomp:
  for z in newcomp:
   gap=u['core'].distance(z['core'])-u['radius']-z['radius']
   if gap<15:
    a,b=nearest_points(u['core'],z['core']);pairs.append((gap,u,z,a,b))
 pairs.sort(key=lambda q:q[0]);selected=pairs[:40] if vid!='m_via_870' else pairs[:200]
 # Multi-source and multi-goal graph uses exact points on proven source/target component cores.
 starts=[q[3] for q in selected];ends=[q[4] for q in selected];assert starts and ends;start=starts[0];end=ends[0]
 print('routing',vid,ly,'source objects',len(oldcomp),'target objects',len(newcomp),'pairs',len(selected),flush=True)
 obstacles=[]
 for o in obs:
  if o['layer']==ly and o['net']!=net:obstacles.append(padded(o['core'],o['radius']+half+.10001))
 for h in holes:
  if h['id']!=vid and h['id'] not in {o['id'] for o in oldcomp if o['kind']=='via'}:obstacles.append(h['center'].buffer(h['radius']+half+.20001,quad_segs=32))
 # Add frozen windows all-layer, with full route-copper support kept exterior.
 obstacles += [w['geometry'].buffer(half+.00001) for w in regions]
 forbidden=unary_union(obstacles);blocked=prep(forbidden);board=box(-27.3,-19.8,27.3,19.8);roi=box(min(p.x for p in starts+ends)-3,max(-19.75,min(p.y for p in starts+ends)-3),max(p.x for p in starts+ends)+3,max(p.y for p in starts+ends)+3).intersection(board)
 def free(a,b):return roi.covers(LineString([a,b])) and not blocked.intersects(LineString([a,b]))
 step=.025;origin=(end.x,end.y);point=lambda k:(origin[0]+k[0]*step,origin[1]+k[1]*step);goal=(0,0);dist={};prev={};seedpoint={};heap=[];goals={}
 for p in ends:
  k0=(round((p.x-end.x)/step),round((p.y-end.y)/step))
  for dx in range(-2,3):
   for dy in range(-2,3):
    k=(k0[0]+dx,k0[1]+dy)
    if free(point(k),(p.x,p.y)):goals[k]=p
 for p in starts:
  k0=(round((p.x-end.x)/step),round((p.y-end.y)/step))
  for dx in range(-2,3):
   for dy in range(-2,3):
    k=(k0[0]+dx,k0[1]+dy)
    if free((p.x,p.y),point(k)):
     cost=p.distance(Point(point(k)))
     if cost<dist.get(k,1e99):dist[k]=cost;prev[k]=None;seedpoint[k]=p;heapq.heappush(heap,(cost,cost,k))
 visited=0;found=None;beg=time.monotonic()
 while heap and visited<100000 and time.monotonic()-beg<180:
  _,cost,k=heapq.heappop(heap)
  if cost>dist[k]+1e-12:continue
  visited+=1
  if k in goals:found=k;break
  for dx,dy in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
   z=(k[0]+dx,k[1]+dy);nc=cost+step*math.hypot(dx,dy)
   if nc>=dist.get(z,1e99) or not free(point(k),point(z)):continue
   dist[z]=nc;prev[z]=k;heapq.heappush(heap,(nc,nc,z))
 receipt=dict(via=vid,net=net,layer=ly,oldAttachment=tid,segment=seg,widthMm=width,startMm=[start.x,start.y],componentPairGoalSeedMm=[end.x,end.y],movedViaMm=[v['x'],v['y']],sameNetEndpointViaExemptions=sorted({o['id'] for o in oldcomp if o['kind']=='via'}),visited=visited,elapsedSeconds=time.monotonic()-beg,routed=found is not None)
 if found is not None:
  keys=[];k=found
  while k is not None:keys.append(k);k=prev[k]
  p=seedpoint[keys[-1]];e=goals[found];pts=[(p.x,p.y)]+[point(k) for k in reversed(keys)]+[(e.x,e.y)];smooth=[pts[0]];i=0
  while i<len(pts)-1:
   j=len(pts)-1
   while j>i+1 and not free(pts[i],pts[j]):j-=1
   smooth.append(pts[j]);i=j
  g=LineString(smooth);support=padded(g,half);rm=assert_exterior(support,regions);name='pcb_trace_adv_fourvia_alternate_'+vid+'_'+ly;trace=dict(type='pcb_trace',pcb_trace_id=name,net_name=net,route=[dict(route_type='wire',x=x,y=y,width=width,layer=ly) for x,y in smooth],subcircuit_id=v['subcircuit_id'])
  if v.get('subcircuit_connectivity_map_key'):trace['subcircuit_connectivity_map_key']=v['subcircuit_connectivity_map_key']
  rows.append(trace);receipt.update(actualRoutedStartMm=list(smooth[0]),actualRoutedGoalMm=list(smooth[-1]),traceId=name,pointsMm=smooth,lengthMm=g.length,regionMetrics=rm);obs,holes=model(rows)
  if vid=='m_via_870':v['pcb_trace_id']=name
 receipts.append(receipt);print(vid,ly,receipt['routed'],visited,receipt.get('lengthMm'),flush=True)
# A partial repair is retained as explicitly incomplete, never silently discarded.
out.mkdir();b=json.dumps(rows,separators=(',',':')).encode();(out/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));(out/'placed-pads.json').write_bytes((src/'placed-pads.json').read_bytes());spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);orig=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json').read_bytes();d=m.create(orig,b);assert m.restore(orig,d)==b;(out/'candidate.delta.json.gz').write_bytes(gzip.compress(m.encode(d),mtime=0));report=dict(inputSha256=SHA(raw),candidateSha256=SHA(b),producerSha256=SHA(Path(__file__).read_bytes()),routes=receipts,allRequestedConnectionsRouted=all(x['routed'] for x in receipts),existingSourceAndTraceGeometryUnchanged=True,noNewDrills=True,noAdditionalPourCuts=True,historicalGuardMismatchUnresolved=True,fullNativeElectricalPassed=False,manufacturingHold=True);(out/'route-receipt.json').write_text(json.dumps(report,indent=2)+'\n');print(SHA(b))
