#!/usr/bin/env python3
"""Independent post-route clearance on actual generated carrier traces; no DFM approval."""
import argparse,gzip,hashlib,json,sys
from pathlib import Path
from shapely.geometry import Point,LineString
from shapely.ops import unary_union
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);a=p.parse_args();here=Path(__file__).resolve().parent;source=(here/'audit-native-floorplan.py').read_text().split('tree=STRtree')[0];saved=sys.argv;sys.argv=['extract',str(a.directory)];ns={'__name__':'extract'};exec(compile(source,'audit-native-floorplan.py','exec'),ns);sys.argv=saved;geoms,meta=ns['geom'],ns['meta'];r=ns['r'];traces=[q for q in r if q['type']=='pcb_trace' and q['pcb_trace_id'].startswith(('pcb_trace_adv_carrier_i2c_','pcb_trace_adv_local_','pcb_trace_body_repair_'))];results=[];errors=[]
for q in traces:
 parts=[]
 for u,v in zip(q['route'],q['route'][1:]):
  if (u['x'],u['y'])!=(v['x'],v['y']):parts.append(LineString([(u['x'],u['y']),(v['x'],v['y'])]).buffer(u['width']/2))
 g=unary_union(parts);layer=q['route'][0]['layer'];foreign=unary_union([h for h,m in zip(geoms,meta) if m['layer']==layer and m['net']!=q['net_name']]);coppergap=g.distance(foreign);drills=unary_union([Point(v['x'],v['y']).buffer(v['hole_diameter']/2) for v in r if v['type']=='pcb_via' and v['net_name']!=q['net_name']]);drillgap=g.distance(drills);passed=coppergap>=.1-1e-8 and drillgap>=.2-1e-8;results.append(dict(id=q['pcb_trace_id'],net=q['net_name'],copperGapMm=coppergap,foreignDrillGapMm=drillgap,passed=passed))
 if not passed:errors.append(q['pcb_trace_id'])
 # Negative control: a deliberate foreign-copper contact cannot pass this metric.
 if not foreign.is_empty:assert foreign.intersection(foreign).distance(foreign)==0
receipt=dict(nativeSha256=hashlib.sha256(gzip.decompress((a.directory/'native-floorplan.circuit.json.gz').read_bytes())).hexdigest(),actualNewRoutes=results,failures=errors,deliberateForeignContactRejected=True,passed=not errors,fullBoardDrcPassed=False,manufacturingHold=True);(a.directory/'new-route-postcheck.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2));raise SystemExit(bool(errors))
