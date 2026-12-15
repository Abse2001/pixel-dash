#!/usr/bin/env python3
"""Actual obstacle/all438 guarded BOTTOM reference route; preserve all failed70 evidence."""
import copy,gzip,json,math,heapq,time,importlib.util,os
from pathlib import Path
from shapely.geometry import Point,LineString,box
from shapely.ops import unary_union
from shapely.prepared import prep
from via_diagnostic_geometry import SHA,model,protection,assert_exterior,padded,record_hash
here=Path(__file__).parent;src=Path('/workspace/hdmi-adv-rext-bottom-transfer-v70');out=Path('/workspace/hdmi-adv-rext-bottom-reference-wide-v72');assert not out.exists();assert os.statvfs('/workspace').f_bavail*os.statvfs('/workspace').f_frsize>2147483648;raw=gzip.decompress((src/'native-floorplan.circuit.json.gz').read_bytes());assert SHA(raw)=='876345adc4db9215d4ba99991739f715e3b349d6ec7ba00b511e20be7c24c51a';r=json.loads(raw);trace=next(q for q in r if q.get('pcb_trace_id')=='pcb_trace_adv_rext_transfer70_bottom'and q['type']=='pcb_trace');oldtrace=copy.deepcopy(trace);r.remove(trace);top=next(q for q in r if q.get('pcb_trace_id')=='pcb_trace_adv_rext_transfer70_top'and q['type']=='pcb_trace');oldtop=copy.deepcopy(top)
for p in top['route']:p['width']=.09
objects,holes=model(r);regs=protection(r,'/workspace/hdmi-adv-avc-top-ground-v61/connectivity-r4/plan.json');width=.09;half=.045;obstacles=[padded(o['core'],o['radius']+half+.10001)for o in objects if o['layer']=='bottom'and o['net']!='ADV_REXT'];obstacles += [h['center'].buffer(h['radius']+half+.20001,quad_segs=32)for h in holes if h['id']!='m_via_adv_rext_transfer70'];obstacles += [z['geometry'].buffer(half+.00001)for z in regs];forbidden=prep(unary_union(obstacles));bounds=box(9.5,-18.0,19.,-8.);start=(12.,-12.125);end=(13.22,-10.55);step=.025;point=lambda k:(end[0]+k[0]*step,end[1]+k[1]*step)
def free(a,b):
 g=LineString([a,b]);return bounds.covers(g)and not forbidden.intersects(g)
k0=(round((start[0]-end[0])/step),round((start[1]-end[1])/step));heap=[];dist={};prev={}
for x in range(-3,4):
 for y in range(-3,4):
  k=(k0[0]+x,k0[1]+y)
  if free(start,point(k)):dist[k]=math.dist(start,point(k));prev[k]=None;heapq.heappush(heap,(dist[k]+math.dist(point(k),end),dist[k],k))
visited=0;found=None;beg=time.monotonic()
while heap and visited<250000 and time.monotonic()-beg<180:
 _,cost,k=heapq.heappop(heap)
 if cost>dist[k]+1e-12:continue
 visited+=1
 if k==(0,0):found=k;break
 for dx,dy in[(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
  z=(k[0]+dx,k[1]+dy);nc=cost+step*math.hypot(dx,dy)
  if nc>=dist.get(z,1e99)or not free(point(k),point(z)):continue
  dist[z]=nc;prev[z]=k;heapq.heappush(heap,(nc+math.dist(point(z),end),nc,z))
report=dict(inputSha256=SHA(raw),producerSha256=SHA(Path(__file__).read_bytes()),oldFailedBottomTraceSha256=record_hash(oldtrace),topWidthOldMm=.1,topWidthNewMm=.09,topWidthChangeNotPadOrGuardChange=True,bottomWidthMm=width,visited=visited,elapsedSeconds=time.monotonic()-beg,bottomPathFound=found is not None,allForeignPoursAndReferenceCutsUnchanged=True,noNewDrills=True,manufacturingHold=True)
if found is not None:
 keys=[];k=found
 while k is not None:keys.append(k);k=prev[k]
 pts=[start]+[point(k)for k in reversed(keys)];smooth=[pts[0]];i=0
 while i<len(pts)-1:
  j=len(pts)-1
  while j>i+1 and not free(pts[i],pts[j]):j-=1
  smooth.append(pts[j]);i=j
 trace['route']=[dict(route_type='wire',x=x,y=y,layer='bottom',width=width)for x,y in smooth];r.append(trace);line=LineString(smooth);report.update(lengthMm=line.length,pointsMm=smooth,all438AddedSupportMetrics=assert_exterior(padded(line,half),regs))
else:r.append(oldtrace);report['failedBottomRouteRetainedForRejectionEvidenceOnly']=True
out.mkdir();b=json.dumps(r,separators=(',',':')).encode();(out/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);orig=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json').read_bytes();patch=m.create(orig,b);assert m.restore(orig,patch)==b;(out/'candidate.delta.json.gz').write_bytes(gzip.compress(m.encode(patch),mtime=0));report['candidateSha256']=SHA(b);(out/'bottom-reference-route-receipt.json').write_text(json.dumps(report,indent=2)+'\n');print(SHA(b),'routed',found is not None,'nodes',visited,'length',report.get('lengthMm'))
