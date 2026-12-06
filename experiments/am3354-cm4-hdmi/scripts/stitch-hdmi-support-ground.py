"""Join only added HDMI ground islands with legal through-stitches, no new VIP."""
from pathlib import Path
import json,shutil,hashlib,numpy as np,shapely
from shapely.geometry import Point,Polygon,box
from shapely.affinity import rotate
from shapely.ops import unary_union
D=Path('/workspace/cm4-hdmi-preserved');B=D/'models/hdmi-support-partial-routes-v2';M=D/'models/hdmi-support-ground-repaired-v2';T=Path('/tmp/cm4-hdmi-preserved-models/hdmi-support-ground-repaired-v2');assert not M.exists();T.mkdir(parents=True,exist_ok=True);M.symlink_to(T,target_is_directory=True);(M/'dist').mkdir(exist_ok=True);ns={'__file__':str(B/'check-locked-routing-feasibility.py')};exec(compile(Path(ns['__file__']).read_text().split('results=[];nets=')[0],ns['__file__'],'exec'),ns);groups=ns['groups_for']('GND');main=next(g for g in groups if any(t.get('ref')=='U1.A1' for t in g['terminals']));foreign=unary_union([g for (l,n),g in ns['metal'].items() if n!='GND']);regions=unary_union([box(*ns['lock'])]+[Polygon([(p['x'],p['y']) for p in w['polygon']]) for w in ns['secondary']['windows']]);X,Y=np.meshgrid(np.arange(-67.8,-28.4,.1),np.arange(35.1,49.7,.1));x,y=X.ravel(),Y.ravel();allowed=~shapely.contains_xy(unary_union([foreign.buffer(.251,quad_segs=64),regions.buffer(.251)]),x,y)
for v in ns['vias']:allowed &= (x-v['x'])**2+(y-v['y'])**2 >= ((v['hole']+.1)/2+.301)**2
for q in ns['cj']:
 if q['type']!='pcb_smtpad':continue
 px,py=q['x']-50.2,q['y']+17;g=Point(px,py).buffer(q['radius'],quad_segs=32) if q['shape']=='circle' else rotate(box(px-q['width']/2,py-q['height']/2,px+q['width']/2,py+q['height']/2),q.get('ccw_rotation',0),origin=(px,py));allowed &= ~shapely.contains_xy(g.buffer(.101),x,y)
mainmetal=unary_union(list(main['metal'].values())).buffer(-.151);allowed &= shapely.contains_xy(mainmetal,x,y);selected=[];unresolved=[]
for i,g in enumerate(groups):
 if g is main:continue
 own=unary_union(list(g['metal'].values())).buffer(-.151);mask=allowed & shapely.contains_xy(own,x,y)
 for p in selected:mask &= (x-p['x'])**2+(y-p['y'])**2>=.401**2
 ids=np.flatnonzero(mask)
 if not len(ids):unresolved.append(dict(group=i,pads=[t.get('ref') for t in g['terminals'] if t['kind']=='pad']));continue
 c=own.centroid;z=min(ids,key=lambda j:(x[j]-c.x)**2+(y[j]-c.y)**2);selected.append(dict(x=float(x[z]),y=float(y[z]),group=i))
cj=list(ns['cj']);plan=json.loads((B/'plan.json').read_text());audit=[];L=ns['layers']
for i,p in enumerate(selected):
 name='NEW_HDMI_SUPPORT_GND_STITCH_'+str(i);cj.append(dict(type='pcb_via',pcb_via_id=name,net_name='GND',x=p['x']+50.2,y=p['y']-17,outer_diameter=.3,hole_diameter=.1,layers=L));plan['vias'].append(dict(name=name,x=p['x'],y=p['y'],net='GND',d=.3,hole=.1));pt=dict(x=p['x'],y=p['y']);v=dict(pt,route_type='via',from_layer='top',to_layer='bottom',layers=L,via_diameter=.3,via_hole_diameter=.1);audit.append(dict(type='pcb_trace',pcb_trace_id=name+'_AUDIT_ONLY',source_trace_id='GND',connection_name='GND',route=[dict(pt,route_type='wire',layer='top',width=.1),v,dict(pt,route_type='wire',layer='bottom',width=.1)]))
for n in ['check-rendered-connectivity.py','check-locked-routing-feasibility.py','check-rail-drop.py','routes.json','clock-bridge-integration.json','full65-integration.json','support-placement.json','support-routing-integration.json']:shutil.copy2(B/n,M/n)
for n in ['cm4','ddr','frozen-inputs']:shutil.copytree(B/n,M/n,dirs_exist_ok=True)
(M/'pours.json').symlink_to((B/'pours.json').resolve());(M/'plan.json').write_text(json.dumps(plan));(M/'dist/module.circuit.json').write_text(json.dumps(cj));(D/'hdmi-support-ground-stitches-audit.json').write_text(json.dumps(audit));report=dict(base=str(B),selected=selected,unresolved=unresolved,noOriginalCuEdits=True,acceptance='Unqualified staged ground repair; all checks pending');(M/'support-ground-stitches.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
