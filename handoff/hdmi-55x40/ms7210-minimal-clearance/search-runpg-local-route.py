"""Search a tiny retained-endpoint CM4_3V3 reroute; read-only proposal only."""
import argparse,json,hashlib,importlib.util,heapq,math
from pathlib import Path
from shapely.geometry import Point,LineString,box
from shapely.ops import unary_union
from shapely.prepared import prep
s=importlib.util.spec_from_file_location('geo',Path(__file__).with_name('local-copper-geometry.py'));g=importlib.util.module_from_spec(s);s.loader.exec_module(g)
p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('output',type=Path);p.add_argument('--allow-pour-cuts',action='store_true');a=p.parse_args();raw=a.native.read_bytes();rows=json.loads(raw);cu,holes,padnet=g.context(rows)
removed={'source_net_57_'+str(i)for i in range(17,22)};rmap={q.get(q['type']+'_id'):q for q in rows}
for ident in removed:assert rmap[ident]['net_name']=='CM4_3V3' and rmap[ident]['source_trace_id']=='source_trace_880'
start=tuple(rmap['source_net_57_17']['route'][0][k]for k in ['x','y']);target=rmap['pcb_smtpad_1067'];assert padnet(target)=='CM4_3V3';end=(target['x'],target['y'])
roi=box(13.5,-11.1,18.5,-7.1);width=.1;gap=.10001
obstacles=[q['core'].buffer(q['radius']+gap+width/2,quad_segs=32) for q in cu if q['layer']=='top'and q['net']!='CM4_3V3'and q['id']not in removed and not(a.allow_pour_cuts and q['kind']=='pour')and q['core'].distance(roi)<q['radius']+.2]
obstacles += [q['core'].buffer(q['radius']+.20001+width/2,quad_segs=32)for q in holes if q['net']!='CM4_3V3'and q['core'].distance(roi)<.5]
obs=unary_union(obstacles);po=prep(obs)
def safe(a,b):return not po.intersects(LineString([a,b]))
step=.025;x0,y0=13.5,-11.1;nx,ny=201,161
coords={(i,j):(x0+i*step,y0+j*step)for i in range(nx)for j in range(ny)}
valid={k:v for k,v in coords.items()if not po.intersects(Point(v))}
starts=[k for k,v in valid.items()if math.dist(v,start)<.12 and safe(start,v)];goals={k for k,v in valid.items()if math.dist(v,end)<.12 and safe(v,end)}
heap=[];cost={};prev={}
for k in starts:cost[k]=math.dist(start,coords[k]);heapq.heappush(heap,(cost[k]+math.dist(coords[k],end),k))
hit=None
while heap:
 _,k=heapq.heappop(heap)
 if k in goals:hit=k;break
 for di,dj in [(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)]:
  z=(k[0]+di,k[1]+dj)
  if z not in valid or not safe(coords[k],coords[z]):continue
  c=cost[k]+math.dist(coords[k],coords[z])
  if c<cost.get(z,float('inf')):cost[z]=c;prev[z]=k;heapq.heappush(heap,(c+math.dist(coords[z],end),z))
path=[]
if hit:
 k=hit
 while True:
  path.append(coords[k])
  if k not in prev:break
  k=prev[k]
 path=[start]+list(reversed(path))+[end];smooth=[path[0]];i=0
 while i<len(path)-1:
  j=next(j for j in range(len(path)-1,i,-1)if safe(path[i],path[j]));smooth.append(path[j]);i=j
 path=smooth
assert all(safe(x,y)for x,y in zip(path,path[1:]))
cuts=[]
if path:
 corridor=LineString(path).buffer(gap+width/2,quad_segs=64)
 cuts=[dict(pourId=q['id'],net=q['net'],cutAreaMm2=q['core'].intersection(corridor).area)for q in cu if q['kind']=='pour'and q['layer']=='top'and q['net']!='CM4_3V3'and q['core'].intersects(corridor)]
out=dict(nativeSha256=hashlib.sha256(raw).hexdigest(),removedTraceIds=sorted(removed),retainedBoundaryTraceId='source_net_57_16',terminalPadId='pcb_smtpad_1067',net='CM4_3V3',widthMm=width,minimumForeignCuGapMm=gap,start=start,end=end,path=path,found=bool(path),foreignPourCuts=cuts,searchCounts=dict(starts=len(starts),goals=len(goals),valid=len(valid),visited=len(cost)),manufacturingHold=True)
a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
