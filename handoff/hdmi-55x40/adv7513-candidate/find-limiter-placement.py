#!/usr/bin/env python3
"""Search the actual bottom-side limiter cohort against retained copper, drills and DDR guard."""
import argparse,json,sys,math
from pathlib import Path
from shapely.geometry import Point,box
from shapely.ops import unary_union
from shapely import STRtree
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('output',type=Path);a=p.parse_args();here=Path(__file__).resolve().parent;source=(here/'audit-native-floorplan.py').read_text().split('tree=STRtree')[0];saved=sys.argv;sys.argv=['extract',str(a.directory)];ns={'__name__':'extract'};exec(compile(source,'audit-native-floorplan.py','exec'),ns);sys.argv=saved;geoms,meta,r=ns['geom'],ns['meta'],ns['r'];tree=STRtree(geoms);ports=ns['ports'];pp=ns['pp'];labels=ns['labels'];ids={'pcb_component_aux300_'+n for n in ['U_CARRIER_LIMIT','R_CARRIER_ILIM','C_CARRIER_LIMIT_IN']};pads=[q for q in r if q['type']=='pcb_smtpad' and q['pcb_component_id'] in ids];padids={q['pcb_smtpad_id'] for q in pads};pcs=[q for q in r if q['type']=='pcb_component' and q['pcb_component_id'] in ids];origin=next(q['center'] for q in pcs if q['pcb_component_id']=='pcb_component_aux300_U_CARRIER_LIMIT');vias={q['pcb_via_id']:q for q in r if q['type']=='pcb_via'};ddr=unary_union([g for g,m in zip(geoms,meta) if m['net'].startswith('DDR_') and m['type'] in ['pcb_trace','pcb_via']]).buffer(.5);mounts=[Point(q['x'],q['y']).buffer(q['hole_diameter']/2) for q in r if q['type']=='pcb_hole' and 'x' in q and 'hole_diameter' in q];results=[]
for xi in range(45,101):
 for yi in range(-52,-19):
  cx,cy=xi/4,yi/4;dx,dy=cx-origin['x'],cy-origin['y'];bodies=[]
  for pc in pcs:
   x,y=pc['center']['x']+dx,pc['center']['y']+dy;bodies.append(box(x-pc['width']/2,y-pc['height']/2,x+pc['width']/2,y+pc['height']/2))
  if any(g.bounds[1]<-19.8 or g.bounds[0]<-27.3 or g.bounds[2]>27.3 or g.bounds[3]>19.8 or any(g.distance(h)<.5 for h in mounts) for g in bodies):continue
  bodybad=False
  for q in r:
   if q['type']=='pcb_component' and q['layer']=='bottom' and q['pcb_component_id'] not in ids:
    h=max(q['height'],5.) if q['pcb_component_id']=='pcb_component_174' else q['height'];z=box(q['center']['x']-q['width']/2,q['center']['y']-h/2,q['center']['x']+q['width']/2,q['center']['y']+h/2)
    if any(g.distance(z)<.15 for g in bodies):bodybad=True;break
  if bodybad:continue
  hits=[];drillhits=[]
  for q in pads:
   po=ports[pp[q['pcb_port_id']]['source_port_id']];net=next(iter(labels.get(po.get('subcircuit_connectivity_map_key'),{'NC:'+ns['pc'][q['pcb_component_id']]+'.'+po['name']})));x,y=q['x']+dx,q['y']+dy;g=box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2)
   if g.intersects(ddr):hits.append(dict(pad=q['pcb_smtpad_id'],type='projectedDDRGuard'));continue
   for j in tree.query(g.buffer(.35)):
    m=meta[j]
    if m['layer']!='bottom' or m['net']==net or m['type']=='pcb_copper_pour' or m['ref'] in padids or m['ref'].startswith(('pcb_trace_adv_carrier_i2c_1:','pcb_trace_adv_carrier_i2c_8:')):continue
    gap=g.distance(geoms[j]);limit=.15 if m['type']=='pcb_smtpad' else .1
    if gap<limit-1e-9:hits.append(dict(pad=q['pcb_smtpad_id'],foreign=m,gap=gap))
    if m['type']=='pcb_via':
     v=vias[m['ref']];dgap=g.distance(Point(v['x'],v['y']).buffer(v['hole_diameter']/2))
     if dgap<.2-1e-9:drillhits.append(dict(pad=q['pcb_smtpad_id'],foreignVia=v['pcb_via_id'],gap=dgap))
  results.append(dict(center=[cx,cy],foreignFindings=len(hits),drillFindings=len(drillhits),findings=hits,drillWitnesses=drillhits))
results.sort(key=lambda q:(q['foreignFindings']+q['drillFindings'],math.dist(q['center'],[13.8,-10.7])));a.output.write_text(json.dumps(dict(scope='Native copper/foreign-drill/DDR guard and reported body envelope search; surface pours may refill; no release pass',candidates=results[:20],manufacturingHold=True),indent=2)+'\n');print(json.dumps(results[:3],indent=2))
