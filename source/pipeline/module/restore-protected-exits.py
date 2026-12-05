"""Retain short existing control exits beyond frozen-region boundaries.

This lets new routes meet existing copper without entering a protected region.
Only newly restored/expanded supply copper may be trimmed for these exits.
"""
from pathlib import Path
R=Path(__file__).resolve().parent
exec(compile((R/'route-geometric-repairs.py').read_text().split('order=[')[0],str(R/'route-geometric-repairs.py'),'exec'))
base={}
for q in json.loads((R/'pours.json').read_text()):
 key=(q['layer'],q['net']);base.setdefault(key,[]).append(Polygon([(v['x'],v['y']) for v in q['outer']], [[(v['x'],v['y']) for v in h] for h in q['holes']]))
base={k:unary_union(gs) for k,gs in base.items()}
for net in ['CM4_EN1V8','NEXTRST_OUT','SCL0_OUT','SD_PWR_ON_OUT']:
 for ly in layers:
  key=(ly,net)
  if key not in base:continue
  protected=box(*lock).union(unary_union([Polygon([(v['x'],v['y']) for v in w['polygon']]) for w in secondary['windows'] if w['layer']==ly]))
  extra=base[key].intersection(protected.buffer(.4)).difference(pours.get(key,Polygon()))
  if extra.area<1e-10:continue
  if extra.intersection(protected).area>1e-10:raise RuntimeError('Retained frozen control exit was missing')
  cut=extra.buffer(.11,quad_segs=32).difference(protected)
  for other,g in list(pours.items()):
   if other[0]!=ly or other[1]==net:continue
   # Old applied copper is immutable in this operation; trim only pending additions.
   removable=g.difference(base.get(other,Polygon())).intersection(cut)
   if removable.area>1e-10:pours[other]=g.difference(removable);rebuild([other])
  pours[key]=pours.get(key,Polygon()).union(extra);rebuild([key])
  print('Retained old control exit',net,ly,extra.area,'mm2',flush=True)
checkpoint('control exits restored outside locks; rerouting/verification required')
