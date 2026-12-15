import json,hashlib,math,gzip,argparse
from pathlib import Path
from shapely.geometry import box
from shapely.affinity import rotate
ap=argparse.ArgumentParser();ap.add_argument('packet',type=Path);ap.add_argument('native',type=Path);ap.add_argument('output',type=Path);args=ap.parse_args();p=args.packet;contract=json.loads((p/'contract.json').read_bytes());parts={q['ref']:q for q in contract['parts']};selection=json.loads((p/'translator-joint-pack-result.json').read_bytes());selected=selection['selected'];assert len(selected)==selection['selectedCount']==13 and not selection['all46JointPackFound'];shapes=[];min_body=1e9;min_pad=1e9
for q in selected:
 part=parts[q['ref']];x,y=q['centerMm'];angle=q['rotation'];w,h=part['bodyMaxMm'][:2];body=rotate(box(x-w/2,y-h/2,x+w/2,y+h/2),angle,origin=(x,y));pw,ph=part['landTemplate']['padDimensionsMm'];pads=[]
 for pp,local,source in zip(q['pads'],[part['landTemplate']['pin1'],part['landTemplate']['pin2']],part['pins']):
  dx,dy=local;dx=-dx if q['side']=='bottom'else dx;t=math.radians(angle);xy=[x+dx*math.cos(t)-dy*math.sin(t),y+dx*math.sin(t)+dy*math.cos(t)];assert math.dist(xy,pp['centerMm'])<1e-9 and pp['net']==source['net'] and pp['pin']==source['pin'];pads.append(rotate(box(xy[0]-pw/2,xy[1]-ph/2,xy[0]+pw/2,xy[1]+ph/2),angle,origin=xy))
 for side,other_body,other_pads in shapes:
  if side!=q['side']:continue
  gap=body.distance(other_body);min_body=min(min_body,gap);assert gap>=.1-1e-9
  for a in pads:
   for b in other_pads:gap=a.distance(b);min_pad=min(min_pad,gap);assert gap>=.15-1e-9
 shapes.append((q['side'],body,pads))
raw=gzip.decompress(args.native.read_bytes());assert hashlib.sha256(raw).hexdigest()=='e5fd693bcc4eb25474ea7d4dbd9e39af6e8c3f913732e18fb2d83b7d62ab25ce';native=json.loads(raw);sp={q['source_port_id']:q for q in native if q['type']=='source_port'};pp={q['source_port_id']:q for q in native if q['type']=='pcb_port'};over=json.loads((p/'translator-pulldown-opportunities.json').read_bytes())['placementAnchorOverrides'];assert {q['ref']for q in over}=={'R_ISO_OFF_'+str(i)for i in range(19)};canonical=lambda q:json.dumps(q,sort_keys=True,separators=(',',':')).encode()
for row in over:
 anchor=row['alternativeSignalEndpoint'];port=sp[anchor['sourcePortId']];physical=pp[anchor['sourcePortId']];assert hashlib.sha256(canonical(port)).hexdigest()==anchor['sourcePortSha256'];assert hashlib.sha256(canonical(physical)).hexdigest()==anchor['pcbPortSha256'];assert port['subcircuit_connectivity_map_key']==parts[row['ref']]['pins'][0]['netKey'];assert port['name']==anchor['pin']
report=dict(alternativeTranslatorEndpointFullRowsVerified=19,scope='Independent pairwise review of the archived13-part subset only; no complete placement/global DRC',selectedCount=13,minSameSideBodyGapMm=min_body,minSameSidePadGapMm=min_pad,properBottomTransformAndPinNetRolesVerified=True,complete46PlacementFound=False,nativeOrSourceChanged=False,manufacturingApproval=False);args.output.write_text(json.dumps(report,indent=2)+'\n');print(report)
