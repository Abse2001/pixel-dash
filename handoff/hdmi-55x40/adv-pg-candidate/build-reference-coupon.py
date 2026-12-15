#!/usr/bin/env python3
"""Manufacturer-derived TOP references, not board placement or paste approval."""
import pathlib,json,hashlib
root=pathlib.Path(__file__).parent
s=(root.parent/'carrier-ldo-closeout-candidate/build-fragment.py').read_text().split('# Existingaux')[0]
s=s.replace('auxlt3041_','pgref_');exec(compile(s,'reviewed-component-primitives','exec'))
# UD16TOP reference pin1lefttop, counterclockwise.
functions={1:'RDIS',2:'MR',3:'DVCC',4:'VCC',5:'RST',6:'GND',7:'RT',8:'PG4',9:'PG3',10:'PG2',11:'PG1',12:'REF',13:'V4',14:'V3',15:'V2',16:'V1',17:'EP_GND'}
pads=[]
for pin in range(1,17):
 if pin<=4:x,y,w,h=-1.4,.75-(pin-1)*.5,.70,.25
 elif pin<=8:x,y,w,h=-.75+(pin-5)*.5,-1.4,.25,.70
 elif pin<=12:x,y,w,h=1.4,-.75+(pin-9)*.5,.70,.25
 else:x,y,w,h=.75-(pin-13)*.5,1.4,.25,.70
 pads.append((pin,functions[pin],x,y,w,h,'REF_LTC_'+functions[pin]))
pads.append((17,'EP_GND',0,0,1.45,1.45,'REF_LTC_GND'))
comp('REF_LTC2962','LTC2962HUD#TRPBF',-5,5,'top',[3.1,3.1],pads)
# RSV16 page37: ONLYpin1 has0.7mm inwardextendedland. Pin16isordinary0.6.
functions={1:'SEL1',2:'S1',3:'D1',4:'SEL2',5:'S2',6:'D2',7:'NC',8:'GND',9:'D3',10:'S3',11:'SEL3',12:'NC',13:'D4',14:'S4',15:'SEL4',16:'VDD'}
pads=[]
for pin in range(1,17):
 if pin<=4:x,y,w,h=-.8,.6-(pin-1)*.4,.6,.2
 elif pin<=8:x,y,w,h=-.6+(pin-5)*.4,-1.2,.2,.6
 elif pin<=12:x,y,w,h=.8,-.6+(pin-9)*.4,.6,.2
 else:x,y,w,h=.6-(pin-13)*.4,1.2,.2,.6
 if pin==1:x,w=-.75,.7
 pads.append((pin,functions[pin],x,y,w,h,None if functions[pin]=='NC' else 'REF_TMUX_'+functions[pin]))
comp('REF_TMUX1511','TMUX1511RSVR',5,5,'top',[1.9,2.7],pads)
functions={1:'NC',2:'A',3:'GND',4:'Y',5:'VCC'}
pads=[]
for pin,x,y in [(1,-1.1,.65),(2,-1.1,0),(3,-1.1,-.65),(4,1.1,-.65),(5,1.1,.65)]:
 pads.append((pin,functions[pin],x,y,.95,.4,None if pin==1 else 'REF_OD_'+functions[pin]))
comp('REF_LVC1G07','SN74LVC1G07DCKR',-5,-5,'top',[1.4,2.15],pads)
# DD10verticalTOP, sameorientationbeforeBOTTOMmirrorasactualLDOfragment.
functions={1:'IN',2:'IN',3:'EN_UV',4:'PG',5:'ILIM',6:'PGFB',7:'SET',8:'GND',9:'OUTS',10:'OUT',11:'EP_GND'}
pads=[]
for pin in range(1,11):
 x=-1.425 if pin<=5 else 1.425;y=1-(pin-1)*.5 if pin<=5 else -1+(pin-6)*.5
 pads.append((pin,functions[pin],x,y,.7,.25,'REF_LDO_'+functions[pin]))
pads.append((11,'EP_GND',0,0,1.65,2.38,'REF_LDO_GND'))
comp('REF_LT3045','LT3045IDD#TRPBF',5,-5,'top',[3.1,3.1],pads)
for q in records:
 if q['type']=='pcb_component' and q['source_component_id']=='source_component_pgref_REF_LT3045':q['rotation']=270
b=json.dumps(records,separators=(',',':')).encode();(root/'reference-coupon.fragment.json').write_bytes(b)
c=dict(kind='MANUFACTURER_DERIVED_REFERENCE_LANDS_NOT_BOARD_ADOPTED',sha256=hashlib.sha256(b).hexdigest(),
 componentCount=4,padCount=49,parts=locations,allTopReference=True,notApplicationPlacement=True,
 independentlyVisuallyReadPages={'LTC2962':'RevApage18 UD16','TMUX1511':'RevBPDFpage37 RSV0016A','LT3045':'RevDPDFpage29 DD10','LVC1G07':'AGPDFpage31 DCK0005A visuallyreviewed'},
 tmuxPin1InwardExtension={'xMm':-.75,'yMm':.6,'widthMm':.7,'heightMm':.2},
 noPasteProvided=True,exposedPadStencilsRequireSeparateProcessReview=True,
 lvcDckMaximumHeightMm=1.1,lvcDckBottomMechanicalFitNotAssumed=True,
 sourceFunctionsVerifiedFromPrimary=True,physicalPass=False,manufacturingReady=False)
(root/'reference-coupon.contract.json').write_text(json.dumps(c,indent=2)+'\n');print(c['sha256'])
