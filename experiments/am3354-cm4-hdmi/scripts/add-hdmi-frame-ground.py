"""Add real GND copper pours only in the new HDMI frame and0.75mm join band.
Every preexisting object/pour is retained. Original reference regions excluded.
Full native/physical/SI checks mandatory; no thermal/impedance sign-off implied.
"""
from pathlib import Path
import json,shutil,hashlib
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
D=Path('/workspace/cm4-hdmi-preserved');B=D/'models/hdmi-full65-unrouted';M=D/'models/hdmi-frame-ground';T=Path('/tmp/cm4-hdmi-preserved-models/hdmi-frame-ground');T.mkdir(parents=True,exist_ok=True);assert not M.exists();M.symlink_to(T,target_is_directory=True);(M/'dist').mkdir(exist_ok=True);ns={'__file__':str(B/'check-locked-routing-feasibility.py')};exec(compile(Path(ns['__file__']).read_text().split('results=[];nets=')[0],ns['__file__'],'exec'),ns);raw=(B/'dist/module.circuit.json').read_bytes();cj=json.loads(raw);old=list(cj);board=next(q for q in cj if q['type']=='pcb_board');outline=Polygon([(p['x']-50.2,p['y']+17) for p in board['outline']]);area=outline.buffer(-.25).intersection(box(-68.03,36.25,-28.25,49.75));pours=json.loads((B/'pours.json').read_text());added=[]
for l in ns['layers']:
 regions=unary_union([box(*ns['lock'])]+[Polygon([(v['x'],v['y']) for v in w['polygon']]) for w in ns['secondary']['windows'] if w['layer']==l]);foreign=unary_union([g for (ly,n),g in ns['metal'].items() if ly==l and n!='GND']);holes=unary_union([Point(v['x'],v['y']).buffer(v['hole']/2+.2001,quad_segs=64) for v in ns['vias'] if v['net']!='GND']);g=area.difference(regions).difference(foreign.buffer(.101,quad_segs=64)).difference(holes)
 for i,a in enumerate(g.geoms if hasattr(g,'geoms') else [g]):
  if a.geom_type!='Polygon' or a.area<.05:continue
  p=dict(layer=l,net='GND',outer=[dict(x=x,y=y) for x,y in list(a.exterior.coords)[:-1]],holes=[[dict(x=x,y=y) for x,y in list(r.coords)[:-1]] for r in a.interiors]);pours.append(p)
  ring=lambda pts:dict(vertices=[dict(x=p['x']+50.2,y=p['y']-17) for p in pts]);pid='NEW_HDMI_FRAME_GND_'+l+'_'+str(i);cj.append(dict(type='pcb_copper_pour',pcb_copper_pour_id=pid,layer=l,net_name='GND',brep_shape=dict(outer_ring=ring(p['outer']),inner_rings=[ring(h) for h in p['holes']])));added.append(dict(id=pid,layer=l,areaMm2=a.area))
assert cj[:len(old)]==old
for n in ['check-rendered-connectivity.py','check-locked-routing-feasibility.py','check-rail-drop.py','plan.json','routes.json','clock-bridge-integration.json','full65-integration.json']:shutil.copy2(B/n,M/n)
for n in ['cm4','ddr','frozen-inputs']:shutil.copytree(B/n,M/n,dirs_exist_ok=True)
(M/'pours.json').write_text(json.dumps(pours));(M/'dist/module.circuit.json').write_text(json.dumps(cj));(M/'ground-integration.json').write_text(json.dumps(dict(status='RealaddedGNDplanes, alloldCu preserved; native/physical/reference/current/SI gatespending',base=str(B),baseCircuitSha256=hashlib.sha256(raw).hexdigest(),addedPours=added,addedHoles=0,regionWorldMm=[-68.03,36.25,-28.25,49.75],note='Originalprotectedregions excluded; onlynewframeplusjoinband, .10foreignCu and .20holewall margins. Floatingislands must be removed or joined after nativecheck.'),indent=2));print('Added',len(added),'realGNDpourpolygons; no existingobject modified, no newholes',flush=True)
