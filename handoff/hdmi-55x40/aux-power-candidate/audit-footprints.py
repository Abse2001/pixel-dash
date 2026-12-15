#!/usr/bin/env python3
"""Internal footprint-pad and placed-body guard; excludes existing board copper."""
import json,pathlib,hashlib
from shapely.geometry import box
p=pathlib.Path(__file__).parent;raw=(p/'footprint-source-fragment.json').read_bytes();n=json.loads(raw);pads=[q for q in n if q['type']=='pcb_smtpad'];bodies=[q for q in n if q['type']=='pcb_component'];issues=[];small=999
rect=lambda q:box(q['x']-q['width']/2,q['y']-q['height']/2,q['x']+q['width']/2,q['y']+q['height']/2)
for i,a in enumerate(pads):
 for b in pads[i+1:]:
  if a['layer']!=b['layer'] or a['pcb_port_id']==b['pcb_port_id']:continue
  gap=rect(a).distance(rect(b));small=min(small,gap)
  if gap<.125-1e-9:issues.append([a['pcb_smtpad_id'],b['pcb_smtpad_id'],gap])
bodyminimum=999
for i,a in enumerate(bodies):
 for b in bodies[i+1:]:
  if a['layer']!=b['layer']:continue
  ar=dict(x=a['center']['x'],y=a['center']['y'],width=a['width'],height=a['height']);br=dict(x=b['center']['x'],y=b['center']['y'],width=b['width'],height=b['height']);gap=rect(ar).distance(rect(br));bodyminimum=min(bodyminimum,gap)
  if gap<.125-1e-9:issues.append([a['pcb_component_id'],b['pcb_component_id'],gap])
r=dict(fragmentSha256=hashlib.sha256(raw).hexdigest(),internalFootprintOnly=True,fullNativePassed=False,manufacturingReady=False,componentCount=len(bodies),smtPadRectangleCount=len(pads),minimumForeignPadGapMm=small,minimumSameSideBodyGapMm=bodyminimum,failures=issues)
(p/'footprint-audit.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r));assert not issues
