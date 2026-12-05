"""Counterfactual only: restore VIN with one unlocked control pour absent.

Requires an explicitly selected scratch progress file. Never writes active inputs
or the real pending candidate. Disconnected controls make this non-release data.
"""
from pathlib import Path
import os
R=Path(__file__).resolve().parent
target=Path(os.environ['GEOMETRIC_PROGRESS_PATH']).resolve()
assert target!=(R/'dist/geometric-repair-progress.json').resolve()
exec(compile((R/'route-geometric-repairs.py').read_text().split('order=[')[0],str(R/'route-geometric-repairs.py'),'exec'))
net=os.environ['DIAGNOSE_CONTROL']
assert net in ('SD_PWR_ON_OUT','NEXTRST_OUT','SCL0_OUT','CM4_EN1V8')
ly='inner3'
protected=box(*lock).union(unary_union([Polygon([(v['x'],v['y']) for v in w['polygon']]) for w in secondary['windows'] if w['layer']==ly]))
key=(ly,net);pours[key]=pours.get(key,Polygon()).intersection(protected);rebuild([key])
key=(ly,'VIN_5V');before=pours.get(key,Polygon())
foreign=unary_union([g for (l,n),g in hard.items() if l==ly and n!='VIN_5V']+[g for (l,n),g in pours.items() if l==ly and n not in ('VIN_5V','GND')])
allowed=box(edge['x0']+.2,edge['y0']+.2,edge['x1']-.2,edge['y1']-.2).difference(protected.buffer(1e-8))
extra=original[key].difference(before).intersection(allowed).difference(foreign.buffer(.111,quad_segs=32)).buffer(-.045).buffer(.045).intersection(allowed)
assert extra.intersection(protected).area<1e-12
pours[key]=before.union(extra)
if (ly,'GND') in pours:pours[(ly,'GND')]=pours[(ly,'GND')].difference(extra.buffer(.11).intersection(allowed))
rebuild([key,(ly,'GND')]);checkpoint('DIAGNOSTIC ONLY: control absent '+net)
print('Diagnostic removed control',net,'restored VIN area',extra.area,flush=True)
