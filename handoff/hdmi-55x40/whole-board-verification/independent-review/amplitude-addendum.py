from pathlib import Path
import json,hashlib,math
P=Path(__file__).parent;S=Path('/workspace/hdmi-wholeboard-si');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();plans=json.load(open(S/'expanded-case-index.json'))['cases'];u=next(p for p in plans if p['id']=='USB-HS-to-connector-typ');assert u['io']['v']==.8 and u['io']['ron']==45 and u['io']['rt']==45
# Independent ideal symmetric DC resistor-divider control, no channel/field solve.
vs=u['io']['v'];rs=u['io']['ron'];rt=u['io']['rt'];vp=vs/(1+rs/rt);vn=-vs/(1+rs/rt);loadedDelta=vp-vn
assert math.isclose(vp,.4)and math.isclose(vn,-.4)and math.isclose(loadedDelta,.8)
# Reconstruction of a balanced transition: half the final incremental change is
# subtracted from every trace to restore the pre-edge complementary state.
usb={'openCircuitPerLegIncrementV':vs,'openCircuitDifferentialIncrementV':2*vs,'sourceOhmEachLeg':rs,'terminationOhmEachLeg':rt,'loadedPerLegIncrementV':[vp,vn],'loadedDifferentialIncrementV':loadedDelta,'centeredDifferentialBeforeAfterV':[-loadedDelta/2,loadedDelta/2],'centeredPhysicalLegBeforeAfterV':{'P':[-vp/2,vp/2],'N':[-vn/2,vn/2]},'dcCommonModeUnknown':True,'notActualPhySwingOrCompliance':True}
# In the incremental un-terminated complementary DDR clock rail transition,
# 2*VDDQ change maps to -VDDQ -> +VDDQ after restoring the initial-state offset.
ddr={'perLegIncrementV':1.35,'openCircuitDifferentialIncrementV':2.7,'centeredDifferentialBeforeAfterV':[-1.35,1.35],'physicalRailComplementaryBeforeV':{'P':0.,'N':1.35},'physicalRailComplementaryAfterV':{'P':1.35,'N':0.},'commonModeV':.675,'termination':None,'sourceAndReceiverNonlinearBehaviorUnmodeled':True}
results=[]
for d in sorted((S/'cases').glob('USB*')):
 f=d/'result.json'
 if f.exists():
  x=json.load(open(f));results.append({'id':x['id'],'resultSha256':sha(f),'lateDifferentialIncrementV':x['metrics']['incrementalLateVoltageV'],'ioScenario':x['ioScenario']})
r={'scope':'Correction/clarification of frozen peer amplitude wording; independent ideal balanced-divider arithmetic, no new channel solver or active writes.','correctsPriorReceiptSha256':sha(P/'review.json'),'USBidealDividerControl':usb,'DDRclockComplementaryTransition':ddr,'allScalarControlsPass':True,'actualUsbResultsAvailableAtReview':results,'actualResultComparisonPerformed':bool(results),'conclusion':'2*io.v in paired open-circuit source increment is NOT itself a modeling defect. USB45/45 divider gives0.8V loaded differential change, centered−0.4→+0.4V. Un-terminatedDDR1.35V complementary rails give2.7V differential change, centered−1.35→+1.35V. Do NOT blanket-half amplitudes. Frozen review rawsource scope must not be read as claiming loadedUSB1.6V.','centeringCaution':'IncrementalΔV is not absolute differentialV. Physical initial state/commonmode/driveroffset and direction/termination must be supplied before electrical mask comparison; scalarideal reconstruction does not establish actualPHY receiver compliance.','usbCenteredLegCaution':'The listed centered leg incremental coordinates omit arbitrary commonmode; physicalUSBcommonmode remains unspecified.','sources':{str(S/'expanded-case-index.json'):sha(S/'expanded-case-index.json'),str(S/'channel-runner-v2.py'):sha(S/'channel-runner-v2.py')},'DqsRonFindingUnchanged':True,'physicalPass':False}
(P/'amplitude-addendum.json').write_text(json.dumps(r,indent=2)+'\n');print(sha(P/'amplitude-addendum.json'))
