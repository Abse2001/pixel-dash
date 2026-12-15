"""Exact rendered-metal connectivity, including annular pads and trace/pour overlaps.

This is independent of the route solver's parent sets and grid. Manufacturing
artwork is checked separately by audit-gerbers.py.
"""
import os,json,hashlib
from pathlib import Path
from collections import defaultdict
import shapely
from shapely import STRtree
R=Path(__file__).resolve().parent
os.environ.pop('MOVE_ADDED_NETS',None)
source=(R/'check-locked-routing-feasibility.py').read_text()
exec(compile(source.split('results=[];nets=')[0],str(R/'check-locked-routing-feasibility.py'),'exec'))
netnames=sorted({net for _,net in metal if not net.startswith(('NC:','open:'))})
groups={net:groups_for(net) for net in netnames};shorts=[]
for ly in layers:
 entries=[(n,g) for (l,n),g in metal.items() if l==ly];tree=STRtree([g for _,g in entries])
 for i,(net,g) in enumerate(entries):
  for j in tree.query(g,predicate='intersects'):
   if j<=i:continue
   other,h=entries[j]
   if other==net:continue
   hit=g.intersection(h)
   shorts.append(dict(layer=ly,nets=[net,other],areaMm2=hit.area,bounds=hit.bounds))
components=[]
for net,gs in groups.items():
 components.append(dict(net=net,groups=[dict(pads=[t['ref'] for t in g['terminals'] if t['kind']=='pad'],vias=[dict(x=t['x'],y=t['y']) for t in g['terminals'] if t['kind']=='via'],pours=[dict(layer=ly,net=net,outer=[dict(x=x,y=y) for x,y in list(q.exterior.coords)[:-1]],holes=[[dict(x=x,y=y) for x,y in list(h.coords)[:-1]] for h in q.interiors]) for ly,geometry in g['metal'].items() for q in pieces(geometry)]) for g in gs]))
circuit=Path(os.environ.get('FEASIBILITY_CIRCUIT',str(R/'dist/module.circuit.json')))
splits={n:len(gs) for n,gs in groups.items() if len(gs)>1}
report=dict(kind='rendered copper connectivity',circuitSha256=hashlib.sha256(circuit.read_bytes()).hexdigest(),padGeometrySha256=PAD_GEOMETRY_SHA256,padPolygonScope='Native corner_radius honored; round arcs use inscribed32-segment-per-quadrant polygons. Analytic spacing and finished CAM are separate.',inputsSha256={k:hashlib.sha256((R/(k+'.json')).read_bytes()).hexdigest() for k in ['plan','routes','pours']},netCount=len(netnames),disconnectedNets=splits,shorts=shorts,components=components,pass_=not splits and not shorts)
out=Path(os.environ.get('EXACT_REPORT',str(R/'dist/exact-native-connectivity.json')));out.write_text(json.dumps(report)+'\n')
print('Exact rendered copper:',len(netnames),'nets,',len(splits),'disconnected nets,',len(shorts),'short contacts')
if splits:print('Disconnected:',splits)
if shorts:print('First shorts:',shorts[:4])
raise SystemExit(0 if report['pass_'] else 1)
