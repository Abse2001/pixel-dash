"""Shared exact-core geometry and immutable protected-region readers for held via diagnostics."""
import hashlib,importlib.util,json,math
from pathlib import Path
from shapely.geometry import Point,LineString,Polygon,box
from shapely.affinity import translate
from shapely.ops import unary_union
SHA=lambda b:hashlib.sha256(b).hexdigest()
MODULE=Path('/workspace/hdmi-baseline/source/pipeline/module')
f=MODULE/'native_pad_geometry.py';assert SHA(f.read_bytes())=='ab0420bd220a04041d5684c25c743d108a51a6606f5f919f66fe449e71c5257c';spec=importlib.util.spec_from_file_location('actual_native_pad_geometry',f);padmod=importlib.util.module_from_spec(spec);spec.loader.exec_module(padmod)
def pour(q):
 b=q['brep_shape'];return Polygon([(x['x'],x['y']) for x in b['outer_ring']['vertices']], [[(x['x'],x['y']) for x in ring['vertices']] for ring in b['inner_rings']])
def ident(q):return q.get(q['type']+'_id')
def padded(core,radius):return core if not radius else core.buffer(radius/math.cos(math.pi/256),quad_segs=64)
def model(rows):
 assert not any(q['type']=='pcb_plated_hole' for q in rows),'Unsupported plated-hole type needs explicit geometry review';sp={q['source_port_id']:q for q in rows if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in rows if q['type']=='pcb_port'};nets={q['subcircuit_connectivity_map_key']:q['name'] for q in rows if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key')};st={q['source_trace_id']:q for q in rows if q['type']=='source_trace'}
 for q in rows:
  if q['type']=='pcb_trace':
   k=q.get('subcircuit_connectivity_map_key') or st.get(q.get('source_trace_id'),{}).get('subcircuit_connectivity_map_key')
   if k:
    assert k not in nets or nets[k]==q['net_name'];nets[k]=q['net_name']
 objects=[];holes=[]
 def add(q,kind,net,layer,core,radius=0,segment=None):
  assert core.is_valid
  if not core.is_empty:objects.append(dict(id=ident(q),kind=kind,net=net,layer=layer,core=core,radius=radius,geometry=padded(core,radius),segment=segment))
 for q in rows:
  t=q['type']
  if t=='pcb_smtpad':
   po=sp.get(pp.get(q.get('pcb_port_id'),{}).get('source_port_id'),{});net=nets.get(po.get('subcircuit_connectivity_map_key'),'NC:'+str(q['pcb_smtpad_id']));g,r=padmod.smtpad_core_radius(q);add(q,'pad',net,q['layer'],g,r)
  elif t=='pcb_trace':
   for i,(u,v) in enumerate(zip(q['route'],q['route'][1:])):
    if u['route_type']==v['route_type']=='wire' and u['layer']==v['layer'] and (u['x'],u['y'])!=(v['x'],v['y']):add(q,'track',q['net_name'],u['layer'],LineString([(u['x'],u['y']),(v['x'],v['y'])]),max(u['width'],v['width'])/2,i)
  elif t=='pcb_copper_pour':add(q,'pour',q['net_name'],q['layer'],pour(q))
  elif t=='pcb_via':
   for ly in q['layers']:add(q,'via',q['net_name'],ly,Point(q['x'],q['y']),q['outer_diameter']/2)
  if t in ['pcb_via','pcb_hole']:holes.append(dict(id=ident(q),center=Point(q['x'],q['y']),radius=q['hole_diameter']/2,type=t))
 return objects,holes
PROTECTION_SHA={'source/pipeline/module/ddr/frozen-layout.json':'4e6483b82ac82cc4fe8e79bbf7c23d141e0e8b2be22051818dc8ae8d647a531a','source/pipeline/module/frozen-inputs/protected-secondary.json':'c163bd03549d01f3cade256ff759aabb896a4378f2be4d9bf9aee64dd9a50ced','source/pipeline/module/ddr/reference-revision.json':'8f42ff896f4aada03fb0ecb74118dca1444a1a4f314eb11b6d5a89c061d24e29'}
def protection(rows,planpath):
 root=MODULE.parents[2]
 for rel,h in PROTECTION_SHA.items():assert SHA((root/rel).read_bytes())==h
 p=json.loads(Path(planpath).read_bytes());e=p['edge'];cx,cy=(e['x0']+e['x1'])/2,(e['y0']+e['y1'])/2;assert (cx,cy)==(-50.2,17.)
 lock=json.loads((MODULE/'ddr/frozen-layout.json').read_bytes());sec=json.loads((MODULE/'frozen-inputs/protected-secondary.json').read_bytes());assert len(sec['windows'])==436;regions=[dict(name='DDR historical box',layer=None,geometry=translate(box(*lock['protectedBoxMm']),xoff=-cx,yoff=-cy))]
 for i,w in enumerate(sec['windows']):regions.append(dict(name='secondary:'+str(i)+':'+w['net'],layer=w['layer'],geometry=translate(Polygon([(v['x'],v['y']) for v in w['polygon']]),xoff=-cx,yoff=-cy)))
 objects,_=model(rows);ddr=unary_union([o['geometry'] for o in objects if (o['net'].startswith(('DDR_','VREF')) or o['net']=='VDDS_DDR') and o['kind']!='pour']);assert not ddr.is_empty;regions.append(dict(name='current all-layer DDR copper +.5mm',layer=None,geometry=ddr.buffer(.5)))
 return regions

def region_metrics(g,regions):
 assert not g.is_empty and g.is_valid;metrics=[]
 for w in regions:
  dist=g.distance(w['geometry']);area=g.intersection(w['geometry']).area;assert math.isfinite(dist) and math.isfinite(area);metrics.append(dict(name=w['name'],layer=w['layer'],distanceMm=dist,intersectionAreaMm2=area))
 return metrics

def assert_exterior(g,regions):
 metrics=region_metrics(g,regions);assert all(q['distanceMm']>1e-9 and q['intersectionAreaMm2']<=1e-12 for q in metrics),'Geometry touches an immutable/protected region';return metrics

def record_hash(q):return SHA(json.dumps(q,sort_keys=True,separators=(',',':')).encode())
