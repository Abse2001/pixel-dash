#!/usr/bin/env python3
"""Explicit rounded DGK coupon alternative; no board/source-network adoption."""
import pathlib,json,hashlib,math,argparse,copy
p=argparse.ArgumentParser();p.add_argument('reference',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True);raw=a.reference.read_bytes();assert hashlib.sha256(raw).hexdigest()=='57d8de4249f1f0a9efe47acd8cc40b60529473e99a7eef43b6af6623166e64ca';before=json.loads(raw);r=copy.deepcopy(before);changed=[]
for q in r:
 if q['type']=='pcb_smtpad':
  assert q['shape']=='rect' and q['width']==1.4 and q['height']==.45 and q['soldermask_margin']==.025
  q['corner_radius']=.05;changed.append(q['pcb_smtpad_id'])
 if q['type']=='pcb_solder_paste':
  x,y=q['x'],q['y'];w,h=q['width'],q['height'];rad=.05;points=[]
  for cx,cy,begin in [(x+w/2-rad,y+h/2-rad,0),(x-w/2+rad,y+h/2-rad,90),(x-w/2+rad,y-h/2+rad,180),(x+w/2-rad,y-h/2+rad,270)]:
   for i in range(17):
    angle=math.radians(begin+i*90/16);points.append({'x':cx+rad*math.cos(angle),'y':cy+rad*math.sin(angle)})
  for k in ['x','y','width','height','radius','corner_radius']:q.pop(k,None)
  q.update(shape='polygon',points=points)
assert len(changed)==8 and len([q for q in r if q['type']=='pcb_solder_paste'])==8
(a.output/'before.circuit.json').write_bytes(raw);after=json.dumps(r,separators=(',',':')).encode();(a.output/'after.circuit.json').write_bytes(after)
# Every nonmanufacturing record, and every Cu field except the explicit radius, stays equal.
for old,new in zip(before,r):
 if old['type']=='pcb_smtpad':assert old=={k:v for k,v in new.items() if k!='corner_radius'}
 elif old['type']!='pcb_solder_paste':assert old==new
out=dict(kind='EXPLICIT_ROUNDED_TCA_DGK_COUPON_NOT_NATIVE_ADOPTED',beforeSha256=hashlib.sha256(raw).hexdigest(),afterSha256=hashlib.sha256(after).hexdigest(),pads=8,cornerRadiusMm=.05,pastePolygons=8,pointsPerPaste=68,pasteMaximumInwardChordErrorMm=.05*(1-math.cos(math.pi/64)),CuAnalyticAreaMm2=1.4*.45-(4-math.pi)*.05**2,maskMarginPerEdgeMm=.025,pasteNominalThicknessEngineeringMm=.125,sourceNetworkPortsAndComponentPlacementsUnchanged=True,fullNativeCamPassed=False,factoryProcessApproved=False,manufacturingHold=True);(a.output/'field-change.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
