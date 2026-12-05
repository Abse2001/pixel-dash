"""Find a constructed repair whose relocation opens a blocked net's corridor.
Reads the saved candidate without changing it or any active board file.
"""
from pathlib import Path
import os,json
R=Path(__file__).resolve().parent
exec(compile((R/'route-geometric-repairs.py').read_text().split('order=[')[0],str(R/'route-geometric-repairs.py'),'exec'))
target=os.environ.get('TARGET_NET','GPIO_IO');gs=groups_for(target)
if len(gs)!=2:raise RuntimeError('Diagnostic currently expects exactly two groups')
def shared(ly,overlap=.02):
 free,_=constraints(target,ly);fs=pieces(free);tree=STRtree(fs);hits=[]
 for g in gs:
  extent=g['metal'].get(ly,Polygon()).buffer(overlap)
  hits.append(set(int(j) for j in tree.query(extent,predicate='intersects') if extent.intersection(fs[j]).area>1e-9))
 return bool(hits[0]&hits[1]),[len(v) for v in hits]
for ly in layers:print('CURRENT',ly,shared(ly),shared(ly,.04),flush=True)
minor=min(gs,key=lambda g:sum(t['kind']=='pad' for t in g['terminals']))
choices=[]
for i,q in enumerate(newpaths):
 if q['net']==target:continue
 wire=LineString([(v['x'],v['y']) for v in q['pts']]);g=minor['metal'].get(q['layer'],Polygon())
 choices.append((wire.distance(g),i,q))
choices.sort(key=lambda q:q[0]);found=[]
for distance,i,q in choices:
 if len(found)>=5:break
 key=(q['layer'],q['net']);old=hard.get(key,Polygon())
 remain=[base_hard.get(key,Polygon())]+[LineString([(v['x'],v['y']) for v in p['pts']]).buffer(p['w']/2,quad_segs=32) for j,p in enumerate(newpaths) if j!=i and (p['layer'],p['net'])==key]
 hard[key]=unary_union(remain)
 ok,counts=shared(q['layer']);hard[key]=old
 print('RIP TEST',i,q['net'],q['layer'],'distance',round(distance,3),'opens',ok,flush=True)
 if ok:found.append(dict(index=i,net=q['net'],layer=q['layer'],lengthMm=LineString([(v['x'],v['y']) for v in q['pts']]).length,distanceMm=distance))
(R/'dist/geometric-rip-diagnosis.json').write_text(json.dumps(dict(target=target,candidates=found),indent=2)+'\n')
print('RELOCATION CANDIDATES',found,flush=True)
