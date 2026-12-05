from pathlib import Path
import json,gzip,hashlib
import numpy as np,scipy.sparse as sp,scipy.sparse.linalg as spl
import shapely
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
r=Path(__file__).resolve().parent;baseline=json.loads(gzip.decompress((r/'frozen-inputs/baseline-model.json.gz').read_bytes()));current=json.loads((r/'plan.json').read_text());source=(r/'hs_loop.py').read_text();P=.05;e=current['edge'];x0=e['x0'];y0=e['y0'];NX=round((e['x1']-x0)/P);NY=round((e['y1']-y0)/P);xx=x0+(np.arange(NX)+.5)*P;yy=y0+(np.arange(NY)+.5)*P;XX,YY=np.meshgrid(xx,yy)
cell=lambda v:(min(NY-1,max(0,int((v['y']-y0)/P))),min(NX-1,max(0,int((v['x']-x0)/P))))
exec(source[source.index('def squares(m):'):source.index('real, ide =')])
results={}
for label,plan,data in [('baseline',baseline['plan'],baseline['pours']),('current',current,json.loads((r/'pours.json').read_text()))]:
 results[label]={};caps=[p for p in plan['parts'] if p['name'].startswith('C_HS_CPU')]
 for ly,net in [('inner2','VDDS_DDR'),('inner1','GND')]:
  gs=[Polygon([(v['x'],v['y']) for v in q['outer']], [[(v['x'],v['y']) for v in h] for h in q['holes']]) for q in data if q['layer']==ly and q['net']==net]
  gs.extend(Point(v['x'],v['y']).buffer(v['d']/2) for v in plan['vias'] if v['net']==net)
  gs.extend(LineString([(v['x'],v['y']) for v in q['pts']]).buffer(q['w']/2) for q in plan['paths'] if q['net']==net and q['layer']==ly)
  g=unary_union(gs);shapely.prepare(g);m=shapely.contains_xy(g,XX,YY);balls=[cell(v) for v in plan['vias'] if v['net']==net and v.get('ball','').startswith('U1.')]
  def capvia(p):
   vs=[v for v in plan['vias'] if v['net']==net and np.hypot(v['x']-p['x'],v['y']-p['y'])<.8]
   return min(vs,key=lambda v:np.hypot(v['x']-p['x'],v['y']-p['y'])) if vs else None
  raw=squares(m);results[label][net]={k:None if v is None else v*4e-7*np.pi*.1e-3*1e12 for k,v in raw.items()};print(label,net,'done',flush=True)
rows=[]
for name in sorted({k for d in results.values() for z in d.values() for k in z}):
 row={'capacitor':name}
 for net in ['VDDS_DDR','GND']:
  a=results['baseline'][net].get(name);b=results['current'][net].get(name);row[net]={'baselinePh':a,'currentPh':b,'deltaPh':None if a is None or b is None else b-a}
 rows.append(row)
report={'diagnosticOnly':True,'method':'Repository hs_loop.py sheet-Laplacian method on freshly rasterized actual pours, own via annuli and own inner-layer wires; 0.1 mm pair separation; GND sheet evaluated separately. Comparative approximation, not an electromagnetic/transient qualification. Plan-owned CPU/cap via assignments retained from repository method.','pitchMm':P,'circuitSha256':hashlib.sha256((r/'dist/module.circuit.json').read_bytes()).hexdigest(),'rows':rows};(r/'dist/ddr-bypass-comparison.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(rows,indent=2))
