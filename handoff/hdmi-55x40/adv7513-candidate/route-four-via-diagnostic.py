#!/usr/bin/env python3
"""Bounded single-layer repair of independently enumerated old via attachment roles."""
import copy,gzip,heapq,importlib.util,json,math,os,time
from pathlib import Path
from shapely.geometry import Point,LineString,box
from shapely.ops import unary_union,nearest_points
from shapely.prepared import prep
from via_diagnostic_geometry import SHA,model,protection,assert_exterior,padded
here=Path(__file__).parent;src=Path('/workspace/hdmi-adv-four-via-apertures-v54');out=Path('/workspace/hdmi-adv-four-via-reconnected-v55');assert not out.exists();assert os.statvfs('/workspace').f_bavail*os.statvfs('/workspace').f_frsize>2147483648
raw=gzip.decompress((src/'native-floorplan.circuit.json.gz').read_bytes());assert SHA(raw)=='85255311e751d2a9f8856d2c8baa850598dd3a6450b68123d1c297000d6da676';rows=json.loads(raw);before=copy.deepcopy(rows);obs,holes=model(rows);regions=protection(rows,'/workspace/hdmi-adv-bulk1v8-bottom-v50/connectivity-r4/plan.json');via={q['pcb_via_id']:q for q in rows if q['type']=='pcb_via'};old={q['pcb_via_id']:q for q in json.loads(gzip.decompress(Path('/workspace/hdmi-adv-avc-fine-projection-v53/native-floorplan.circuit.json.gz').read_bytes())) if q['type']=='pcb_via'};targets=[('m_via_813','bottom','source_net_0_35',0,.1),('m_via_813','inner1','m_pour_3531',None,.1),('m_via_817','bottom','source_net_0_72',0,.1),('m_via_870','inner3','source_net_21_6',0,.1)];receipts=[]
for vid,ly,tid,seg,width in targets:
 v=via[vid];net=v['net_name'];anchor=next(o for o in obs if o['id']==tid and o['layer']==ly and o['segment']==seg);op=Point(old[vid]['x'],old[vid]['y']);start=nearest_points(op,anchor['core'])[1];end=Point(v['x'],v['y']);half=width/2
 obstacles=[]
 for o in obs:
  if o['layer']==ly and o['net']!=net:obstacles.append(padded(o['core'],o['radius']+half+.10001))
 for h in holes:
  if h['id']!=vid:obstacles.append(h['center'].buffer(h['radius']+half+.20001,quad_segs=32))
 # Add frozen windows all-layer, with full route-copper support kept exterior.
 obstacles += [w['geometry'].buffer(half+.00001) for w in regions]
 forbidden=unary_union(obstacles);blocked=prep(forbidden);board=box(-27.3,-19.8,27.3,19.8);roi=box(min(start.x,end.x)-1.5,max(-19.75,min(start.y,end.y)-1.5),max(start.x,end.x)+1.5,max(start.y,end.y)+1.5).intersection(board)
 def free(a,b):return roi.covers(LineString([a,b])) and not blocked.intersects(LineString([a,b]))
 step=.025;origin=(end.x,end.y);point=lambda k:(origin[0]+k[0]*step,origin[1]+k[1]*step);goal=(0,0);s0=(round((start.x-end.x)/step),round((start.y-end.y)/step));seeds=[]
 for dx in range(-3,4):
  for dy in range(-3,4):
   k=(s0[0]+dx,s0[1]+dy)
   if free((start.x,start.y),point(k)):seeds.append(k)
 dist={};prev={};heap=[]
 for k in seeds:dist[k]=start.distance(Point(point(k)));prev[k]=None;heapq.heappush(heap,(dist[k]+math.dist(point(k),point(goal)),dist[k],k))
 visited=0;found=None;beg=time.monotonic()
 while heap and visited<100000 and time.monotonic()-beg<90:
  _,cost,k=heapq.heappop(heap)
  if cost>dist[k]+1e-12:continue
  visited+=1
  if k==goal:found=k;break
  for dx,dy in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
   z=(k[0]+dx,k[1]+dy);nc=cost+step*math.hypot(dx,dy)
   if nc>=dist.get(z,1e99) or not free(point(k),point(z)):continue
   dist[z]=nc;prev[z]=k;heapq.heappush(heap,(nc+math.dist(point(z),point(goal)),nc,z))
 receipt=dict(via=vid,net=net,layer=ly,oldAttachment=tid,segment=seg,widthMm=width,startMm=[start.x,start.y],newViaMm=[end.x,end.y],visited=visited,elapsedSeconds=time.monotonic()-beg,routed=found is not None)
 if found is not None:
  keys=[];k=found
  while k is not None:keys.append(k);k=prev[k]
  pts=[(start.x,start.y)]+[point(k) for k in reversed(keys)];smooth=[pts[0]];i=0
  while i<len(pts)-1:
   j=len(pts)-1
   while j>i+1 and not free(pts[i],pts[j]):j-=1
   smooth.append(pts[j]);i=j
  g=LineString(smooth);support=padded(g,half);rm=assert_exterior(support,regions);name='pcb_trace_adv_fourvia_'+vid+'_'+ly;trace=dict(type='pcb_trace',pcb_trace_id=name,net_name=net,route=[dict(route_type='wire',x=x,y=y,width=width,layer=ly) for x,y in smooth],subcircuit_id=v['subcircuit_id'])
  if v.get('subcircuit_connectivity_map_key'):trace['subcircuit_connectivity_map_key']=v['subcircuit_connectivity_map_key']
  rows.append(trace);receipt.update(traceId=name,pointsMm=smooth,lengthMm=g.length,regionMetrics=rm);obs,holes=model(rows)
  if vid=='m_via_870':v['pcb_trace_id']=name
 receipts.append(receipt);print(vid,ly,receipt['routed'],visited,receipt.get('lengthMm'),flush=True)
# A partial repair is retained as explicitly incomplete, never silently discarded.
out.mkdir();b=json.dumps(rows,separators=(',',':')).encode();(out/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));(out/'placed-pads.json').write_bytes((src/'placed-pads.json').read_bytes());spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);orig=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json').read_bytes();d=m.create(orig,b);assert m.restore(orig,d)==b;(out/'candidate.delta.json.gz').write_bytes(gzip.compress(m.encode(d),mtime=0));report=dict(inputSha256=SHA(raw),candidateSha256=SHA(b),producerSha256=SHA(Path(__file__).read_bytes()),routes=receipts,allFourConnectionsRouted=all(x['routed'] for x in receipts),existingSourceAndTraceGeometryUnchanged=True,noNewDrills=True,noAdditionalPourCuts=True,historicalGuardMismatchUnresolved=True,fullNativeElectricalPassed=False,manufacturingHold=True);(out/'route-receipt.json').write_text(json.dumps(report,indent=2)+'\n');print(SHA(b))
