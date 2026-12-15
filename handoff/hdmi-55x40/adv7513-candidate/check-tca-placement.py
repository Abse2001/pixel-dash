#!/usr/bin/env python3
"""Actual TCA DGK placement: all drills, projected DDR, body/edge/NPTH and foreign pad witnesses."""
import argparse,gzip,hashlib,json,sys
from pathlib import Path
from shapely.geometry import Point,LineString,box
from shapely.affinity import rotate
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);a=p.parse_args();r=json.loads(gzip.decompress((a.directory/'native-floorplan.circuit.json.gz').read_bytes()));sc={q['source_component_id']:q['name'] for q in r if q['type']=='source_component'};pc={q['pcb_component_id']:q for q in r if q['type']=='pcb_component'};c=next(q for q in pc.values() if sc[q['source_component_id']]=='U_CARRIER_I2C');cid=c['pcb_component_id'];assert c['layer']=='bottom';x,y=c['center']['x'],c['center']['y'];body=box(x-1.8,y-1.7,x+1.8,y+1.7);pads=[q for q in r if q['type']=='pcb_smtpad' and q['pcb_component_id']==cid];find=[];mins=dict(drillToPad=100.,foreignPad=100.,projectedDdr=100.,bodyToNativeBody=100.,bodyToHoleCenter=100.)
def pad(q):
 x,y=q['x'],q['y'];return Point(x,y).buffer(q['radius']) if q['shape']=='circle' else rotate(box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2),q.get('ccw_rotation',0),origin=(x,y))
edge=box(-27.3,-19.8,27.3,19.8)
if not edge.covers(body):find.append(dict(kind='bodyEdge'))
for q in r:
 if q['type']=='pcb_component' and q['pcb_component_id']!=cid and q['layer']=='bottom' and not sc[q['source_component_id']].startswith('TP_'):
  cx,cy=q['center']['x'],q['center']['y'];d=body.distance(box(cx-q['width']/2,cy-q['height']/2,cx+q['width']/2,cy+q['height']/2));mins['bodyToNativeBody']=min(mins['bodyToNativeBody'],d)
  if d<.1-1e-8:find.append(dict(kind='nativeBody',ref=sc[q['source_component_id']],gapMm=d))
 if q['type']=='pcb_hole':
  d=body.distance(Point(q['x'],q['y']));mins['bodyToHoleCenter']=min(mins['bodyToHoleCenter'],d)
  if d<max(2.45,q['hole_diameter']/2+.5)-1e-8:find.append(dict(kind='proposedScrewHead',hole=q['pcb_hole_id'],distanceToCenterMm=d))
for p in pads:
 g=pad(p)
 if not edge.covers(g):find.append(dict(kind='padEdge',pad=p['pcb_smtpad_id']))
 for q in r:
  t=q['type'];d=None;kind=None;req=None
  if t in ['pcb_via','pcb_hole']:
   d=g.distance(Point(q['x'],q['y']))-q['hole_diameter']/2;kind='drillToPad';req=.2
  elif t=='pcb_smtpad' and q['pcb_component_id']!=cid and q['layer']=='bottom':d=g.distance(pad(q));kind='foreignPad';req=.15
  if kind:
   mins[kind]=min(mins[kind],d)
   if d<req-1e-8:find.append(dict(kind=kind,pad=p['pcb_smtpad_id'],foreign=q[q['type']+'_id'],gapMm=d))
  if t=='pcb_via' and q.get('net_name','').startswith('DDR_'):
   d=g.distance(Point(q['x'],q['y']))-q['outer_diameter']/2;mins['projectedDdr']=min(mins['projectedDdr'],d)
   if d<.5-1e-8:find.append(dict(kind='projectedDdrVia',id=q['pcb_via_id']))
  if t=='pcb_trace' and q['net_name'].startswith('DDR_'):
   for u,v in zip(q['route'],q['route'][1:]):
    if u['route_type']==v['route_type']=='wire' and u['layer']==v['layer'] and (u['x'],u['y'])!=(v['x'],v['y']):
     d=g.distance(LineString([(u['x'],u['y']),(v['x'],v['y'])]))-u['width']/2;mins['projectedDdr']=min(mins['projectedDdr'],d)
     if d<.5-1e-8:find.append(dict(kind='projectedDdrTrace',id=q['pcb_trace_id']))
report=dict(nativeSha256=hashlib.sha256(gzip.decompress((a.directory/'native-floorplan.circuit.json.gz').read_bytes())).hexdigest(),checkerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),tcaFlashInclusiveBodyMm=[3.6,3.4],scope=__doc__,minimumGapsMm=mins,findings=find,scopedPlacementPassed=not find,retainedBodyDimensionsAreNativeEnvelopes=True,nonDdrTracePourAndFullBoardDrcPassed=False,matedMechanicalHeightPassed=False,manufacturingHold=True);(a.directory/'tca-placement-postcheck.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(dict(scopedPlacementPassed=not find,minimumGapsMm=mins,findings=find[:8]),indent=2));raise SystemExit(bool(find))
