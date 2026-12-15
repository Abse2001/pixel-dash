#!/usr/bin/env python3
"""Bind reviewed PW14 body axes to an exact native; not a full footprint/CPL approval."""
import argparse,gzip,hashlib,json,math
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('out',type=Path);p.add_argument('--expected-sha256',required=True);a=p.parse_args()
b=a.native.read_bytes();b=gzip.decompress(b) if a.native.suffix=='.gz' else b
assert hashlib.sha256(b).hexdigest()==a.expected_sha256,'Native hash mismatch'
n=json.loads(b);src=next(q for q in n if q['type']=='source_component' and q.get('name')=='U_CARRIER_LEVEL');assert src['manufacturer_part_number']=='TXU0104PWR'
comp=next(q for q in n if q['type']=='pcb_component' and q['source_component_id']==src['source_component_id']);ports={q['source_port_id']:q for q in n if q['type']=='source_port' and q['source_component_id']==src['source_component_id']};xy={ports[q['source_port_id']]['pin_number']:(q['x'],q['y']) for q in n if q['type']=='pcb_port' and q.get('source_port_id') in ports};assert set(xy)==set(range(1,15))
# Local TOP reference has pin1 on upper left; BOTTOM reflection and rotation are explicit.
def local(pin):
 x,y=xy[pin];x-=comp['center']['x'];y-=comp['center']['y'];t=math.radians(-comp.get('rotation',0));u=x*math.cos(t)-y*math.sin(t);v=x*math.sin(t)+y*math.cos(t)
 return (-u if comp['layer']=='bottom' else u),v
for i in range(1,8):
 for pin,want in [(i,(-2.9,1.95-(i-1)*.65)),(15-i,(2.9,1.95-(i-1)*.65))]:assert all(abs(v-w)<1e-8 for v,w in zip(local(pin),want)),('Unexpected native orientation/land centers',pin)
r=dict(nativeSha256=a.expected_sha256,sourceComponentId=src['source_component_id'],sourceCanonicalSha256=hashlib.sha256(json.dumps(src,sort_keys=True,separators=(',',':')).encode()).hexdigest(),part=src['manufacturer_part_number'],nativeLayer=comp['layer'],nativeRotation=comp['rotation'],physicalPorts=14,pin1To7AxisCanonical=[0,1],rowPitchMm=.65,opposingLandCenterSpanMm=5.8,reviewedBodyMaxXYmm=[5.0,5.4],heightMaxMm=1.2,nativeAxesMatchReviewedBody=True,fullLandMaskPasteOrCplQualified=False,manufacturingApproval=False);a.out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
