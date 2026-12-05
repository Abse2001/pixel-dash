"""Clean only pours that become invalid on the Gerber's 1 nm coordinate grid.

No locked copper may change. No active files are written. Geometric changes must
be bounded by the serialization precision (20 nm endpoint bound) and rechecked in native CAD and CAM.
"""
from pathlib import Path
import json,hashlib,os
import shapely
from shapely.geometry import Polygon,box,LineString
from shapely.ops import unary_union
R=Path(__file__).resolve().parent
suffix='.pending-ddr-freeze' if os.environ.get('CLEAN_PENDING')=='1' else ''
p=json.loads((R/('plan.json'+suffix)).read_text());data=json.loads((R/('pours.json'+suffix)).read_text())
e=p['edge'];cx=(e['x0']+e['x1'])/2;cy=(e['y0']+e['y1'])/2
lock=json.loads((R/'ddr/frozen-layout.json').read_text())['protectedBoxMm']
secondary=json.loads((R/'frozen-inputs/protected-secondary.json').read_text())
def polygon(q,rounded=False):
 def ring(vertices):
  return [(round(v['x']-cx,6)+cx,round(v['y']-cy,6)+cy) if rounded else (v['x'],v['y']) for v in vertices]
 return Polygon(ring(q['outer']),[ring(h) for h in q['holes']])
out=[];changed=[]
for index,q in enumerate(data):
 snapped=polygon(q,True)
 if snapped.is_valid:out.append(q);continue
 crossing=False
 for ring in [snapped.exterior,*snapped.interiors]:
  coords=list(ring.coords);edges=[LineString([a,b]) for a,b in zip(coords,coords[1:]) if a!=b]
  if edges and shapely.STRtree(edges).query(edges,predicate='crosses').shape[1]:crossing=True;break
 if not crossing:out.append(q);continue
 original=polygon(q)
 fixed=shapely.set_precision(original,.000001,mode='valid_output')
 protected=box(*lock).union(unary_union([Polygon([(v['x'],v['y']) for v in w['polygon']]) for w in secondary['windows'] if w['layer']==q['layer']]))
 if not original.intersection(protected).is_empty:raise RuntimeError('Rounded invalid pour touches a lock; requires targeted repair: '+str(index))
 delta=original.symmetric_difference(fixed).area;distance=original.hausdorff_distance(fixed)
 if delta>original.length*.000002+1e-10 or distance>.000020:raise RuntimeError('Precision cleanup exceeds 20 nm endpoint / 2 nm area geometry bound: '+str(dict(index=index,layer=q['layer'],net=q['net'],delta=delta,distance=distance,area=original.area,length=original.length)))
 pieces=list(fixed.geoms) if hasattr(fixed,'geoms') else [fixed]
 for g in pieces:
  if g.geom_type!='Polygon' or g.is_empty:continue
  item=dict(layer=q['layer'],net=q['net'],outer=[dict(x=x,y=y) for x,y in list(g.exterior.coords)[:-1]],holes=[[dict(x=x,y=y) for x,y in list(h.coords)[:-1]] for h in g.interiors],area=g.area)
  check=polygon(item,True)
  if not check.is_valid:raise RuntimeError('Cleanup still invalid on output grid')
  out.append(item)
 changed.append(dict(index=index,layer=q['layer'],net=q['net'],changedAreaMm2=delta,hausdorffMm=distance))
 print('Precision repair',changed[-1],flush=True)
for kind,value in [('plan',p),('routes',json.loads((R/('routes.json'+suffix)).read_text())),('pours',out)]:
 (R/(kind+'.json.pending-ddr-freeze')).write_text(json.dumps(value))
success=json.loads((R/'local-candidate-success.json').read_text())
success['sourceInputs']={k:hashlib.sha256((R/(k+'.json')).read_bytes()).hexdigest() for k in ['plan','routes','pours']}
success['precisionCleanup']=changed
(R/'local-candidate-success.json').write_text(json.dumps(success))
(R/'dist/gerber-precision-cleanup.json').write_text(json.dumps(changed,indent=2)+'\n')
print('Pending precision cleanup:',len(changed),'pours; guard/native/DC/CAM still required.')
