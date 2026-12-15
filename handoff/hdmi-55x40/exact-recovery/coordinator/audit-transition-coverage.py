#!/usr/bin/env python3
"""Check that non-planar wire/via hint capsules lie inside actual same-net via lands."""
import argparse,hashlib,json,math
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('native',type=Path);a=p.parse_args();raw=a.native.read_bytes()
sha=hashlib.sha256(raw).hexdigest()
if sha!='957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8':raise SystemExit('native digest mismatch')
c=json.loads(raw);vias=[r for r in c if r['type']=='pcb_via'];checked=nonzero=0;uncovered=[];unknown=[]
for r in c:
 if r['type']!='pcb_trace':continue
 for x,y in zip(r['route'],r['route'][1:]):
  if x.get('route_type')==y.get('route_type')=='wire' and x['layer']==y['layer']:continue
  if {x.get('route_type'),y.get('route_type')}!={'wire','via'}:unknown.append(r['pcb_trace_id']);continue
  checked+=1;wire=x if x['route_type']=='wire' else y;hint=y if y['route_type']=='via' else x
  dist=math.hypot(wire['x']-hint['x'],wire['y']-hint['y']);nonzero+=dist>1e-12
  def covered(v):
   return v['net_name']==r['net_name'] and wire['layer'] in v['layers'] and all(math.hypot(q['x']-v['x'],q['y']-v['y'])+wire['width']/2<=v['outer_diameter']/2+1e-9 for q in (wire,hint))
  if not any(covered(v) for v in vias):uncovered.append({'trace':r['pcb_trace_id'],'layer':wire['layer'],'hintDistanceMm':dist,'wire':wire,'hint':hint})
print(json.dumps({'nativeSha256':sha,'transitionPairsChecked':checked,'noncoincidentHintPairs':nonzero,'uncoveredCapsules':uncovered,'unknownTransitions':sorted(set(unknown)),'passed':not uncovered and not unknown,'scope':__doc__,'manufacturingApproval':False},indent=2));raise SystemExit(bool(uncovered or unknown))
