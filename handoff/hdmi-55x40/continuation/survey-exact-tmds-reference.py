#!/usr/bin/env python3
"""Static projected-pour coverage of exact TMDS leg samples, not RF return qualification."""
import argparse,hashlib,json,math,pathlib
import numpy as np
p=argparse.ArgumentParser(description=__doc__);p.add_argument('native',type=pathlib.Path);a=p.parse_args()
b=a.native.read_bytes();sha=hashlib.sha256(b).hexdigest();assert sha=='957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8';r=json.loads(b)
stack=['top','inner1','inner2','inner3','inner4','bottom']
def ring(v):
 q=np.array([[p['x'],p['y']] for p in v['vertices']]);return q,np.roll(q,-1,axis=0)
def inside(x,y,rs):
 u,v=rs;cross=(u[:,1]>y)!=(v[:,1]>y)
 if not cross.any():return False
 z=u[cross];w=v[cross]
 return bool(np.count_nonzero(x<(w[:,0]-z[:,0])*(y-z[:,1])/(w[:,1]-z[:,1])+z[:,0])%2)
pours={}
for q in r:
 if q['type']!='pcb_copper_pour':continue
 assert q['shape']=='brep'
 s=q['brep_shape'];out=ring(s['outer_ring']);bb=[float(out[0][:,0].min()),float(out[0][:,1].min()),float(out[0][:,0].max()),float(out[0][:,1].max())]
 pours.setdefault(q['layer'],[]).append((q['net_name'],q['pcb_copper_pour_id'],bb,out,[ring(h) for h in s['inner_rings']]))
def cover(layer,x,y):
 hits=[]
 for net,pid,bb,out,holes in pours.get(layer,[]):
  if bb[0]<=x<=bb[2] and bb[1]<=y<=bb[3] and inside(x,y,out) and not any(inside(x,y,h) for h in holes):hits.append((net,pid))
 return hits
rows=[]
for q in r:
 net=q.get('net_name','')
 if q['type']!='pcb_trace' or not any(net==f'HDMI0_{lane}_{leg}' for lane in ['TX0','TX1','TX2','CLK'] for leg in ['P','N']):continue
 for i,(u,v) in enumerate(zip(q['route'],q['route'][1:])):
  if u.get('route_type')!=v.get('route_type') or u.get('route_type')!='wire' or u.get('layer')!=v.get('layer'):continue
  dx=v['x']-u['x'];dy=v['y']-u['y'];length=math.hypot(dx,dy)
  if length<1e-9:continue
  n=max(1,math.ceil(length/.1));li=stack.index(u['layer']);adj=[stack[j] for j in [li-1,li+1] if 0<=j<len(stack)]
  for k in range(n):
   f=(k+.5)/n;x=u['x']+f*dx;y=u['y']+f*dy
   projection={}
   for layer in adj:
    center=cover(layer,x,y);left=cover(layer,x-.25*dy/length,y+.25*dx/length);right=cover(layer,x+.25*dy/length,y-.25*dx/length)
    nets=[set(n for n,p in q) for q in [center,left,right]]
    projection[layer]=dict(centerNetNames=sorted(nets[0]),threePointCollarCommonNetNames=sorted(set.intersection(*nets)))
   rows.append(dict(net=net,trace=q['pcb_trace_id'],segment=i,sample=k,xyMm=[x,y],traceLayer=u['layer'],weightLengthMm=length/n,adjacentPourProjection=projection))
summary={}
for row in rows:
 for layer,hits in row['adjacentPourProjection'].items():
  key=row['net']+'/'+row['traceLayer']+'/'+layer;s=summary.setdefault(key,dict(samples=0,lengthMm=0,noCenterPourSamples=0,centerNetLengthMm={},collarCommonNetLengthMm={}))
  s['samples']+=1;s['lengthMm']+=row['weightLengthMm'];s['noCenterPourSamples']+=not hits['centerNetNames']
  for metric,field in [('centerNetLengthMm','centerNetNames'),('collarCommonNetLengthMm','threePointCollarCommonNetNames')]:
   for n in hits[field]:s[metric][n]=s[metric].get(n,0)+row['weightLengthMm']
print(json.dumps(dict(scope='Exact-layout static projected pour survey; no vias/pads/trace copper modeled as reference; no continuous collar proof or RF return qualification',nativeSha256=sha,maxArcSampleStepMm=.1,collarOffsetsMm=[-.25,0,.25],method='Ray casting outer rings excluding inner rings; segment midpoint samples weighted by segment length/count; adjacent stack layers only; boundary points have no clearance guarantee',samples=len(rows),summary=summary,rows=rows,complianceEstablished=False),indent=2))
