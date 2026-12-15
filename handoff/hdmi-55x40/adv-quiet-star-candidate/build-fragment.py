#!/usr/bin/env python3
"""Distinct LT3045 ADV supply placement/source trial; no global copper/paste."""
import pathlib,json,hashlib
root=pathlib.Path(__file__).parent
s=(root.parent/'carrier-ldo-closeout-candidate/build-fragment.py').read_text().split('# Existingaux')[0]
s=s.replace('auxlt3041_','qstar_');exec(compile(s,'reviewed-component-primitives','exec'))
# Manufacturer horizontalTOP pin1bottomleft rotated270deg gives verticalTOP
# pin1lefttop. comp() explicitly mirrorsX forBOTTOM. EP11mustbesolderedGND.
func={1:('IN','ADV_LDO_IN'),2:('IN','ADV_LDO_IN'),3:('EN_UV','ADV_LDO_IN'),
4:('PG',None),5:('ILIM','GND'),6:('PGFB','ADV_LDO_IN'),7:('SET','ADV_SET'),
8:('GND','GND'),9:('OUTS','ADV_1V8_STAR'),10:('OUT','ADV_1V8_STAR'),11:('EP_GND','GND')}
pads=[]
for pin in range(1,11):
 x=-1.425 if pin<=5 else 1.425;y=1-(pin-1)*.5 if pin<=5 else -1+(pin-6)*.5
 f,n=func[pin];pads.append((pin,f,x,y,.70,.25,n))
pads.append((11,'EP_GND',0,0,1.65,2.38,'GND'))
comp('U_ADV_1V8','LT3045IDD#TRPBF',23,0,'bottom',[3.1,3.1],pads)
for name,x in [('C_ADV_1V8_IN_A',23),('C_ADV_1V8_IN_B',25.4)]:
 passive2(name,'CL10K106MP8NRWC',x,-2.8,'bottom','ADV_LDO_IN','GND',10e-6,'0603',True)
passive2('R_ADV_SET_A','TNPU060318K2HWEA00',19.3,-.5,'bottom','ADV_SET','GND',18200,'0603')
passive2('C_ADV_SET','CL10B105KA8NNNC',19.0,-2.1,'bottom','ADV_SET','GND',1e-6,'0603',True)
passive2('R_ADV_BLEED','TNPW04021K50BEED',21,-2.2,'bottom','ADV_1V8_STAR','GND',1500)
comp('C_ADV_1V8_OUT_A','CL31B226KPHNNNE',19.5,-.45,'top',[3.4,1.8],[(1,'1',1.5,0,1.2,1.8,'ADV_1V8_STAR'),(2,'2',-1.5,0,1.2,1.8,'GND')],'simple_capacitor',22e-6)
passive2('C_ADV_1V8_OUT_B','CL31B226KPHNNNE',23.4,-.45,'top','ADV_1V8_STAR','GND',22e-6,'1206',True,False)
for q in records:
 if q['type']=='pcb_component':
  if q['source_component_id']=='source_component_qstar_U_ADV_1V8':q['rotation']=270
  if q['source_component_id']=='source_component_qstar_C_ADV_1V8_OUT_A':q['rotation']=180
# Primaryqualifiedinputbead, notanidealoutputinductor. Actualfrequency/biasmodelstillrequired.
comp('FB_ADV_INPUT','MPZ1608S221ATA00',25,-4.7,'bottom',[1.75,.95],[(1,'IN',-.7,0,.6,.8,'CM4_3V3'),(2,'OUT',.7,0,.6,.8,'ADV_LDO_IN')])
for q in records:
 if q['type']=='source_component' and q['name']=='FB_ADV_INPUT':q['functional_type']='ferrite_bead';q['impedance_ohms_at_100mhz']=220;q['dcr_reference_max_ohm']=.05
# Five10uX7Rperphysicaldomain;Ceff>=20uisarequiredmeasuredcorner,notnominalsumproof.
cap_positions={'D':[(15.4,-4.25),(15.4,-9.25),(24.0,-13.2),(21.6,-4.0),(26.15,-12.0)],'A':[(15.4,-11.25),(14.6,-14.6),(18.4,-12.6),(21.5,-12.6),(20.0,-14.10)],'P':[(15.4,-7.5),(17.85,-7.5),(17.85,-9.1),(17.85,-10.7),(17.85,-5.9)],'B':[(-19.2,-11.0),(-16.7,-11.0),(-19.2,-12.6),(-16.7,-12.6),(-19.2,-14.2)]}
for domain,positions in cap_positions.items():
 for i,(x,y) in enumerate(positions):passive2('C_ADV_STAR_'+domain+str(i),'CL10K106MP8NRWC',x,y,'top' if domain=='B' else 'bottom','ADV_1V8_STAR','GND',10e-6,'0603',True)
source_by_id={q['source_component_id']:q for q in records if q['type']=='source_component'}
for q in records:
 if q['type']=='pcb_component':
  name=source_by_id[q['source_component_id']]['name']
  if name=='R_ADV_SET_A':
   q['width'],q['height']=1.70,.95;locations[name]['bodyMaxMm']=[1.70,.95]
  if name=='C_ADV_SET':
   q['width'],q['height']=1.70,.90;locations[name]['bodyMaxMm']=[1.70,.90]
b=json.dumps(records,separators=(',',':')).encode();(root/'quiet-star.fragment.json').write_bytes(b)
c=dict(nominalOutputV=1.820,referenceRsetOhm=18200,csetMpn='CL10B105KA8NNNC',csetFarad=1e-6,receiverDomainCapPositions=cap_positions,sourceOnlyStarNetUnificationRequired=True,oldThreeOutputInductorsRetired=True,inputBeadNotModeledAsFixed100nH=True,kind='LT3045_1V820_QUIET_STAR_SOURCE_FOOTPRINT_NOT_ADOPTED',fragmentSha256=hashlib.sha256(b).hexdigest(),
 parts=locations,retireOldOwnedNames=['U_ADV_1V8','C_ADV_1V8_IN','C_ADV_1V8_OUT','R_ADV_FB_UP','R_ADV_FB_DN','L_ADV_D','L_ADV_A','L_ADV_P','C_ADV_D','C_ADV_A','C_ADV_P'],
 rawVccaChangeAndPgHardwareAreSeparateMandatoryDelta=True,globalCopperNotIncluded=True,allPasteOmitted=True,
 ldoOrientation='ManufacturerhorizontalTOPpin1bottomleft rotated270deg, thenBOTTOMXmirror; pin1physicalrighttop',
 minimumInputEffectiveCapacitanceMicroF=4.7,minimumOutputEffectiveCapacitanceMicroF=10,
 engineeringOutputEffectiveHoldCapacitanceTargetMicroF=20,
 topOutputCapacitorMaximumHeightMm=1.8,ldoAndOppositeCapThermalCouplingQualified=False,
 globalNetKeyRebindingRequired=True,mechanicalQualified=False,physicalPass=False,manufacturingReady=False)
(root/'quiet-star.fragment-contract.json').write_text(json.dumps(c,indent=2)+'\n');print(c['fragmentSha256'])
