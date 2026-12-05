"""Recover ground access by trimming only newly expanded supply pours.

Original foreign copper and every frozen region remain obstacles. Active board
files are untouched; the pending candidate needs all preservation/physical checks.
"""
from pathlib import Path
R=Path(__file__).resolve().parent
exec(compile((R/'route-geometric-repairs.py').read_text().split('order=[')[0],str(R/'route-geometric-repairs.py'),'exec'))
base={}
for q in json.loads((R/'pours.json').read_text()):
 key=(q['layer'],q['net'])
 g=Polygon([(v['x'],v['y']) for v in q['outer']], [[(v['x'],v['y']) for v in h] for h in q['holes']])
 base.setdefault(key,[]).append(g)
base={key:unary_union(gs) for key,gs in base.items()}
# Do not keep new islands created by expansion beyond a protected boundary.
for net in ['VDD_CORE','VDD_MPU','VDD_3V3','GPIO_IO','VDD_1V8','VIN_5V','CM4_1V8','CM4_3V3','VSYS']:
 groups=groups_for(net)
 for ly in layers:
  key=(ly,net)
  if key not in pours:continue
  live=unary_union([g['metal'].get(ly,Polygon()) for g in groups])
  orphan=pours[key].difference(base.get(key,Polygon())).difference(live)
  if orphan.area>1e-8:
   pours[key]=pours[key].difference(orphan);rebuild([key])
   print('Trimmed unconnected new supply island',net,ly,orphan.area,flush=True)
normal_constraints=constraints
def ground_constraints(net,ly,width=.1):
 global pours
 if net!='GND':return normal_constraints(net,ly,width)
 current=pours
 try:
  pours=base
  return normal_constraints(net,ly,width)
 finally:pours=current
constraints=ground_constraints
normal_add_path=add_path
def trim_and_add(net,ly,pts,width=.1):
 if net!='GND':raise RuntimeError('Ground repair only')
 wire=LineString(pts);cut=wire.buffer(width/2+.111,quad_segs=32)
 for key,g in list(pours.items()):
  if key[0]!=ly or key[1]=='GND':continue
  removed=g.intersection(cut)
  if removed.area<1e-10:continue
  if removed.intersection(base.get(key,Polygon())).area>1e-9:raise RuntimeError('Would cut original supply copper')
  pours[key]=g.difference(cut);rebuild([key])
  print('Trimmed new supply growth for ground',key,removed.area,flush=True)
 normal_add_path(net,ly,pts,width)
add_path=trim_and_add
for iteration in range(50):
 groups=groups_for('GND')
 print('Pending ground groups',len(groups),flush=True)
 if len(groups)==1:break
 if not repair_one('GND'):raise RuntimeError('No ground repair using only expanded copper')
else:raise RuntimeError('Ground repair budget exhausted')
checkpoint('expanded ground repaired; final routing and all checks required')
