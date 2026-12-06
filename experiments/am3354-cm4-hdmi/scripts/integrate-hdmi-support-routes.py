"""Stage solver candidate support traces; clear only added frame GND.
No original Cu touched; incomplete local experiment, no fabrication acceptance.
"""
from pathlib import Path
import json,shutil,hashlib
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
D=Path('/workspace/cm4-hdmi-preserved');B=D/'models/hdmi-support-unrouted-v2';M=D/'models/hdmi-support-partial-routes-v2';T=Path('/tmp/cm4-hdmi-preserved-models/hdmi-support-partial-routes-v2');assert not M.exists();T.mkdir(parents=True,exist_ok=True);M.symlink_to(T,target_is_directory=True);(M/'dist').mkdir(exist_ok=True)
ts=json.loads((D/'hdmi-support-routes-v2/accepted.json').read_text());assert len(ts)==16;cj=json.loads((B/'dist/module.circuit.json').read_text());cut=unary_union([LineString([(p['x'],p['y']) for p in t['route']]).buffer(t['route'][0]['width']/2+.1001,quad_segs=32) for t in ts]);out=[]
for q in cj:
 if q['type']!='pcb_copper_pour' or q['layer']!='top' or not q['pcb_copper_pour_id'].startswith('NEW_HDMI_FRAME_GND_'):out.append(q);continue
 b=q['brep_shape'];g=Polygon([(p['x']-50.2,p['y']+17) for p in b['outer_ring']['vertices']], [[(p['x']-50.2,p['y']+17) for p in h['vertices']] for h in b.get('inner_rings',[])]).difference(cut)
 for i,a in enumerate(g.geoms if hasattr(g,'geoms') else [g]):
  if a.geom_type!='Polygon' or a.area<1e-9:continue
  ring=lambda ps:dict(vertices=[dict(x=x+50.2,y=y-17) for x,y in ps]);out.append(dict(type='pcb_copper_pour',pcb_copper_pour_id=q['pcb_copper_pour_id']+'_ROUTE_'+str(i),layer='top',net_name='GND',brep_shape=dict(outer_ring=ring(list(a.exterior.coords)[:-1]),inner_rings=[ring(list(h.coords)[:-1]) for h in a.interiors])))
for t in ts:out.append(dict(type='pcb_trace',pcb_trace_id=t['pcb_trace_id'],net_name=t['source_trace_id'],route=[dict(p,x=p['x']+50.2,y=p['y']-17) for p in t['route']]))
pours=[]
for q in out:
 if q['type']!='pcb_copper_pour':continue
 b=q['brep_shape'];pours.append(dict(layer=q['layer'],net=q['net_name'],outer=[dict(x=p['x']-50.2,y=p['y']+17) for p in b['outer_ring']['vertices']],holes=[[dict(x=p['x']-50.2,y=p['y']+17) for p in h['vertices']] for h in b.get('inner_rings',[])]))
for n in ['check-rendered-connectivity.py','check-locked-routing-feasibility.py','check-rail-drop.py','plan.json','routes.json','clock-bridge-integration.json','full65-integration.json','support-placement.json']:shutil.copy2(B/n,M/n)
for n in ['cm4','ddr','frozen-inputs']:shutil.copytree(B/n,M/n,dirs_exist_ok=True)
(M/'pours.json').write_text(json.dumps(pours));(M/'dist/module.circuit.json').write_text(json.dumps(out));(M/'support-routing-integration.json').write_text(json.dumps(dict(base=str(B),addedTraces=len(ts),newVias=0,mutableCopper='Only newly added HDMI frame GND cleared',status='INCOMPLETE_LOCAL_CANDIDATE; physical/native/DC/SI/software/mechanics not qualified'),indent=2));print('Integrated16newtrace candidates; no original Cu edits',flush=True)
