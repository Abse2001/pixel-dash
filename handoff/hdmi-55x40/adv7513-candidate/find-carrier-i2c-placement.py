#!/usr/bin/env python3
"""Search actual bottom pad escapes; surface pours may refill, bodies require separate review."""
import argparse,json,sys,math
from pathlib import Path
from shapely.geometry import box,Point
from shapely import STRtree
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('output',type=Path);a=p.parse_args();here=Path(__file__).resolve().parent;source=(here/'audit-native-floorplan.py').read_text().split('tree=STRtree')[0];saved=sys.argv;sys.argv=['extract',str(a.directory)];ns={'__name__':'extract'};exec(compile(source,'audit-native-floorplan.py','exec'),ns);sys.argv=saved;geoms,meta,r=ns['geom'],ns['meta'],ns['r'];tree=STRtree(geoms);ports=ns['ports'];pp=ns['pp'];pads=[q for q in r if q['type']=='pcb_smtpad' and q['pcb_component_id']=='pcb_component_174'];labels=ns['labels'];results=[]
for xi in range(58,79):
 for yi in range(-66,-53):
  cx,cy=xi/4,yi/4;body=box(cx-3.475,cy-2.5,cx+3.475,cy+2.5)
  if any(q['type']=='pcb_component' and q['layer']=='bottom' and body.distance(box(q['center']['x']-q['width']/2,q['center']['y']-q['height']/2,q['center']['x']+q['width']/2,q['center']['y']+q['height']/2))<.15 for q in r):continue
  hits=[]
  for q in pads:
   po=ports[pp[q['pcb_port_id']]['source_port_id']];net=next(iter(labels[po['subcircuit_connectivity_map_key']]));x,y=cx-(q['x']-23.6),cy+q['y']+11;g=box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2)
   for j in tree.query(g.buffer(.3)):
    m=meta[j]
    if m['layer']!='bottom' or m['net']==net or m['type']=='pcb_copper_pour':continue
    if g.distance(geoms[j])<(.15 if m['type']=='pcb_smtpad' else .1)-1e-9:hits.append(dict(pin=po['name'],foreign=m,gap=g.distance(geoms[j])))
  results.append(dict(center=[cx,cy],padForeignFindings=len(hits),findings=hits))
results.sort(key=lambda q:(q['padForeignFindings'],math.dist(q['center'],[17.5,-15.5])));a.output.write_text(json.dumps(dict(scope='Bottom-pad placement screen against actual retained copper and reported footprint envelopes; pours refill allowed, full-body/drill/DDR/route gates separate',candidates=results[:12],manufacturingHold=True),indent=2)+'\n');print(json.dumps(results[:3],indent=2))
