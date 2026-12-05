"""Rip only added control-route pours that cut the original 5 V supply plane.

Original copper, physical traces/vias and every lock remain intact. The four
added control nets must be rerouted before any candidate can be applied.
"""
from pathlib import Path
R=Path(__file__).resolve().parent
exec(compile((R/'route-geometric-repairs.py').read_text().split('order=[')[0],str(R/'route-geometric-repairs.py'),'exec'))
targets={'SCL0_OUT','SD_PWR_ON_OUT','CM4_EN1V8','NEXTRST_OUT'}
old=json.loads((R/'active-local-lines.json').read_text());removed=[]
for net in sorted(targets):
 for ly in layers:
  key=(ly,net)
  lines=[LineString([(v['x'],v['y']) for v in q['pts']]).buffer(q.get('width',.15)/2+.000001,quad_segs=32) for q in old if q['net']==net and q['layer']==ly]
  if not lines or key not in pours:continue
  protected=box(*lock).union(unary_union([Polygon([(v['x'],v['y']) for v in w['polygon']]) for w in secondary['windows'] if w['layer']==ly]))
  cut=unary_union(lines).difference(original.get(key,Polygon())).difference(protected.buffer(.000001))
  before=pours[key];after=before.difference(cut);delta=before.difference(after)
  if delta.intersection(protected).area>1e-12:raise RuntimeError('Would remove locked control copper')
  if delta.area>1e-10:
   pours[key]=after;rebuild([key]);removed.append(dict(net=net,layer=ly,areaMm2=delta.area))
   print('Relocate added control copper',removed[-1],flush=True)
checkpoint('added controls removed to restore VIN plane; rerouting required')
(R/'dist/relocated-vin-blockers.json').write_text(json.dumps(removed,indent=2)+'\n')
