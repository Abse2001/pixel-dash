"""Read-only analytic geometry and source-bound native net identity helpers."""
import sys,collections,os
from pathlib import Path
from shapely.geometry import Point,LineString,Polygon
MODULE=Path(os.environ.get('HDMI_NATIVE_MODULE',str(Path(__file__).resolve().parents[3]/'source/pipeline/module')))
sys.path.insert(0,str(MODULE))
from native_pad_geometry import smtpad_core_radius,IMPLEMENTATION_SHA256
assert IMPLEMENTATION_SHA256=='ab0420bd220a04041d5684c25c743d108a51a6606f5f919f66fe449e71c5257c'
def context(rows):
 src={q['source_component_id']:q for q in rows if q['type']=='source_component'}
 sp={q['source_port_id']:q for q in rows if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in rows if q['type']=='pcb_port'}
 labels=collections.defaultdict(set);st={q['source_trace_id']:q for q in rows if q['type']=='source_trace'}
 for q in rows:
  if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key'):labels[q['subcircuit_connectivity_map_key']].add(q['name'])
  if q['type']=='pcb_trace' and q.get('source_trace_id')in st and st[q['source_trace_id']].get('subcircuit_connectivity_map_key'):labels[st[q['source_trace_id']]['subcircuit_connectivity_map_key']].add(q['net_name'])
 assert all(len(v)==1 for v in labels.values())
 def padnet(q):
  p=sp.get(pp.get(q.get('pcb_port_id'),{}).get('source_port_id'),{});v=labels.get(p.get('subcircuit_connectivity_map_key'),set())
  return next(iter(v))if v else 'UNRESOLVED:'+q['pcb_smtpad_id']
 cu=[];holes=[]
 for q in rows:
  t=q['type'];ident=q.get(t+'_id');net=q.get('net_name')
  if t=='pcb_smtpad':
   core,rad=smtpad_core_radius(q);cu.append(dict(id=ident,kind='pad',net=padnet(q),layer=q['layer'],core=core,radius=rad,row=q))
  elif t=='pcb_via':
   holes.append(dict(id=ident,net=net,core=Point(q['x'],q['y']),radius=q['hole_diameter']/2))
   for ly in q['layers']:cu.append(dict(id=ident,kind='via',net=net,layer=ly,core=Point(q['x'],q['y']),radius=q['outer_diameter']/2,row=q))
  elif t=='pcb_hole':holes.append(dict(id=ident,net=None,core=Point(q['x'],q['y']),radius=q['hole_diameter']/2))
  elif t=='pcb_trace':
   for a,b in zip(q['route'],q['route'][1:]):
    if a['route_type']==b['route_type']=='wire'and a['layer']==b['layer']and(a['x'],a['y'])!=(b['x'],b['y']):
     cu.append(dict(id=ident,kind='track',net=net,layer=a['layer'],core=LineString([(a['x'],a['y']),(b['x'],b['y'])]),radius=max(a['width'],b['width'])/2,row=q))
  elif t=='pcb_copper_pour':
   z=q['brep_shape'];g=Polygon([(v['x'],v['y'])for v in z['outer_ring']['vertices']], [[(v['x'],v['y'])for v in h['vertices']]for h in z.get('inner_rings',[])])
   assert g.is_valid;cu.append(dict(id=ident,kind='pour',net=net,layer=q['layer'],core=g,radius=0,row=q))
 return cu,holes,padnet
