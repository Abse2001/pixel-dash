"""Restore original power copper in now-unused routing slots outside all locks.

Foreign pads, traces, via annuli and non-ground pours retain 0.11 mm clearance.
Only original copper footprints are restored; this cannot grow into frozen metal.
"""
from pathlib import Path
import os
R=Path(__file__).resolve().parent
exec(compile((R/'route-geometric-repairs.py').read_text().split('order=[')[0],str(R/'route-geometric-repairs.py'),'exec'))
restored=[]
for net in os.environ.get('RESTORE_NETS','VDD_CORE,VDD_MPU,VDD_1V8,VDD_3V3,GPIO_IO').split(','):
 for ly in layers:
  key=(ly,net)
  if key not in original:continue
  protected=box(*lock).union(unary_union([Polygon([(v['x'],v['y']) for v in w['polygon']]) for w in secondary['windows'] if w['layer']==ly]))
  allowed=box(edge['x0']+.2,edge['y0']+.2,edge['x1']-.2,edge['y1']-.2).difference(protected.buffer(1e-8))
  foreign=unary_union([g for (l,n),g in hard.items() if l==ly and n!=net]+[g for (l,n),g in pours.items() if l==ly and n not in (net,'GND')])
  before=pours.get(key,Polygon())
  extra=original[key].difference(before).intersection(allowed).difference(foreign.buffer(.111,quad_segs=32))
  # Discard sub-minimum-width slivers introduced by clipping narrow clearances.
  extra=extra.buffer(-.045).buffer(.045).intersection(allowed)
  if extra.area<1e-7:continue
  if extra.intersection(protected).area>1e-12:raise RuntimeError('Power restoration entered a copper lock')
  pours[key]=before.union(extra)
  if (ly,'GND') in pours:pours[(ly,'GND')]=pours[(ly,'GND')].difference(extra.buffer(.11).intersection(allowed))
  rebuild([key,(ly,'GND')]);restored.append(dict(net=net,layer=ly,areaMm2=extra.area))
  print('restored original power copper',net,ly,round(extra.area,4),'mm2',flush=True)
checkpoint('original power copper restored outside locks; all checks still required')
(R/'dist/restored-power-copper.json').write_text(json.dumps(restored,indent=2)+'\n')
