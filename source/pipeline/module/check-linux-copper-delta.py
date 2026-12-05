"""Prove the Linux bring-up revision changes only the USB-ID isolation gap.

Compare every manufactured pad, via, trace and pour with the published 0.8.3
Git object, independently of the narrower DDR/secondary preservation windows.
Netlist/source IDs may change; physical geometry must not.
"""
from pathlib import Path
import hashlib,json,subprocess
from collections import Counter
from shapely.geometry import LineString,box
from shapely.ops import unary_union
R=Path(__file__).resolve().parent;ROOT=R.parents[2]
BASE='8641e58529a4f6e1f0ecd12263345b1e80e01614'
old=json.loads(subprocess.check_output(['git','show',BASE+':index.circuit.json'],cwd=ROOT));new=json.loads((R/'dist/module.circuit.json').read_text())
def stable(row):return json.dumps(row,sort_keys=True,separators=(',',':'))
def geometry(q):
 t=q['type']
 if t=='pcb_smtpad':return {k:q.get(k) for k in ['shape','x','y','radius','width','height','ccw_rotation','layer']}
 if t=='pcb_via':return {k:q.get(k) for k in ['x','y','hole_diameter','outer_diameter','layers','from_layer','to_layer']}
 if t=='pcb_copper_pour':return {k:q.get(k) for k in ['shape','layer','net_name','brep_shape','covered_with_solder_mask']}
 if t=='pcb_trace':return dict(net=q['net_name'],route=[{k:p.get(k) for k in ['route_type','x','y','width','layer','from_layer','to_layer']} for p in q['route']])
 if t=='pcb_hole':return {k:q.get(k) for k in ['x','y','hole_diameter','hole_shape']}
 raise ValueError(t)
counts={}
for typ in ['pcb_smtpad','pcb_via','pcb_copper_pour','pcb_hole','pcb_trace']:
 def subset(cj):return [geometry(q) for q in cj if q['type']==typ and not(typ=='pcb_trace' and q.get('net_name') in ['USB0_ID','USB_ID_CARRIER'])]
 a,b=subset(old),subset(new)
 assert Counter(map(stable,a))==Counter(map(stable,b)),typ+' changed outside USB-ID control'
 counts[typ]=len(b)
def id_shapes(cj):
 shapes=[]
 for q in cj:
  if q['type']!='pcb_trace' or q.get('net_name') not in ['USB0_ID','USB_ID_CARRIER']:continue
  for a,b in zip(q['route'],q['route'][1:]):
   if a['route_type']==b['route_type']=='wire' and a['layer']==b['layer']:
    assert a['layer']=='top'
    shapes.append(LineString([(a['x'],a['y']),(b['x'],b['y'])]).buffer(a['width']/2,quad_segs=32))
 return unary_union(shapes)
a,b=id_shapes(old),id_shapes(new);added=b.difference(a);removed=a.difference(b)
p=json.loads((R/'plan.json').read_text());e=p['edge'];cx=(e['x0']+e['x1'])/2;cy=(e['y0']+e['y1'])/2
expected=box(-40.050001-cx,8.999999-cy,-39.949999-cx,9.500001-cy)
assert added.area<1e-10 and removed.difference(expected).area<1e-10
assert .042<removed.area<.0423
report=dict(passed=True,baselineCommit=BASE,circuitSha256=hashlib.sha256((R/'dist/module.circuit.json').read_bytes()).hexdigest(),checkerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),unchangedGeometryCounts=counts,addedCopperMm2=added.area,removedCopperMm2=removed.area,onlyChange='top-layer unlocked USB-ID control gap; all other trace, pad, via, pour and mounting-hole geometries exact')
(R/'dist/linux-copper-delta.json').write_text(json.dumps(report,indent=2)+'\n')
print('PASS complete physical delta: only %.6f mm2 removed for USB-ID isolation; all other copper/pads/drills exact.'%removed.area)
