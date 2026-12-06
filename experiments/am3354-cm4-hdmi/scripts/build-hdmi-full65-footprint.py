"""Complete footprint geometry fixture from pinned manufacturer dimensions.
Preserve all18 existing signal-pad geometries exactly. Not integrated, routed,
procurement or assembly-qualified hardware; proposed3.8mm EPAD needs land review.
"""
from pathlib import Path
import json,hashlib,math
from shapely.geometry import box
D=Path('/workspace/cm4-hdmi-preserved');M=D/'models/main1v8-hotspot-wide-050';cj=json.loads((M/'dist/module.circuit.json').read_text());sc={q['source_component_id']:q['name'] for q in cj if q['type']=='source_component'};pc={q['pcb_component_id']:sc.get(q.get('source_component_id')) for q in cj if q['type']=='pcb_component'};sp={q['source_port_id']:q for q in cj if q['type']=='source_port'};pp={q['pcb_port_id']:sp[q['source_port_id']] for q in cj if q['type']=='pcb_port'};existing={int(pp[q['pcb_port_id']]['name'].removeprefix('pin')):q for q in cj if q['type']=='pcb_smtpad' and pc.get(q['pcb_component_id'])=='U_HDMI'};assert len(existing)==18;spec=json.loads((D/'hdmi-full-pin-requirements.json').read_text());pads=[]
for pin in range(1,66):
 if pin<=16:x,y,w,h=-43.55,38.55+(pin-1)*.5,.8,.3
 elif pin<=32:x,y,w,h=-44.25-(pin-17)*.5,46.75,.3,.8
 elif pin<=48:x,y,w,h=-52.45,46.05-(pin-33)*.5,.8,.3
 elif pin<=64:x,y,w,h=-51.75+(pin-49)*.5,37.85,.3,.8
 else:x,y,w,h=-48,42.3,3.8,3.8
 q=dict(pin=pin,name=spec['pins'][pin-1]['name'],x=x,y=y,width=w,height=h,layer='top',ccw_rotation=0,existingPhysicalPadRetained=pin in existing)
 if pin in existing:
  p=existing[pin];assert max(abs(p['x']-50.2-x),abs(p['y']+17-y),abs(p['width']-w),abs(p['height']-h))<1e-7
  q['existingPcbSmtpadId']=p['pcb_smtpad_id'];q['x'],q['y'],q['width'],q['height']=p['x']-50.2,p['y']+17,p['width'],p['height']
 pads.append(q)
rects=[box(p['x']-p['width']/2,p['y']-p['height']/2,p['x']+p['width']/2,p['y']+p['height']/2) for p in pads];minimum=min(rects[i].distance(rects[j]) for i in range(65) for j in range(i));assert minimum>=.15-1e-8
r=dict(status='Geometry fixture only; supporting netlist/placement/connection/mask/paste and manufacturing not qualified',part='IT66121FN',source='Manufacturer datasheet Figure17 page40; pinout pages5..7; all18 previously routed signal pads retained exactly',sourceCircuitSha256=hashlib.sha256((M/'dist/module.circuit.json').read_bytes()).hexdigest(),packageMaxBodyMm=9.1,packageMaxHeightMm=1.0,pinPitchMm=.5,physicalPadCount=65,retainedPadCount=18,addedPadCount=47,proposedEpadLandMm=[3.8,3.8],epadPackageMinNomMaxMm=[3.58,3.78,3.98],minimumPadToPadGapMm=minimum,pads=pads,notYetValidated=['Exact manufacturer/IPC land review, paste/windowing and soldermask','All47new pads vs existing routes/vias and real ground-return design','Actual supporting circuitry and dynamic IO load/bootstraps','Carrier3D and assembly process'])
(D/'hdmi-full65-footprint-candidate.json').write_text(json.dumps(r,indent=2));print('Full65pad fixture:18retained exact,47missing added; minimumpad gap',minimum,'mm. No active board changes.')
