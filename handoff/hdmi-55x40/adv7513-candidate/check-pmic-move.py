#!/usr/bin/env python3
"""Independent checks of real PMIC increment; findings remain failures, never release approval."""
import argparse,copy,gzip,hashlib,json,math
from pathlib import Path
from shapely.geometry import box,Point,LineString
from shapely.affinity import rotate
p=argparse.ArgumentParser();p.add_argument('before',type=Path);p.add_argument('after',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
def read(p):
 b=gzip.decompress(p.read_bytes());return b,json.loads(b)
bb,b=read(a.before);ab,r=read(a.after);sc={q['source_component_id']:q['name'] for q in r if q['type']=='source_component'};pc={q['pcb_component_id']:q for q in r if q['type']=='pcb_component'};names={k:sc[q['source_component_id']] for k,q in pc.items()};bm={(q['type'],q.get(q['type']+'_id')):q for q in b};members={k for k in pc if names[k]=='U_PMIC' or names[k].startswith(('C_PMIC','L_PMIC'))};find=[]
assert len(members)==21
for q in r:
 if q['type'].startswith('source_') or q['type'] in ['pcb_via','pcb_copper_pour']:assert q==bm[(q['type'],q.get(q['type']+'_id'))]
core=next(k for k in pc if names[k]=='C_BULK_CORE1')
for q in r:
 if q.get('pcb_component_id')==core and q['type'] in ['pcb_smtpad','pcb_port']:
  old=bm[(q['type'],q[q['type']+'_id'])];assert q.get('x')==old.get('x') and q.get('y')==old.get('y') and q['layer' if 'layer' in q else 'layers']==('bottom' if 'layer' in q else ['bottom'])
def body(q):
 x,y=q['center']['x'],q['center']['y'];return box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2)
def pad(q):
 x,y=q['x'],q['y'];return Point(x,y).buffer(q['radius']) if q['shape']=='circle' else rotate(box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2),q.get('ccw_rotation',0),origin=(x,y))
selected=['C_PMIC_LDO2','C_PMIC_OUT2'];detail={}
for ref in selected:
 cid=next(k for k in pc if names[k]==ref);c=pc[cid];g=body(c);hits=[];minhole=100.
 for k,q in pc.items():
  if k==cid or q['layer']!=c['layer'] or names[k].startswith('TP_'):continue
  d=g.distance(body(q))
  if d<.1-1e-9:hits.append(dict(kind='body',ref=names[k],distanceMm=d))
 for q in r:
  if q['type']=='pcb_hole':
   d=g.distance(Point(q['x'],q['y']));minhole=min(minhole,d)
   if d<2.45-1e-9:hits.append(dict(kind='proposedScrewHeadBodyKeepout',hole=q['pcb_hole_id'],distanceToCenterMm=d,projectRadiusMm=2.45))
 for q in r:
  if q['type']=='pcb_smtpad' and q['pcb_component_id']==cid:
   pg=pad(q)
   for v in r:
    if v['type']=='pcb_via':
     d=pg.distance(Point(v['x'],v['y']))-v['hole_diameter']/2
     if d<.2-1e-9:hits.append(dict(kind='allDrillToPad',pad=q['pcb_smtpad_id'],via=v['pcb_via_id'],distanceMm=d))
 detail[ref]=dict(center=c['center'],layer=c['layer'],findings=hits,bodyAllDrillAndProposedHeadPassed=not hits,nearestHoleCenterToBodyMm=minhole);find.extend(dict(owner=ref,**x) for x in hits)
loops=[]
for q in r:
 if q['type']=='pcb_trace' and q.get('net_name') in ['PMIC_SW1','PMIC_SW2','PMIC_SW3']:
  old=bm[(q['type'],q['pcb_trace_id'])]
  def length(x):return sum(math.hypot(v['x']-u['x'],v['y']-u['y']) for u,v in zip(x['route'],x['route'][1:]) if u['route_type']==v['route_type']=='wire')
  assert abs(length(q)-length(old))<1e-10;loops.append(dict(id=q['pcb_trace_id'],net=q['net_name'],beforeLengthMm=length(old),afterLengthMm=length(q)))
assert len(loops)==3
out=dict(inputSha256=hashlib.sha256(bb).hexdigest(),candidateSha256=hashlib.sha256(ab).hexdigest(),scriptSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),allSourceViasPoursUnchanged=True,coreBulkPadPortXyPreserved=True,pmicCohortParts=21,conservedSwitchLoops=loops,localRepairs=detail,findings=find,scope='Actual two local capacitor repair bodies, every via drill-to-pad, proposed screw-head radius; other cohort placement/global copper still independently failing',fullNativeElectricalPassed=False,manufacturingHold=True);a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(candidateSha256=out['candidateSha256'],localRepairFindingCount=len(find),localRepairs={k:v['bodyAllDrillAndProposedHeadPassed'] for k,v in detail.items()}),indent=2))
