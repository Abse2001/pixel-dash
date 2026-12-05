"""Add a parallel supply feed outside locked copper, using existing through vias.
Writes only the saved geometric candidate; widening and all release checks follow.
"""
from pathlib import Path
import os,math
R=Path(__file__).resolve().parent
exec(compile((R/'route-geometric-repairs.py').read_text().split('order=[')[0],str(R/'route-geometric-repairs.py'),'exec'))
if any(q['lockedCopperRemovedMm2']>1e-10 or q['removedAddedCopperMm2']>1e-8 for q in counterfactual):raise RuntimeError('Reinforcement requires the already-applied complete candidate')
net=os.environ.get('REINFORCE_NET','VDD_CORE')
source_tag=os.environ.get('REINFORCE_SOURCE','V_SRC_'+net)
src=next((v for v in p['vias'] if v['name']==source_tag),None)
if src is None:
 source_ref={'V_PMIC_FB2':'U_PMIC.pin24'}.get(source_tag,source_tag)
 src=next((v for v in pads if v['ref']==source_ref and v['net']==net),None)
if src is None:raise RuntimeError('Source contact not found: '+source_tag)
print('Reinforce from existing contact',source_tag,src['x'],src['y'],flush=True)
targets=[v for v in p['vias'] if v['net']==net and str(v.get('ball','')).startswith('U1.') and (v['x']>lock[2]+.3 or v['y']<lock[1]-.3 or v['y']>lock[3]+.3)]
if os.environ.get('REINFORCE_TARGET_VIA'):targets=[v for v in p['vias'] if v['name']==os.environ['REINFORCE_TARGET_VIA'] and v['net']==net]
if not targets:raise RuntimeError('No unlocked existing CPU supply vias')
width=float(os.environ.get('REINFORCE_WIDTH','.1'))
source_radius=float(os.environ.get('REINFORCE_SOURCE_RADIUS','2.0'))
target_radius=float(os.environ.get('REINFORCE_TARGET_RADIUS','.75'))
candidates=[]
for ly in ['bottom','top','inner4','inner1','inner3','inner2']:
 free,foreign=constraints(net,ly,width);fs=pieces(free);tree=STRtree(fs);own=metal.get((ly,net),Polygon())
 a=own.intersection(Point(src['x'],src['y']).buffer(source_radius)).buffer(width/2-.03)
 b=own.intersection(unary_union([Point(v['x'],v['y']).buffer(target_radius) for v in targets])).buffer(width/2-.03)
 ai={int(i) for i in tree.query(a,predicate='intersects')};bi={int(i) for i in tree.query(b,predicate='intersects')}
 locked=box(*lock).union(unary_union([Polygon([(v['x'],v['y']) for v in w['polygon']]) for w in secondary['windows'] if w['layer']==ly]))
 for i in ai&bi:
  aa=unary_union(pieces(a.intersection(fs[i]))).buffer(-1e-7);bb=unary_union(pieces(b.intersection(fs[i]))).buffer(-1e-7)
  if aa.is_empty or bb.is_empty:continue
  u,v=nearest_points(aa,bb);pts=path_inside(fs[i],u.coords[0],v.coords[0])
  if not pts:continue
  wire=LineString(pts)
  if wire.buffer(width/2).difference(own).area<.02:continue
  squares=0.
  for u,v in zip(pts,pts[1:]):
   n=max(1,math.ceil(math.dist(u,v)/.5))
   for k in range(n):
    x=(u[0]+(v[0]-u[0])*k/n,u[1]+(v[1]-u[1])*k/n);y=(u[0]+(v[0]-u[0])*(k+1)/n,u[1]+(v[1]-u[1])*(k+1)/n)
    line=LineString([x,y]);r=min(.3,line.distance(locked)-.125,line.distance(foreign)-.111)
    estimated_width=max(width,math.floor(2*r*100)/100);squares+=line.length/estimated_width
  rs=.000616 if ly in ('top','bottom') else .001234
  score=squares*rs+wire.length*.00001
  candidates.append((score,ly,pts,wire.length));print('parallel-feed candidate',net,ly,round(wire.length,2),'mm estimated path resistance',round(squares*rs*1000,2),'mOhm',flush=True)
if not candidates:raise RuntimeError('No legal parallel supply feed with current locked copper')
score,ly,pts,length=min(candidates,key=lambda q:q[0]);add_path(net,ly,pts,width);checkpoint('parallel supply reinforcement '+net)
print('Saved parallel supply feed',net,ly,length,'mm; requires widening and DC verification.',flush=True)
