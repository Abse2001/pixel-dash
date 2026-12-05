"""Restore applied control routes, trimming only pending supply additions.

Used when the restored power plane blocks a control terminal's only legal exit.
The 5 V feed can then receive a separate interlayer reinforcement.
"""
from pathlib import Path
R=Path(__file__).resolve().parent
exec(compile((R/'route-geometric-repairs.py').read_text().split('order=[')[0],str(R/'route-geometric-repairs.py'),'exec'))
base={}
for q in json.loads((R/'pours.json').read_text()):
 key=(q['layer'],q['net']);base.setdefault(key,[]).append(Polygon([(v['x'],v['y']) for v in q['outer']], [[(v['x'],v['y']) for v in h] for h in q['holes']]))
base={k:unary_union(gs) for k,gs in base.items()}
for key,g in base.items():
 ly,net=key
 if net not in {'CM4_EN1V8','NEXTRST_OUT','SCL0_OUT','SD_PWR_ON_OUT'}:continue
 extra=g.difference(pours.get(key,Polygon()))
 if extra.area<1e-10:continue
 protected=box(*lock).union(unary_union([Polygon([(v['x'],v['y']) for v in w['polygon']]) for w in secondary['windows'] if w['layer']==ly]))
 if extra.intersection(protected).area>1e-10:raise RuntimeError('Applied frozen control copper was missing')
 cut=extra.buffer(.11,quad_segs=32).difference(protected)
 for other,shape in list(pours.items()):
  if other[0]!=ly or other[1]==net:continue
  removable=shape.difference(base.get(other,Polygon())).intersection(cut)
  if removable.area>1e-10:pours[other]=shape.difference(removable);rebuild([other])
 pours[key]=pours.get(key,Polygon()).union(g);rebuild([key])
 print('Restored applied control',net,ly,extra.area,'mm2',flush=True)
checkpoint('applied controls restored; separate VIN reinforcement required')
