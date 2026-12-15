#!/usr/bin/env python3
"""Independent primary6-ball map plus actual plotted Cu/mask/paste geometry."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from gerbonara.rs274x import GerberFile
from gerbonara.utils import MM
from shapely.geometry import Point,box
from gerber_geometry import polygon,IMPLEMENTATION_SHA256

p=argparse.ArgumentParser();p.add_argument('side',choices=['top','bottom']);p.add_argument('coupon',type=Path)
p.add_argument('cam',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
rows=json.loads(a.coupon.read_bytes());errors=[]
# Independently transcribed p4 TOP-view table. Native Y increases upwards.
functions={'A1':('ON','CARRIER_LDO_3V3',-.2,.4),'A2':('FLT',None,.2,.4),
           'B1':('VIN','CARRIER_LDO_3V3',-.2,0.),'B2':('VOUT','ADV3_SWITCHED',.2,0.),
           'C1':('GND','GND',-.2,-.4),'C2':('ILIM','ADV3_ILIM',.2,-.4)}
expected={ball:((-x if a.side=='bottom'else x),y)for ball,(f,n,x,y)in functions.items()}
src=[q for q in rows if q['type']=='source_component'];pcs=[q for q in rows if q['type']=='pcb_component']
if len(rows)!=26 or len(src)!=1 or src[0].get('manufacturer_part_number')!='TPS22950YBHR':errors.append('Exact low-current part/26-row ownership')
if len(pcs)!=1 or pcs[0].get('width')!=.726 or pcs[0].get('height')!=1.126 or pcs[0].get('layer')!=a.side:errors.append('Primary package body/side')
ports={q['source_port_id']:q for q in rows if q['type']=='source_port'}
pcbports={q['pcb_port_id']:q for q in rows if q['type']=='pcb_port'}
pads=[q for q in rows if q['type']=='pcb_smtpad'];pastes=[q for q in rows if q['type']=='pcb_solder_paste']
seen=set()
for pad in pads:
    pp=pcbports[pad['pcb_port_id']];port=ports[pp['source_port_id']];ball=port['name']
    if ball not in functions or ball in seen:errors.append('Unexpected/duplicate ball');continue
    seen.add(ball);func,signal,_,_=functions[ball];x,y=expected[ball]
    if func not in port['port_hints']:errors.append(ball+' function')
    if port.get('subcircuit_connectivity_map_key')!=(None if signal is None else 'adv3rc_'+signal):errors.append(ball+' source net')
    if port['pin_number']!=list(functions).index(ball)+1:errors.append(ball+' ordinal')
    for q in [pad,pp]:
        if math.dist((q['x'],q['y']),(x,y))>1e-12:errors.append(ball+' primary source/physical registration')
    if pad['shape']!='circle' or pad.get('radius')!=.1 or pad.get('soldermask_margin')!=.05:errors.append(ball+' explicit Cu/mask')
    if pad.get('layer')!=a.side or pp['layers']!=[a.side]:errors.append(ball+' layer')
if seen!=set(functions) or len(pads)!=6 or len(pastes)!=6:errors.append('Incomplete6-ball ownership')
indices=[q['pin_number']for q in ports.values()]
if sorted(indices)!=list(range(1,7)):errors.append('Unique six ordinals')
layers=[];maxerr=0.
for prefix,side in [('F','top'),('B','bottom')]:
    for kind in ['Cu','Mask','Paste']:
        path=a.cam/(prefix+'_'+kind+'.gbr');cam=GerberFile.open(path)
        if cam.unit!=MM:errors.append('CAM units')
        want=6 if side==a.side else 0
        if len(cam.objects)!=want:errors.append(path.name+' object count')
        seen=set();items=[]
        for obj in cam.objects:
            shape=polygon(obj);b=shape.bounds;xy=((b[0]+b[2])/2,(b[1]+b[3])/2)
            ball=min(expected,key=lambda k:math.dist(xy,expected[k]));x,y=expected[ball]
            if ball in seen or math.dist(xy,(x,y))>1e-6:errors.append(path.name+' grid/duplicates')
            seen.add(ball)
            if kind in ['Cu','Mask']:
                diameter=.2 if kind=='Cu'else .3
                target=Point(x,y).buffer(diameter/2,quad_segs=256)
                if type(obj.aperture).__name__!='CircleAperture' or not math.isclose(obj.aperture.diameter,diameter,abs_tol=1e-12):errors.append(path.name+' diameter')
            else:
                target=box(x-.055,y-.055,x+.055,y+.055).buffer(.05,quad_segs=256)
                if type(obj).__name__!='Region':errors.append(path.name+' rounded-square region required')
            error=shape.symmetric_difference(target).area;maxerr=max(maxerr,error)
            if error>(2e-5 if kind=='Paste'else 1e-6):errors.append(path.name+' primary shape')
            items.append(dict(ballNearestGeometry=ball,centerMm=xy,areaMm2=shape.area,symmetricDifferenceMm2=error))
        if want and seen!=set(functions):errors.append(path.name+' incomplete grid')
        layers.append(dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),objects=len(cam.objects),items=items))
out=dict(side=a.side,couponSha256=hashlib.sha256(a.coupon.read_bytes()).hexdigest(),
         producerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
         gerberGeometryHelperSha256=IMPLEMENTATION_SHA256,
         primaryPdfSha256='e0f4f5766ba30309af96287e20345b34b38986da59bb0e644bf5401e009c0c66',
         passed=not errors,errors=errors,layers=layers,maximumSymmetricDifferenceMm2=maxerr,
         nativeSourceBallRegistrationChecked=True,
         symmetricPlottedGridAloneDoesNotProveBallNetHandedness=True,
         selectedNsmdMarginMaximumMm=.05,smallerMaskMismatchNotAutomaticallyTiMaxViolation=True,
         fullBoardCamPassed=False,manufacturingApproval=False)
a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(passed=not errors,errors=errors[:8],side=a.side)))
raise SystemExit(bool(errors))
