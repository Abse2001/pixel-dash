"""Grow supply copper into available space outside every frozen region.

Only pending pours are changed. Fixed foreign copper retains 0.111 mm clearance;
ground must be repaired and all physical/DC/CAM checks rerun before use.
"""
from pathlib import Path
import os
R=Path(__file__).resolve().parent
exec(compile((R/'route-geometric-repairs.py').read_text().split('order=[')[0],str(R/'route-geometric-repairs.py'),'exec'))
growth=float(os.environ.get('POWER_GROWTH','.75'))
stats=[]
for net in os.environ.get('EXPAND_NETS','VDD_CORE,VDD_MPU,VDD_3V3,GPIO_IO,VDD_1V8').split(','):
 for ly in os.environ.get('EXPAND_LAYERS','inner3,inner2,inner1,inner4,top,bottom').split(','):
  key=(ly,net)
  before=pours.get(key,Polygon())
  own=metal.get(key,Polygon())
  if own.is_empty:continue
  protected=box(*lock).union(unary_union([Polygon([(v['x'],v['y']) for v in w['polygon']]) for w in secondary['windows'] if w['layer']==ly]))
  foreign=unary_union([g for (l,n),g in hard.items() if l==ly and n!=net]+[g for (l,n),g in pours.items() if l==ly and n not in (net,'GND')])
  mounts=unary_union([Point(h['x'],h['y']).buffer(h['d']/2+.5) for h in p['holes']])
  allowed=box(edge['x0']+.25,edge['y0']+.25,edge['x1']-.25,edge['y1']-.25).difference(protected.buffer(.125)).difference(mounts).difference(foreign.buffer(.111,quad_segs=32))
  # Opening removes narrow tips; retain original copper exactly via union below.
  grown=own.buffer(growth,quad_segs=16).intersection(allowed)
  grown=grown.buffer(-.05).buffer(.05).intersection(allowed)
  extra=grown.difference(own)
  if extra.area<1e-6:continue
  if extra.intersection(protected).area>1e-12:raise RuntimeError('Expansion entered a lock')
  pours[key]=before.union(grown)
  if (ly,'GND') in pours:pours[(ly,'GND')]=pours[(ly,'GND')].difference(grown.buffer(.11).intersection(allowed.buffer(.11).difference(protected.buffer(.001))))
  rebuild([key,(ly,'GND')]);stats.append(dict(net=net,layer=ly,addedMm2=extra.area))
  print('Expanded',net,ly,round(extra.area,4),'mm2',flush=True)
checkpoint('supply expansion outside locks; connectivity/DC/CAM required')
(R/'dist/expanded-power-copper.json').write_text(json.dumps(stats,indent=2)+'\n')
