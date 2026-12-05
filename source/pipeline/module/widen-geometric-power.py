"""Widen constructed power repairs wherever clearance and frozen copper allow it.

Uses the saved geometric candidate only. Does not replace active board files.
Ground connectivity must be checked/repaired again after widening clearances.
"""
from pathlib import Path
import math
R=Path(__file__).resolve().parent
source=(R/'route-geometric-repairs.py').read_text()
exec(compile(source.split("order=[")[0],str(R/'route-geometric-repairs.py'),'exec'))
if not newpaths:raise RuntimeError('No saved geometric routes to widen')
original_paths=p['paths'][:-len(newpaths)]
caps={'VDD_CORE':.6,'VDDS_DDR':.6,'VDD_MPU':1.,'VIN_5V':1.,'VSYS':1.,'VDD_1V8':.4,'VDD_3V3':.4,'GPIO_IO':.4,'GPIO_1V8':.4,'PMIC_LDO2':.3,'VDDS_RTC':.2,'CM4_3V3':.3,'CM4_1V8':.3}
result=[];stats={}
paths=sorted(newpaths,key=lambda q:['VDD_CORE','VDDS_DDR','VDD_MPU','VIN_5V','VSYS'].index(q['net']) if q['net'] in ['VDD_CORE','VDDS_DDR','VDD_MPU','VIN_5V','VSYS'] else 10)
for q in paths:
 net=q['net'];ly=q['layer']
 if net not in caps:result.append(q);continue
 foreign=unary_union([g for (l,n),g in hard.items() if l==ly and n!=net]+[g for (l,n),g in pours.items() if l==ly and n not in (net,'GND')])
 locked=box(*lock).union(unary_union([Polygon([(v['x'],v['y']) for v in w['polygon']]) for w in secondary['windows'] if w['layer']==ly]))
 board=box(edge['x0'],edge['y0'],edge['x1'],edge['y1']).boundary
 mounts=unary_union([Point(h['x'],h['y']).buffer(h['d']/2+.5,quad_segs=32) for h in p['holes']])
 points=[(v['x'],v['y']) for v in q['pts']];fragments=[]
 for a,b in zip(points,points[1:]):
  n=max(1,math.ceil(math.dist(a,b)/.5))
  for k in range(n):
   u=(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n);v=(a[0]+(b[0]-a[0])*(k+1)/n,a[1]+(b[1]-a[1])*(k+1)/n)
   line=LineString([u,v]);limits=[caps[net]/2,line.distance(locked)-.125,line.distance(board)-.2,line.distance(mounts)]
   if not foreign.is_empty:limits.append(line.distance(foreign)-.111)
   width=max(q['w'],math.floor(2*min(limits)*100+1e-8)/100)
   if width>caps[net]+1e-7:raise RuntimeError('Invalid widening width')
   if fragments and abs(fragments[-1]['w']-width)<1e-8 and tuple(fragments[-1]['pts'][-1].values())==u:
    old=fragments[-1]['pts'];aa=(old[-2]['x'],old[-2]['y']);bb=(old[-1]['x'],old[-1]['y'])
    cross=(bb[0]-aa[0])*(v[1]-bb[1])-(bb[1]-aa[1])*(v[0]-bb[0])
    if abs(cross)<1e-9:old[-1]=dict(x=v[0],y=v[1]);continue
   fragments.append(dict(net=net,layer=ly,w=width,pts=[dict(x=u[0],y=u[1]),dict(x=v[0],y=v[1])]))
 for f in fragments:
  wire=LineString([(v['x'],v['y']) for v in f['pts']]);g=wire.buffer(f['w']/2,quad_segs=32)
  hard[(ly,net)]=hard.get((ly,net),Polygon()).union(g)
  if (ly,'GND') in pours:pours[(ly,'GND')]=pours[(ly,'GND')].difference(wire.buffer(f['w']/2+.11,quad_segs=32))
  result.append(f)
  st=stats.setdefault(net,dict(lengthMm=0.,squares=0.,minWidthMm=float('inf'),maxWidthMm=0.))
  st['lengthMm']+=wire.length;st['squares']+=wire.length/f['w'];st['minWidthMm']=min(st['minWidthMm'],f['w']);st['maxWidthMm']=max(st['maxWidthMm'],f['w'])
newpaths=result;p['paths']=original_paths+newpaths;rebuild();checkpoint('power repairs widened; all checks still required')
(R/'dist/geometric-power-widths.json').write_text(json.dumps(stats,indent=2)+'\n')
for n,s in stats.items():print(n,s,flush=True)
print('Saved widened candidate. Rerun route-geometric-repairs.py for ground and final connectivity.',flush=True)
