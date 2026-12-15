#!/usr/bin/env python3
"""Add only independently copper/drill-clear short ground connections to existing vias."""
import argparse,gzip,hashlib,importlib.util,json,pathlib,runpy,sys
from shapely.geometry import LineString,Point,box
p=argparse.ArgumentParser();p.add_argument('directory',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--base-native',type=pathlib.Path,default=pathlib.Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json'));a=p.parse_args();here=pathlib.Path(__file__).resolve().parent
saved=sys.argv;sys.argv=[str(here/'audit-native-floorplan.py'),str(a.directory)];s=runpy.run_path(str(here/'audit-native-floorplan.py'));sys.argv=saved
r=s['r'];base=gzip.decompress((a.directory/'native-floorplan.circuit.json.gz').read_bytes());blocked={x['newPad'] for x in s['findings']};vias=[x for x in r if x['type']=='pcb_via' and x['net_name']=='GND'];drills=[x for x in r if x['type']=='pcb_via'];tree=s['tree'];geom=s['geom'];meta=s['meta'];added=[];rejected=[];key=next(x['subcircuit_connectivity_map_key'] for x in r if x['type']=='source_trace' and x['source_trace_id']=='source_trace_adv_GND')
for pad in s['placed']:
 ref=pad['ref']+'.'+pad['pin']
 if pad['net']!='GND' or ref in blocked:continue
 start=(pad['x'],pad['y'])
 for v in sorted(vias,key=lambda x:(x['x']-start[0])**2+(x['y']-start[1])**2):
  end=(v['x'],v['y']);length=Point(start).distance(Point(end))
  if length>2:break
  if length<1e-6:continue
  path=LineString([start,end]);g=path.buffer(.075,quad_segs=16)
  if not box(-27.3,-19.8,27.3,19.8).covers(g):continue
  conflict=False
  for j in tree.query(g.buffer(.15)):
   m=meta[j]
   if m['layer']==pad['layer'] and m['net']!='GND' and g.distance(geom[j])<.1-1e-9:conflict=True;break
  if not conflict:
   for hole in drills:
    if hole['net_name']!='GND' and g.distance(Point(hole['x'],hole['y']))-hole['hole_diameter']/2<.2-1e-9:conflict=True;break
  if conflict:continue
  trace=dict(type='pcb_trace',pcb_trace_id='pcb_trace_adv_return_'+pad['ref']+'_'+pad['pin'],net_name='GND',source_trace_id='source_trace_adv_GND',subcircuit_id='subcircuit_source_group_1',subcircuit_connectivity_map_key=key,route=[dict(route_type='wire',x=x,y=y,width=.15,layer=pad['layer']) for x,y in [start,end]])
  r.append(trace);added.append(dict(fromPad=ref,toVia=v['pcb_via_id'],layer=pad['layer'],lengthMm=length,traceId=trace['pcb_trace_id']));break
 else:rejected.append(ref)
a.output.mkdir(exist_ok=False,parents=True);raw=json.dumps(r,separators=(',',':')).encode();(a.output/'native-routed-ground.circuit.json.gz').write_bytes(gzip.compress(raw,mtime=0));spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d);original=a.base_native.read_bytes();patch=d.create(original,raw);assert d.restore(original,patch)==raw;(a.output/'native-routed-ground.delta.json.gz').write_bytes(gzip.compress(d.encode(patch),mtime=0));report=dict(scope='Bounded local GND pads-to-existing-vias copper connections only; all signal routing and global connectivity remain open',inputCandidateSha256=hashlib.sha256(base).hexdigest(),candidateSha256=hashlib.sha256(raw).hexdigest(),addedConnections=added,addedConnectionCount=len(added),trackWidthMm=.15,foreignCopperGapMm=.1,foreignDrillGapMm=.2,newDrills=0,allRemainingNativeConflictsResolved=False,fullBoardConnectivityPassed=False,manufacturingHold=True);(a.output/'ground-routing-receipt.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
