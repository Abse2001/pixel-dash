#!/usr/bin/env python3
import argparse,contextlib,gzip,hashlib,io,json,pathlib,runpy,sys
from shapely.geometry import LineString,Point
p=argparse.ArgumentParser();p.add_argument('directory',type=pathlib.Path);a=p.parse_args();here=pathlib.Path(__file__).resolve().parent;sys.argv=[str(here/'audit-native-floorplan.py'),str(a.directory)]
with contextlib.redirect_stdout(io.StringIO()):s=runpy.run_path(str(here/'audit-native-floorplan.py'))
r=s['r'];tree=s['tree'];geoms=s['geom'];meta=s['meta'];bad=[];checked=[]
def conflicts(g,layer):return [meta[j] for j in tree.query(g.buffer(.1)) if meta[j]['layer']==layer and meta[j]['net']!='GND' and g.distance(geoms[j])<.1-1e-9]
for t in r:
 if t['type']=='pcb_trace' and t['pcb_trace_id'].startswith('pcb_trace_adv_return_'):
  u,v=t['route'];assert u['layer']==v['layer'] and u['width']==v['width']==.15;g=LineString([(u['x'],u['y']),(v['x'],v['y'])]).buffer(.075,quad_segs=16);hits=conflicts(g,u['layer']);holes=[q['pcb_via_id'] for q in r if q['type']=='pcb_via' and q['net_name']!='GND' and g.distance(Point(q['x'],q['y']))-q['hole_diameter']/2<.2-1e-9]
  if hits or holes:bad.append(dict(trace=t['pcb_trace_id'],copper=hits,holes=holes))
  checked.append(t['pcb_trace_id'])
assert len(checked)==5 and not bad,bad
# A candidate ground route through actual B1 signal-pad copper must be rejected.
pad=next(q for q in s['placed'] if q['ref']=='U_VIDEO_ISO' and q['pin']=='B1');g=Point(pad['x'],pad['y']).buffer(.075);assert conflicts(g,'bottom')
raw=gzip.decompress((a.directory/'native-floorplan.circuit.json.gz').read_bytes());print(json.dumps(dict(candidateSha256=hashlib.sha256(raw).hexdigest(),checkedNewGroundTraces=checked,newGroundCopperAndDrillClearancePassed=True,deliberateActualSignalPadShortRejected=True,remainingNewPadForeignCopperFindings=len(s['findings']),noNewPackageInternalPadConflicts=not s['internal'],fullConnectivityPassed=False,fullDrcPassed=False,manufacturingHold=True),indent=2))
