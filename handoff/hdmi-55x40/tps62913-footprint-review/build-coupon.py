#!/usr/bin/env python3
"""Exact asymmetric RPU0010A reference coupon; never writes native board geometry."""
import argparse,hashlib,json,math
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
# Canonical TOP follows functional Figure5-1 p3. Board/stencil p39/40 frame is rotated180 degrees.
lands={1:(.875,-.25,.65,.2),2:(.7,.25,1.,.2),3:(.875,.75,.65,.2),4:(-.7,.75,1.,.2),5:(-.875,.25,.65,.2),6:(-.7,-.25,1.,.2),7:(-.75,-.925,.25,.55),8:(-.25,-.925,.25,.55),9:(.25,-.925,.25,.55),10:(.75,-.925,.25,.55)}
func={1:'EN_SYNC',2:'SW',3:'VO',4:'PGND',5:'PG',6:'VIN',7:'PSNS',8:'NR_SS',9:'FB',10:'S_CONF'}
rows=[];units=[]
def rounded(x,y,w,h,r):
 pts=[]
 for cx,cy,start in [(x+w/2-r,y+h/2-r,0),(x-w/2+r,y+h/2-r,90),(x-w/2+r,y-h/2+r,180),(x+w/2-r,y-h/2+r,270)]:
  for i in range(17):
   t=math.radians(start+90*i/16);pts.append(dict(x=cx+r*math.cos(t),y=cy+r*math.sin(t)))
 return pts
for label,side,cx in [('TOP','top',-4.),('BOTTOM','bottom',4.)]:
 sid='src_RPU_'+label;cid='pcb_RPU_'+label;rows.extend([dict(type='source_component',source_component_id=sid,name='U_RPU_'+label,ftype='simple_chip',manufacturer_part_number='TPS62913RPUR'),dict(type='pcb_component',pcb_component_id=cid,source_component_id=sid,center=dict(x=cx,y=0.),width=2.1,height=2.1,rotation=0,layer=side)])
 for pin,(dx,dy,w,h) in lands.items():
  x=cx+(-dx if side=='bottom'else dx);y=dy;sp=sid+'_'+str(pin);pp=cid+'_'+str(pin);pad='pad_'+label+'_'+str(pin)
  rows.extend([dict(type='source_port',source_port_id=sp,source_component_id=sid,name=func[pin],pin_number=pin,port_hints=[str(pin),'pin'+str(pin)]),dict(type='pcb_port',pcb_port_id=pp,source_port_id=sp,pcb_component_id=cid,x=x,y=y,layers=[side]),dict(type='pcb_smtpad',pcb_smtpad_id=pad,pcb_component_id=cid,pcb_port_id=pp,shape='rect',x=x,y=y,width=w,height=h,corner_radius=.05,soldermask_margin=.025,layer=side,port_hints=[str(pin),'pin'+str(pin)]),dict(type='pcb_solder_paste',pcb_solder_paste_id='paste_'+label+'_'+str(pin),pcb_component_id=cid,pcb_smtpad_id=pad,shape='polygon',layer=side,points=rounded(x,y,w,h,.05))])
 units.append(dict(name='U_RPU_'+label,side=side,centerMm=[cx,0.],mirrorXBeforeRotation=side=='bottom',rotation=0))
raw=json.dumps(rows,separators=(',',':')).encode();(a.output/'coupon.circuit.json').write_bytes(raw)
contract=dict(exactMpn='TPS62913RPUR',primaryUrl='https://www.ti.com/lit/ds/symlink/tps62913.pdf',primaryPdfSha256='6b27cbc00d3de5f5b838cbab15a37c5b136b835e43fdaf98bac290015b862bc5',primaryRevision='SLVSFP4B March2021',drawing='RPU0010A4224937/A04/2019',primaryPagesVisuallyReviewed=[3,6,35,38,39,40],topView='Figure5-1 p3 pin1 right-below package center; 7..10 bottom left-to-right',exampleLandStencilToCanonicalTopRotationDegrees=180,packageMaxBodyMm=[2.1,2.1],packageMaxHeightMm=1.,pins=func,canonicalTopLands={str(k):dict(centerMm=[x,y],widthMm=w,heightMm=h) for k,(x,y,w,h) in lands.items()},cornerRadiusMm=.05,maskMarginMm=.025,maskChoice='NSMD +0.025 per edge inside p39 example0.05MAX; factory process not approved',pasteExampleThicknessMm=.100,pasteChoice='p40 same nominal rounded apertures; no customwire rectangle/paste or extra EP',pasteChordMaximumInwardErrorMm=.05*(1-math.cos(math.pi/64)),independentExposedPadOrPin11=False,components=units,couponSha256=hashlib.sha256(raw).hexdigest(),sourcePinNetAssignmentsNotCircuitOrNativeAdopted=True,fullBoardCamPassed=False,factoryAssemblyQualified=False,manufacturingApproval=False)
(a.output/'reference-contract.json').write_text(json.dumps(contract,indent=2)+'\n');print(json.dumps(dict(couponSha256=contract['couponSha256'],pinsPerPart=10,copperPads=20,pasteRegions=20,extraEp=False)))
