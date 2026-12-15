#!/usr/bin/env python3
"""Source budget diagnostic; explicitly not a routed current/thermal solution."""
import pathlib,json,hashlib
p=pathlib.Path(__file__).parent
oldpath=p/'archived-adv-load-hypothesis.json';oldrawbytes=oldpath.read_bytes();assert hashlib.sha256(oldrawbytes).hexdigest()=='1e5a67170a765d57dc19ecc315934f2b76be07b55e906709b5c2e1ec72814b1a';old=json.loads(oldrawbytes)
ldo=json.loads((p/'voltage-thermal-contract.json').read_text())
controls=json.loads((p/'control-replay.json').read_text())['screens'][-1]
oldraw=old['rails']['CM4_3V3']['currentA']*3.3/(4.75*.85)
# Retain all old upstream stress except explicitly replaced rawbuck input and
# the retired HDMI3V3 input allocation; move its5mA load to rawbuck instead.
preserved=old['rails']['VIN_5V']['currentA']-oldraw-.006
rawloads={'ADV1V8output':.270,'ADV1V8divider':1.89/(35800*(1-.0045)),
 'ADV1V8groundAllowance':.001,'ADV3V3domainAllowance':.005,
 'carrierDischargeInverterAllowance':.001,'rawFeedbackActualHighCorner':3.465/(19800*(1-.01)),
 'enablePullupAllowance':.00004}
rawoutput=sum(rawloads.values())
# Old raw buck's high output3.465V and85% engineering efficiency allowance.
rawinput=rawoutput*3.465/(4.75*.85)
carrierinput=.216+ldo['maximumBleederA']+.050+.000101
total=preserved+rawinput+carrierinput
inputlow=4.9-total*(.045+.020)
assert total<controls['auxInputLimitA'][0] and inputlow>=4.75
headroom=inputlow-ldo['caseScreens'][-1]['sourceHighV']
result=dict(kind='HYPOTHETICAL_LT3041_AUX_SOURCE_BUDGET_NOT_NATIVE_DC',
 oldHypothesisReceiptSha256=hashlib.sha256(oldpath.read_bytes()).hexdigest(),
 source='J_AUX_WIRE through TPS259470L; original six carrier inputs isolated',
 oldUpstreamVinStressPreservedA=preserved,rawBuckOutputLoadsA=rawloads,
 rawBuckOutputTotalA=rawoutput,rawBuckInputAllowanceA=rawinput,
 rawBuckEfficiencyEngineeringAllowance=.85,rawBuckHighOutputScreenV=3.465,
 carrierLdoInputAllowanceA=carrierinput,carrierGroundAllowanceIsNotGuaranteed=True,
 setCurrentSeparatelyAddedConservativelyA=.000101,
 auxiliaryInputTotalEngineeringA=total,auxiliaryInputMinAt4p9VWith65mOhmAllocatedPathV=inputlow,
 carrierLdoMinimumInputToOutputHeadroomV=headroom,
 original250mABankStressPreserved=True,oldAllMsReceiverLoadsNotReintroduced=True,
 carrierOtherReturnBudgetA=.005,maximumCarrierOutputAndOtherReturnCombinedA=controls['returnBoundA'],
 eachContactConservativelyBoundByAggregateNotEqualSharing=True,
 carrierSourceAndReturnCaptureStillRequired=True,
 assumptions=['16mA post-limiter internal allocation is not guaranteed dynamic maximum',
 '85percent buck efficiency,50mA LT3041 ground current and1mA TLV758 ground current are engineering allowances',
 'Actual copper/contact resistance and source/return current distribution require common-native solver and measurements',
 'No externally powered carrier output and no extra module-power ground loop permitted in this profile'],
 commonNativePass=False,physicalPass=False,manufacturingReady=False)
(p/'source-budget.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
