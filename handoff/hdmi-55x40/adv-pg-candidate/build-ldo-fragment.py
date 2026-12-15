#!/usr/bin/env python3
"""Distinct LT3045 ADV supply placement/source trial; no global copper/paste."""
import pathlib,json,hashlib
root=pathlib.Path(__file__).parent
s=(root.parent/'carrier-ldo-closeout-candidate/build-fragment.py').read_text().split('# Existingaux')[0]
s=s.replace('auxlt3041_','advpg_');exec(compile(s,'reviewed-component-primitives','exec'))
# Manufacturer horizontalTOP pin1bottomleft rotated270deg gives verticalTOP
# pin1lefttop. comp() explicitly mirrorsX forBOTTOM. EP11mustbesolderedGND.
func={1:('IN','CM4_3V3'),2:('IN','CM4_3V3'),3:('EN_UV','CM4_3V3'),
4:('PG',None),5:('ILIM','GND'),6:('PGFB','CM4_3V3'),7:('SET','ADV_SET'),
8:('GND','GND'),9:('OUTS','ADV_1V8_RAW'),10:('OUT','ADV_1V8_RAW'),11:('EP_GND','GND')}
pads=[]
for pin in range(1,11):
 x=-1.425 if pin<=5 else 1.425;y=1-(pin-1)*.5 if pin<=5 else -1+(pin-6)*.5
 f,n=func[pin];pads.append((pin,f,x,y,.70,.25,n))
pads.append((11,'EP_GND',0,0,1.65,2.38,'GND'))
comp('U_ADV_1V8','LT3045IDD#TRPBF',23,0,'bottom',[3.1,3.1],pads)
for name,x in [('C_ADV_1V8_IN_A',23),('C_ADV_1V8_IN_B',25.4)]:
 passive2(name,'CL10K106MP8NRWC',x,-2.8,'bottom','CM4_3V3','GND',10e-6,'0603',True)
passive2('R_ADV_SET_A','TNPU0603 18K2 0.02% T-20 ET1 e3',19.3,-.5,'bottom','ADV_SET','ADV_SET_MID',18200,'0603')
passive2('R_ADV_SET_TRIM','TNPW0402150RBEED',18.0,-3.4,'bottom','ADV_SET_MID','GND',150)
passive2('C_ADV_SET','CL05B104KO5NNNC',19.3,-2.1,'bottom','ADV_SET','GND',100e-9,cap=True)
passive2('R_ADV_BLEED','TNPW04021K50BEED',21,-2.2,'bottom','ADV_1V8_RAW','GND',1500)
comp('C_ADV_1V8_OUT_A','CL31B226KPHNNNE',19.5,-.45,'top',[3.4,1.8],[(1,'1',1.5,0,1.2,1.8,'ADV_1V8_RAW'),(2,'2',-1.5,0,1.2,1.8,'GND')],'simple_capacitor',22e-6)
passive2('C_ADV_1V8_OUT_B','CL31B226KPHNNNE',23.4,-.45,'top','ADV_1V8_RAW','GND',22e-6,'1206',True,False)
for q in records:
 if q['type']=='pcb_component':
  if q['source_component_id']=='source_component_advpg_U_ADV_1V8':q['rotation']=270
  if q['source_component_id']=='source_component_advpg_C_ADV_1V8_OUT_A':q['rotation']=180
b=json.dumps(records,separators=(',',':')).encode();(root/'adv-ldo.fragment.json').write_bytes(b)
c=dict(kind='LT3045_ADV_SUPPLY_SOURCE_LAND_TRIAL_NOT_ADOPTED',fragmentSha256=hashlib.sha256(b).hexdigest(),
 parts=locations,retireOldOwnedNames=['U_ADV_1V8','C_ADV_1V8_IN','C_ADV_1V8_OUT','R_ADV_FB_UP','R_ADV_FB_DN'],
 rawVccaChangeAndPgHardwareAreSeparateMandatoryDelta=True,globalCopperNotIncluded=True,allPasteOmitted=True,
 ldoOrientation='ManufacturerhorizontalTOPpin1bottomleft rotated270deg, thenBOTTOMXmirror; pin1physicalrighttop',
 minimumInputEffectiveCapacitanceMicroF=4.7,minimumOutputEffectiveCapacitanceMicroF=10,
 engineeringOutputEffectiveHoldCapacitanceTargetMicroF=20,
 topOutputCapacitorMaximumHeightMm=1.8,ldoAndOppositeCapThermalCouplingQualified=False,
 globalNetKeyRebindingRequired=True,mechanicalQualified=False,physicalPass=False,manufacturingReady=False)
(root/'adv-ldo.fragment-contract.json').write_text(json.dumps(c,indent=2)+'\n');print(c['fragmentSha256'])
