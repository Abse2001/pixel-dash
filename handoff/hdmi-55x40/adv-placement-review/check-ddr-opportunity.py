import json,gzip,hashlib,math
from pathlib import Path
from shapely.geometry import Point,LineString,box
from shapely.affinity import translate
raw=gzip.decompress(Path('/workspace/hdmi-adv-aux300-clean-semantic-v1/native-floorplan.circuit.json.gz').read_bytes());c=json.loads(raw);sc={q['source_component_id']:q['name'] for q in c if q['type']=='source_component'};pc=next(q for q in c if q['type']=='pcb_component' and sc[q['source_component_id']]=='U_HDMI_ADV');pid=pc['pcb_component_id'];pads=[box(q['x']-q['width']/2,q['y']-q['height']/2,q['x']+q['width']/2,q['y']+q['height']/2) for q in c if q['type']=='pcb_smtpad' and q['pcb_component_id']==pid];pads=[translate(p,-13-pc['center']['x'],-13-pc['center']['y']) for p in pads];rows=[]
for q in c:
 if q['type']=='pcb_trace' and q['net_name'].startswith('DDR_'):
  for i,(a,b) in enumerate(zip(q['route'],q['route'][1:])):
   if a['route_type']==b['route_type']=='wire' and a['layer']==b['layer'] and (a['x'],a['y'])!=(b['x'],b['y']):rows.append((q['pcb_trace_id']+':'+str(i),a['layer'],q['net_name'],LineString([(a['x'],a['y']),(b['x'],b['y'])]),a['width']/2))
 if q['type']=='pcb_via' and q['net_name'].startswith('DDR_'):
  for layer in q['layers']:rows.append((q['pcb_via_id'],layer,q['net_name'],Point(q['x'],q['y']),q['outer_diameter']/2))
minimum=None;projected=None;find=[]
for j,p in enumerate(pads):
 for identity,layer,net,core,radius in rows:
  distance=p.distance(core)-radius;row=dict(padIndex=j,fixedObject=identity,layer=layer,net=net,distanceMm=distance)
  if projected is None or distance<projected['distanceMm']:projected=row
  if layer=='top':
   if minimum is None or distance<minimum['distanceMm']:minimum=row
   if distance<.2-1e-9:find.append(row)
r=dict(nativeSha256=hashlib.sha256(raw).hexdigest(),scriptSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),advCenterMm=[-13,-13],advPads=len(pads),ddrSignalTraceAndViaPrimitives=len(rows),minimumSameLayerDdrGap=minimum,minimumAnyLayerProjectedDdrGap=projected,sameLayerBelowPoint2Mm=find,passedSameLayerSignalScreen=not find,scope='Exploratory analytic distance to actual native DDR signal segment/via primitives; not plane/return-path or global-route qualification. No native fields changed.',manufacturingApproval=False);Path('/workspace/hdmi-adv-placement-review/ddr-opportunity.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
