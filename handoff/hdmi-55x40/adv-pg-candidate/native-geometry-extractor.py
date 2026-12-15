#!/usr/bin/env python3
"""Audit actual new native pads against retained copper; fail closed, no routing/DFM approval."""
import argparse,collections,gzip,hashlib,json,pathlib
from shapely.geometry import Point,Polygon,LineString,box
from shapely.affinity import rotate
from shapely import STRtree
p=argparse.ArgumentParser();p.add_argument('directory',type=pathlib.Path);a=p.parse_args();d=a.directory;r=json.loads(gzip.decompress((d/'native-floorplan.circuit.json.gz').read_bytes()));placed=json.loads((d/'placed-pads.json').read_bytes());labels=collections.defaultdict(set);ports={x['source_port_id']:x for x in r if x['type']=='source_port'};pp={x['pcb_port_id']:x for x in r if x['type']=='pcb_port'};sc={x['source_component_id']:x['name'] for x in r if x['type']=='source_component'};pc={x['pcb_component_id']:sc[x['source_component_id']] for x in r if x['type']=='pcb_component'}
for x in r:
 if x['type']=='source_net':labels[x.get('subcircuit_connectivity_map_key')].add(x['name'])
 if x['type']=='pcb_trace' and x.get('subcircuit_connectivity_map_key'):labels[x['subcircuit_connectivity_map_key']].add(x['net_name'])
amb={k:sorted(v) for k,v in labels.items() if len(v)>1};assert not amb,amb
geom=[];meta=[]
def add(layer,net,g,typ,ref):
 assert g.is_valid,(typ,ref)
 if not g.is_empty:geom.append(g);meta.append(dict(layer=layer,net=net,type=typ,ref=ref))
for x in r:
 t=x['type']
 if t=='pcb_smtpad':
  po=ports[pp[x['pcb_port_id']]['source_port_id']] if x.get('pcb_port_id') in pp else dict(name='/'.join(x.get('port_hints',[])));net=next(iter(labels.get(po.get('subcircuit_connectivity_map_key'),{f'NC:{pc[x["pcb_component_id"]]}.{po["name"]}'})));cx,cy=x['x'],x['y'];g=Point(cx,cy).buffer(x['radius'],quad_segs=32) if x['shape']=='circle' else rotate(box(cx-x['width']/2,cy-x['height']/2,cx+x['width']/2,cy+x['height']/2),x.get('ccw_rotation',0),origin=(cx,cy));add(x['layer'],net,g,t,x['pcb_smtpad_id'])
 elif t=='pcb_trace':
  for i,(u,v) in enumerate(zip(x['route'],x['route'][1:])):
   if u['route_type']==v['route_type']=='wire' and u['layer']==v['layer'] and (u['x'],u['y'])!=(v['x'],v['y']):add(u['layer'],x['net_name'],LineString([(u['x'],u['y']),(v['x'],v['y'])]).buffer(u['width']/2,quad_segs=16),t,x['pcb_trace_id']+':'+str(i))
 elif t=='pcb_copper_pour':
  q=x['brep_shape'];g=Polygon([(v['x'],v['y']) for v in q['outer_ring']['vertices']], [[(v['x'],v['y']) for v in h['vertices']] for h in q['inner_rings']]);add(x['layer'],x['net_name'],g,t,x['pcb_copper_pour_id'])
 elif t=='pcb_via':
  for layer in x['layers']:add(layer,x['net_name'],Point(x['x'],x['y']).buffer(x['outer_diameter']/2,quad_segs=32),t,x['pcb_via_id'])
