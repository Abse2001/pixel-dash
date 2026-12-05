"""Revalidate and apply a saved zero-new-drill route to pending geometry only."""
from pathlib import Path
import os
R=Path(__file__).resolve().parent
exec(compile((R/'route-geometric-repairs.py').read_text().split('order=[')[0],str(R/'route-geometric-repairs.py'),'exec'))
net=os.environ['EXTRA_VIA_NET'];width=float(os.environ.get('EXTRA_VIA_WIDTH','.1'))
q=json.loads((R/'dist'/('via-diagnostic-'+net+'.json')).read_text())
assert q['diagnosticOnly'] and q['net']==net and not q['newVias'], 'Only saved zero-new-drill diagnostics are supported'
assert q['inputs']==inputs and q['progressSha256']==hashlib.sha256(progress.read_bytes()).hexdigest(), 'Saved route is stale'
assert os.environ.get('ALLOW_FROZEN_OWN')==net
clearable=set(filter(None,os.environ.get('CLEAR_ROUTABLE_PLANES','').split(',')))
segments=[(v['layer'],v['pts']) for v in q['segments']]
for ly,pts in segments:
 free,_=constraints(net,ly,width)
 assert free.buffer(1e-9).covers(LineString(pts)), 'Saved segment no longer satisfies exact routing constraints'
new_points=[]
emitter=(R/'route-with-extra-vias.py').read_text().split('for x,y in new_points:\n',1)[1]
emitter='for x,y in new_points:\n'+emitter
# The emitter verifies frozen-metal overlap and cuts only declared unlocked planes.
exec(compile(emitter,str(R/'route-with-extra-vias.py'),'exec'))
checkpoint('applied saved zero-new-drill route '+net+'; all checks required')
