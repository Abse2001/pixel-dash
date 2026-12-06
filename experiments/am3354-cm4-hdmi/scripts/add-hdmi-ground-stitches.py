"""Add standard.30/.10 GND stitches outside all SMDpads/paste.
Only newframe, originalregions/hardCu preserved, full independent gates required.
"""
from pathlib import Path
import json,shutil,hashlib,numpy as np,shapely
from shapely.geometry import Point,Polygon,box
from shapely.affinity import rotate
from shapely.ops import unary_union
D=Path('/workspace/cm4-hdmi-preserved');B=D/'models/hdmi-frame-ground';M=D/'models/hdmi-ground-stitched';T=Path('/tmp/cm4-hdmi-preserved-models/hdmi-ground-stitched');T.mkdir(parents=True,exist_ok=True);assert not M.exists();M.symlink_to(T,target_is_directory=True);(M/'dist').mkdir(exist_ok=True);ns={'__file__':str(B/'check-locked-routing-feasibility.py')};exec(compile(Path(ns['__file__']).read_text().split('results=[];nets=')[0],ns['__file__'],'exec'),ns);groups=ns['groups_for']('GND');island=next(g for g in groups if any(t['ref']=='U_HDMI.pin65' for t in g['terminals'] if t['kind']=='pad'));main=next(g for g in groups if any(t['ref']=='U1.A1' for t in g['terminals'] if t['kind']=='pad'));foreign=unary_union([g for (l,n),g in ns['metal'].items() if n!='GND']);regions=unary_union([box(*ns['lock'])]+[Polygon([(p['x'],p['y']) for p in w['polygon']]) for w in ns['secondary']['windows']]);X,Y=np.meshgrid(np.arange(-51.5,-44.49,.1),np.arange(38.8,45.81,.1));x,y=X.ravel(),Y.ravel();allowed=shapely.contains_xy(island['metal']['top'].buffer(-.151),x,y)&~shapely.contains_xy(unary_union([foreign.buffer(.251,quad_segs=64),regions.buffer(.251)]),x,y);other=unary_union([g for l,g in main['metal'].items() if l!='top']);allowed &= shapely.contains_xy(other,x,y)
for v in ns['vias']:allowed &= (x-v['x'])**2+(y-v['y'])**2 >= ((v['hole']+.1)/2+.301)**2
for q in ns['cj']:
 if q['type']!='pcb_smtpad':continue
 px,py=q['x']-50.2,q['y']+17;g=Point(px,py).buffer(q['radius'],quad_segs=32) if q['shape']=='circle' else rotate(box(px-q['width']/2,py-q['height']/2,px+q['width']/2,py+q['height']/2),q.get('ccw_rotation',0),origin=(px,py));allowed &= ~shapely.contains_xy(g.buffer(.101),x,y)
sites=[dict(x=float(x[i]),y=float(y[i])) for i in np.flatnonzero(allowed)];selected=[]
for tx,ty in [(-50.5,44.8),(-45.5,44.8),(-50.5,39.8),(-45.5,39.8)]:
 opts=sorted([p for p in sites if all((p['x']-q['x'])**2+(p['y']-q['y'])**2>=.401**2 for q in selected)],key=lambda p:(p['x']-tx)**2+(p['y']-ty)**2);assert opts,'No legalGNDstitch';selected.append(opts[0])
raw=(B/'dist/module.circuit.json').read_bytes();cj=json.loads(raw);plan=json.loads((B/'plan.json').read_text());L=ns['layers'];audit=[]
for i,p in enumerate(selected):
 name='NEW_HDMI_GND_STITCH_'+str(i);cj.append(dict(type='pcb_via',pcb_via_id=name,net_name='GND',x=p['x']+50.2,y=p['y']-17,outer_diameter=.3,hole_diameter=.1,layers=L));plan['vias'].append(dict(name=name,x=p['x'],y=p['y'],net='GND',d=.3,hole=.1));v=dict(p,route_type='via',from_layer='top',to_layer='bottom',layers=L,via_diameter=.3,via_hole_diameter=.1);audit.append(dict(type='pcb_trace',pcb_trace_id=name+'_AUDIT_ONLY',source_trace_id='GND',connection_name='GND',route=[dict(p,route_type='wire',layer='top',width=.1),v,dict(p,route_type='wire',layer='bottom',width=.1)]))
for n in ['check-rendered-connectivity.py','check-locked-routing-feasibility.py','check-rail-drop.py','routes.json','clock-bridge-integration.json','full65-integration.json','ground-integration.json']:shutil.copy2(B/n,M/n)
for n in ['cm4','ddr','frozen-inputs']:shutil.copytree(B/n,M/n,dirs_exist_ok=True)
(M/'pours.json').symlink_to((B/'pours.json').resolve());(M/'plan.json').write_text(json.dumps(plan));(M/'dist/module.circuit.json').write_text(json.dumps(cj));(D/'hdmi-ground-stitches-audit-traces.json').write_text(json.dumps(audit));(M/'ground-stitch-integration.json').write_text(json.dumps(dict(baseCircuitSha256=hashlib.sha256(raw).hexdigest(),newGndVias=selected,padDiameterMm=.3,holeDiameterMm=.1,source='ActualTopgroundisland and existingmainGNDcomponent connectivity; outsideallSMDpads and protectedregions',originalObjectsRetained=True,acceptance='Pending native,clearance,preservation and return/SI/mechanical checks'),indent=2));print('Added4GNDstitches outsidepads, candidate sites',len(sites),selected,flush=True)
