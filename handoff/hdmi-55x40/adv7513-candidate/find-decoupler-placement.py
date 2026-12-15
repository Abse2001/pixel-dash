#!/usr/bin/env python3
"""Find short TCA bypass loops against actual surface copper, drills and DDR projection."""
import argparse,json,sys,math
from pathlib import Path
from shapely.geometry import Point,box
from shapely.ops import unary_union
from shapely import STRtree
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('output',type=Path);a=p.parse_args();here=Path(__file__).resolve().parent;source=(here/'audit-native-floorplan.py').read_text().split('tree=STRtree')[0];saved=sys.argv;sys.argv=['extract',str(a.directory)];ns={'__name__':'extract'};exec(compile(source,'audit-native-floorplan.py','exec'),ns);sys.argv=saved;geoms,meta,r=ns['geom'],ns['meta'],ns['r'];tree=STRtree(geoms);vias=[q for q in r if q['type']=='pcb_via'];ddr=unary_union([g for g,m in zip(geoms,meta) if m['net'].startswith('DDR_') and m['type'] in ['pcb_trace','pcb_via']]).buffer(.5);ground=[q for q in vias if q['net_name']=='GND'];results={}
for ref,xrange,yrange,powerpin in [('C_I2C_A',range(192,231),range(-140,-119),1),('C_I2C_B',range(130,169),range(-140,-117),8)]:
 c=next(q for q in r if q['type']=='pcb_component' and ns['pc'][q['pcb_component_id']]==ref);pads=[q for q in r if q['type']=='pcb_smtpad' and q['pcb_component_id']==c['pcb_component_id']];target=next(q for q in r if q['type']=='pcb_smtpad' and q.get('pcb_component_id')=='pcb_component_174' and ns['ports'][ns['pp'][q['pcb_port_id']]['source_port_id']]['pin_number']==powerpin);possible=[]
 for xi in xrange:
  for yi in yrange:
   cx,cy=xi/10,yi/10;env=box(cx-max(c['width'],.55 if ref.endswith('A') else 1.05)/2,cy-max(c['height'],1.05 if ref.endswith('A') else .55)/2,cx+max(c['width'],.55 if ref.endswith('A') else 1.05)/2,cy+max(c['height'],1.05 if ref.endswith('A') else .55)/2)
   if any(q['type']=='pcb_component' and q['layer']=='bottom' and env.distance(box(q['center']['x']-q['width']/2,q['center']['y']-max(q['height'],5. if q['pcb_component_id']=='pcb_component_174' else q['height'])/2,q['center']['x']+q['width']/2,q['center']['y']+max(q['height'],5. if q['pcb_component_id']=='pcb_component_174' else q['height'])/2))<.15 for q in r):continue
   hits=[];drillhits=[];position={}
   for pad in pads:
    po=ns['ports'][ns['pp'][pad['pcb_port_id']]['source_port_id']];net=next(iter(ns['labels'][po['subcircuit_connectivity_map_key']]));x,y=cx-(pad['x']-c['center']['x']),cy+pad['y']-c['center']['y'];position[po['pin_number']]=(x,y);g=box(x-pad['width']/2,y-pad['height']/2,x+pad['width']/2,y+pad['height']/2)
    if g.intersects(ddr):hits.append('DDRguard')
    for j in tree.query(g.buffer(.35)):
     m=meta[j]
     if m['layer']!='bottom' or m['net']==net or m['type']=='pcb_copper_pour':continue
     if g.distance(geoms[j])<(.15 if m['type']=='pcb_smtpad' else .1)-1e-9:hits.append(m['ref'])
    # All drill-to-pad gaps are screened, including same-net via-in-pad risk.
    for v in vias:
     if g.distance(Point(v['x'],v['y']).buffer(v['hole_diameter']/2))<.2-1e-9:drillhits.append(v['pcb_via_id'])
   if hits or drillhits:continue
   powerdist=math.dist(position[1],(target['x'],target['y']));gv=min(ground,key=lambda q:math.dist(position[2],(q['x'],q['y'])));gd=math.dist(position[2],(gv['x'],gv['y']));possible.append(dict(center=[cx,cy],straightPowerDistanceMm=powerdist,nearestGroundVia=[gv['x'],gv['y']],straightGroundDistanceMm=gd,loopDistanceScoreMm=powerdist+gd,foreignNonPourFindings=0,allDrillToPadFindings=0))
 possible.sort(key=lambda q:q['loopDistanceScoreMm']);results[ref]=possible[:10]
a.output.write_text(json.dumps(dict(scope='Actual copper/drill/DDR and conservative package/land envelope screen; route length and full-board checks still required',candidates=results,manufacturingHold=True),indent=2)+'\n');print(json.dumps({k:v[:2] for k,v in results.items()},indent=2))
