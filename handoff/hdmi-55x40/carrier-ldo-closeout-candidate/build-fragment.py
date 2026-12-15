#!/usr/bin/env python3
"""Replacement AUX controls, limiter and LT3041 CAD/source; no global routing/paste."""
import pathlib,json,hashlib
root=pathlib.Path(__file__).parent
# Reuse only component/source primitive definitions, not the old generator's body.
source=(root.parent/'aux-power-candidate/build-footprints.py').read_text().split('# RPW0010A')[0]
source='\n'.join(line for line in source.splitlines() if "records.append(dict(type='pcb_solder_paste'" not in line)
source=source.replace('aux300_','auxlt3041_');exec(compile(source,'component-primitives','exec'))
def passive2(name,mpn,x,y,side,n1,n2,value,size='0402',cap=False,vertical=False):
 if cap and size=='1206':pitch,w,h,body=1.50,1.20,1.80,[3.4,1.8]
 elif cap and size=='0603':pitch,w,h,body=.70,.80,.90,[1.8,1.0]
 elif cap and size=='0805':pitch,w,h,body=1.05,1.20,1.40,[2.2,1.45]
 elif size=='0805':pitch,w,h,body=.95,.90,1.45,[2.1,1.4]
 elif size=='0603':pitch,w,h,body=.80,.90,1.00,[1.6,.95]
 else:pitch,w,h,body=.475,.55,.60,[1.05,.55]
 if vertical:
  pads=[(1,'1',0,pitch,h,w,n1),(2,'2',0,-pitch,h,w,n2)];body=body[::-1]
 else:pads=[(1,'1',-pitch,0,w,h,n1),(2,'2',pitch,0,w,h,n2)]
 comp(name,mpn,x,y,side,body,pads,'simple_capacitor' if cap else 'simple_resistor',value)
# Existingaux powerdevice geometry retained; root provides manufacturingoverlay.
func={1:('EN_UVLO','AUX_UV'),2:('OVLO','AUX_OV'),3:('AUXOFF',None),4:('FLT',None),5:('IN','AUX5V_IN'),6:('OUT','VIN_5V'),7:('DVDT','AUX_DVDT'),8:('GND','GND'),9:('ILM','AUX_ILM'),10:('ITIMER',None)}
pads=[]
for pin,x,y,w,h in [(1,-.9,.7,.6,.3),(2,-.9,.225,.6,.25),(3,-.9,-.225,.6,.25),(4,-.9,-.7,.6,.3),(5,-.25,0,.3,2.4),(6,.25,0,.3,2.4),(7,.9,-.7,.6,.3),(8,.9,-.225,.6,.25),(9,.9,.225,.6,.25),(10,.9,.7,.6,.3),(1,-.725,.875,.25,.65),(4,-.725,-.875,.25,.65),(7,.725,-.875,.25,.65),(10,.725,.875,.25,.65)]:
 f,n=func[pin];pads.append((pin,f,x,y,w,h,n))
comp('U_AUX_EFUSE','TPS259470LRPWR',-23.4,-11.4,'bottom',[2.1,2.1],pads)
comp('J_AUX_WIRE','CUSTOM_2X20AWG_HAND_SOLDER_TERMINATION',-26,-11.3,'top',[1.8,4.6],[(1,'AUX_PLUS',0,-1.4,1.8,1.8,'AUX5V_IN'),(2,'AUX_RETURN',0,1.4,1.8,1.8,'GND')])
for name,y,n in [('C_AUX_IN',-13.5,'AUX5V_IN'),('C_AUX_OUT',-9.3,'VIN_5V')]:passive2(name,'CL10K106MP8NRWC',-23.4,y,'bottom',n,'GND',10e-6,'0603',True)
for name,y,n2 in [('R_AUX_UV_UP',-13.4,'AUX_UV'),('R_AUX_OV_UP',-11.75,'AUX_OV')]:passive2(name,'TNPW0805402KBEED',-23.9,y,'top','AUX5V_IN',n2,402000,'0805')
passive2('R_AUX_UV_DN','TNPW0603140KBEED',-22.75,-10.4,'top','AUX_UV','GND',140000,'0603')
passive2('R_AUX_OV_DN','TNPW0603118KBEED',-22.75,-9.1,'top','AUX_OV','GND',118000,'0603')
passive2('R_AUX_ILM','TNPW04021K33BEED',-25.7,-9.1,'bottom','AUX_ILM','GND',1330)
passive2('C_AUX_DVDT','CL05B103KB5NNNC',-25.7,-13.6,'bottom','AUX_DVDT','GND',10e-9,cap=True)
# PreserveSI'sclearerbottom-rightcohortposition;105krequires0603perfamilyrange.
func={1:('IN','CARRIER_LDO_3V3'),2:('GND','GND'),3:('EN','GPIO_IO'),4:('FAULT',None),5:('ILIM','CARRIER_ILIM'),6:('OUT','CARRIER_3V3_LIMITED')};pads=[]
for pin,x,y in [(1,-1.3,.95),(2,-1.3,0),(3,-1.3,-.95),(4,1.3,-.95),(5,1.3,0),(6,1.3,.95)]:
 f,n=func[pin];pads.append((pin,f,x,y,1.1,.6,n))
comp('U_CARRIER_LIMIT','TPS2553DBVR',23.25,-7.75,'bottom',[1.75,3.05],pads)
passive2('R_CARRIER_ILIM','TNPW0603105KBEED',25.95,-7.75,'bottom','CARRIER_ILIM','GND',105000,'0603')
passive2('C_CARRIER_LIMIT_IN','CL10K106MP8NRWC',23.25,-10.35,'bottom','CARRIER_LDO_3V3','GND',10e-6,'0603',True)
# LT3041 horizontalTOP rotated180deg fromprimaryreferenceTOPorientation:
# referencepin1bottomLEFT becomespin1topRIGHT. Pin12OUTS isNOT13/14OUT.
func={1:('IN','VIN_5V'),2:('IN','VIN_5V'),3:('IN','VIN_5V'),4:('VIOC',None),5:('EN_UV','GPIO_IO'),6:('PG',None),7:('ILIM','GND'),8:('PGFB','VIN_5V'),9:('SET','CARRIER_SET'),10:('GND','GND'),11:('GND','GND'),12:('OUTS','CARRIER_LDO_3V3'),13:('OUT','CARRIER_LDO_3V3'),14:('OUT','CARRIER_LDO_3V3'),15:('EPAD_GND','GND')}
pads=[]
for pin in range(1,15):
 x=(-1.5+(pin-1)*.5) if pin<=7 else (1.5-(pin-8)*.5);y=-1.45 if pin<=7 else 1.45;f,n=func[pin];pads.append((pin,f,-x,-y,.25,.70,n))
pads.append((15,'EPAD_GND',0,0,3.30,1.70,'GND'))
comp('U_CARRIER_LDO','LT3041ADE#TRPBF',11.35,-12.6,'top',[4.1,3.1],pads)
passive2('R_CARRIER_SET_A','TNPU0603 16K5 0.02% T-20 ET1 e3',7.8,-12.2,'bottom','CARRIER_SET','CARRIER_SET_MID1',16500,'0603')
passive2('R_CARRIER_SET_B','TNPU0603 16K7 0.02% T-20 ET1 e3',5.0,-12.2,'bottom','CARRIER_SET_MID1','CARRIER_SET_MID2',16700,'0603')
passive2('R_CARRIER_SET_TRIM','TNPW040245R3BEED',2.8,-12.2,'bottom','CARRIER_SET_MID2','GND',45.3)
passive2('R_CARRIER_LDO_BLEED','TNPW04023K01BEED',10.8,-11.8,'bottom','CARRIER_LDO_3V3','GND',3010)
passive2('C_CARRIER_SET','CL05B104KO5NNNC',8.0,-10.7,'bottom','CARRIER_SET','GND',100e-9,cap=True)
for name,x,y in [('C_CARRIER_LDO_IN_A',10.,-9.5),('C_CARRIER_LDO_IN_B',12.5,-9.5),('C_CARRIER_LDO_IN_C',10.,-7.9),('C_CARRIER_LDO_IN_D',12.5,-7.9),('C_CARRIER_LDO_IN_E',10.,-6.3),('C_CARRIER_LDO_IN_F',15.0,-6.3)]:passive2(name,'CL10K106MP8NRWC',x,y,'bottom','VIN_5V','GND',10e-6,'0603',True)
for name,x in [('C_CARRIER_LDO_OUT_A',10.0),('C_CARRIER_LDO_OUT_B',12.5)]:passive2(name,'CL31B226KPHNNNE',x,(-16.95 if name.endswith('_A') else -16.0),'top','CARRIER_LDO_3V3','GND',22e-6,'1206',True,True)
# Explicit non-DDR decoupler sideflip, source/value retained; new routing required.
passive2('C_BULK_3V3','CL10A106KP8NNNC',14.0,-12.8,'bottom','GPIO_IO','GND',10e-6,'0603',True)
for q in records:
 if q['type']=='pcb_component' and q['source_component_id']=='source_component_auxlt3041_U_CARRIER_LDO':q['rotation']=180
 if q['type']=='pcb_component' and q['source_component_id'] in ['source_component_auxlt3041_C_CARRIER_LDO_OUT_A','source_component_auxlt3041_C_CARRIER_LDO_OUT_B']:q['rotation']=270
raw=json.dumps(records,separators=(',',':')).encode();(root/'replacement-power.fragment.json').write_bytes(raw)
contract=dict(kind='UNROUTED_REPLACEMENT_POWER_SOURCE_FOOTPRINT',fragmentSha256=hashlib.sha256(raw).hexdigest(),manufacturingReady=False,fullNativeQualified=False,allPasteOmittedPendingRootManufacturingOverlay=True,parts=locations,requiresRestoreOriginalRawBuckCohort=True,restoreOriginalRawBuckNames=['U_CM4_3V3','L_CM4_3V3','C_CM4_3V3_IN','C_CM4_3V3_OUT','R_CM4_3V3_FB1','R_CM4_3V3_FB2'],retirePreciseBuckNames=['U_CM4_3V3_PRECISE','L_CM4_3V3_PRECISE','C_PRECISE_IN_A','C_PRECISE_IN_B','C_PRECISE_OUT_A','C_PRECISE_OUT_B','C_PRECISE_OUT_C','C_PRECISE_FF','R_PRECISE_FB_UP','R_PRECISE_FB_DN'],replaceOldAuxAndLimiterCohortsByName=True,globalNetsRequireRebinding=True,outputCapacitorHeightMaxMm=1.8,mechanicalHeightQualified=False,lt3041Orientation='Top horizontalreference rotated180degrees; pin1topright,pin7topleft,pin8bottomleft,pin14bottomright; EP15GND.',minimumSourceAndPadClearanceNotYetRun=True)
contract.update({'explicitAdditionalRelocations': {'C_BULK_3V3': {'old': {'centerMm': [14, -12.8], 'side': 'top'}, 'new': {'centerMm': [14, -12.8], 'side': 'bottom'}, 'mpnUnchanged': 'CL10A106KP8NNNC', 'capacitanceUnchangedFarad': 1e-05, 'pin1NetUnchanged': 'GPIO_IO', 'pin2NetUnchanged': 'GND', 'oldOwnedSourceAndPhysicalRecordsMustBeRetired': True, 'oldAttachedTopTraceEndpointsRequireRerouting': True, 'maxHeightMm': 1.0, 'caseTemperatureLimitC': 85, 'temperatureQualificationPassed': False}}, 'basisNativeSha256': '8e7deae0f92fe9152d22b1a14088e6738e155ceba486d223dd8f4ff8834b87d3', 'preservedEarlierCandidateFragmentSha256': '9fce01a2cc78c6a30e93a9b796eff261d6c81fc299ec9eb4bb448e6895e80cc6', 'projectionCounts': {'findings': 188, 'foreignDrillFindings': 32, 'projectedDdrGuardPads': 0, 'bodyEnvelopeFindings': 0, 'edgeFindings': 0}, 'directJoinedOutputLandsRequireNewPasteMaskReview': True, 'currentManufacturingOverlayNotApplicableWithoutNewExport': True})
(root/'replacement-power.contract.json').write_text(json.dumps(contract,indent=2)+'\n');print(json.dumps(contract,indent=2))
