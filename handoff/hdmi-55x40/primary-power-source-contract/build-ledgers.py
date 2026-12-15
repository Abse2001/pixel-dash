#!/usr/bin/env python3
"""Current combined intent capacitor/current allocation; no DC/physical claim."""
import pathlib,json,hashlib,collections,math
p=pathlib.Path(__file__).parent;sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads((p/'source-intent.circuit.json').read_text());sc={q['source_component_id']:q for q in r if q['type']=='source_component'};byname={q['name']:q for q in sc.values()};sp=collections.defaultdict(list);labels={q['subcircuit_connectivity_map_key']:q['name']for q in r if q['type']=='source_net'}
for q in r:
 if q['type']=='source_port':sp[q['source_component_id']].append(q)
net=lambda q:labels.get(q.get('subcircuit_connectivity_map_key'))
parts=lambda n:[q for q in sp[byname[n]['source_component_id']]]
caps=[]
for i,s in sc.items():
 if s['ftype']=='simple_capacitor'and any(net(q)in['CM4_3V3','ADV_LDO_IN']for q in sp[i]):
  mpn=s['manufacturer_part_number'];tol={'CL31B226KPHNNNE':.1,'CL10K106MP8NRWC':.2,'CL05B104KO5NNNC':.1}[mpn]
  caps.append(dict(component=s['name'],sourceComponentId=i,mpn=mpn,nominalFarad=s['capacitance'],upperInitialTolerance=tol,sourcePortNets=[dict(id=q['source_port_id'],pin=q['pin_number'],net=net(q))for q in sp[i]],afterInputBeadConservativelyCounted=any(net(q)=='ADV_LDO_IN'for q in sp[i])))
assert len(caps)==11
assert {q['component']for q in caps}=={'C_RAW_62913_OUT_'+i for i in 'ABCD'}|{'C_ADV_1V8_IN_A','C_ADV_1V8_IN_B'}|{'C_ISO_A'+str(i)for i in range(5)}
nominal=sum(q['nominalFarad']for q in caps);initial=sum(q['nominalFarad']*(1+q['upperInitialTolerance'])for q in caps);upper=initial*1.15;assert upper<200e-6
carrier_inputs=[s for i,s in sc.items()if s['name'].startswith('C_CARRIER_LDO_IN_')];assert len(carrier_inputs)==6 and all({net(q)for q in parts(s['name'])}=={'VIN_5V','GND'}for s in carrier_inputs)
capledger=dict(kind='COMBINED_PRIMARY_RAW_CAP_LEDGER',sourceIntentSha256=sha((p/'source-intent.circuit.json').read_bytes()),capacitors=caps,totalNominalFarad=nominal,initialToleranceUpperFarad=initial,x7r15PercentTemperatureUpperScreenFarad=upper,requiredMaximumAttachedRawFarad=200e-6,remainingUpperScreenAllowanceFarad=200e-6-upper,converterLocalEffectiveMinimumFarad=40e-6,localFour22uSensitivityFarad=4*11.584653732180005e-6,sourceRequirementSingleLc40To200MicroF=True,sixCarrierLdoInputCapsOnVin5Excluded=True,ldoOutputAndSetCapsNotPassivelyAddedToRaw=True,allUnknownOrAddedRawCapsRequireLedgerRevision=True,hotBiasCeffEsrEslAndLoopQualified=False,manufacturingApproval=False)
(p/'raw-cap-ledger.json').write_text(json.dumps(capledger,indent=2)+'\n')
raw=json.loads((p/'inputs/raw-electrical-contract.json').read_text());quiet=json.loads((p/'inputs/quiet-electrical-contract.json').read_text());carrier=json.loads((p/'inputs/carrier-voltage-contract.json').read_text());controls=json.loads((p/'inputs/carrier-controls.json').read_text());prior=json.loads((p/'inputs/prior-source-budget.json').read_text())
vhigh=raw['dcRangeV'][1]+raw['requiredMeasuredDynamicExcursionV'];starhi=quiet['rawHighV']
adv_bleed=starhi/(1500*(1-.0045))
sense=4*starhi/(26000*(1-.0015));output=.270+adv_bleed+sense;assert output<.272
quiet_in=.272+.025+.000102
pull=vhigh/(10000*(1-.0045-.02/10000));fb=vhigh/(41200*(1-.0045-.02/10000))+70e-9
loads=[dict(role='quietLdoInput',point='FB_ADV_INPUT.pin1',amps=quiet_in,componentsIncluded=['270mA receiver+AVCVCCB envelope','bleeder1k5','four1v8senseDividers','25mAgroundAllowance','102uASETsource'],groundAllowanceNotGuaranteedAtThisLoad=True),dict(role='AVC_VCCA_AllFiveSuppliesPlusA1DIR',pointCandidates=['U_VIDEO_ISO.'+q for q in['B4','D4','H4','L4','N4']],amps=.040,includesDirA1LeakageAndInternalDynamic=True,allocationNotVendorGuaranteed=True,requiresFiveWorstSinglePinDistributionCases=True),dict(role='hardwareOePullupWorstLow',point='R_VIDEO_OE.pin1',amps=pull),dict(role='pgPullupWorstAssertedLow',point='R_VIDEO_PG_UP.pin1',amps=pull,pulldownCurrentNotDoubleCounted=True),dict(role='rawFeedbackDivider',point='R_RAW_62913_UP.pin1',amps=fb),dict(role='rawPgSenseAllowance',point='U_VIDEO_PG_A.pin15',amps=7e-6,notGuaranteedInputCurrent=True),dict(role='converterVoAndOtherSenseAllowance',point='U_RAW_62913.pin3',amps=100e-6,thirtyMicroATableIsOnlyAtVo1v2=True)]
subtotal=sum(q['amps']for q in loads);reserve=.340-subtotal;assert reserve>0
loads.append(dict(role='unallocatedRawEngineeringReserve',point='FB_ADV_INPUT.pin1',amps=reserve,stressAtUpstreamRawPadNotExtraDownstreamLdoCurrent=True,notFictitiousComponentOrRetiredDischargeLoad=True))
inrush=quiet['maximumTotalStarCapacitanceRequiredFarad']*102e-6/quiet['csetRequiredMinimumFarad'];owncharge=raw['maximumRawCapacitorChargingCurrentA'];peak=.340+inrush+.010+owncharge
assert quiet_in+inrush<.375
inductorRipple=raw['conditionalInterfaceRangeV'][0]*(1-raw['conditionalInterfaceRangeV'][0]/5.5)/(1.54e-6*1.98e6);sat=(peak+inductorRipple/2)*1.2;assert sat<2.4
pre3=.005+3.45/(48200*(1-.0018));carrier_in=.216+pre3+carrier['maximumBleederA']+.050+.000101
io=controls['screens'][-1];source_low=carrier['caseScreens'][-1]['sourceLowV'];source_high=carrier['caseScreens'][-1]['sourceHighV']
ledger=dict(kind='COMBINED_PRIMARY_ENGINEERING_CURRENT_ALLOCATIONS_NOT_DC_PASS',sourceIntentSha256=sha((p/'source-intent.circuit.json').read_bytes()),rawSourceEndpoint='L_RAW_62913.pin2',rawLoads=loads,rawSteadyEngineeringA=.340,rawMeasuredEfficiencyRequiredMinimum=.85,efficiencyIncludesControllerInputQuiescentLosses=True,quietOutputCalculatedA=output,quietOutputRoundedBudgetA=.272,quietInputBudgetA=quiet_in,quietStartupCapChargeModelA=inrush,quietInputStartupA=quiet_in+inrush,quietInputRequiredLimitA=.375,rawOwnCapChargingModelA=owncharge,extra10mASensitivityA=.010,rawWorstSimultaneousPlanningPeakA=peak,requiredInductorSaturationAt20PercentA=sat,referenceTfmSaturationCriterionA=2.4,hotInductanceAndCurrentNotQualified=True,rawGpioFeedUnchangedAndNotIncluded=True,oldDischargeInverterAndEnablePullupLoadsRetiredNotCounted=True,oldLegacyRawFeedbackNotCounted=True,carrierPreLimiterAdv3AndMonitorAllocationA=pre3,adv3Device5mAIsEngineeringAllowanceNotVendorMaximum=True,carrierInputBudgetA=carrier_in,carrierGround50mAIsEngineeringAllowanceNotGuarantee=True,carrierExternalUsableA=.200,carrierPostLimiterInternalBudgetA=.016,carrierLoadSteadyTotalA=.216,carrierLimiterMinimumAndMaximumA=[io['currentLimitMinA'],io['currentLimitMaxA']],carrierReturnBoundA=io['returnBoundA'],carrierOtherReturnBudgetA=.005,eachContactConservativelyBoundByAggregateNotEqualSharing=True,sourcePreLimiterVoltageV=[source_low,source_high],loadedCarrierVoltageV=[carrier['caseScreens'][-1]['loadedCarrierLowV'],source_high],carrierRippleTransientBudgetNotQualified=True,unchangedPmicVdd3v3PlanningEnvelopeA=prior['pmicVdd3v3BankTotalEnvelopeA'],bank250mAIncludesDriverStrapSubloads=True,additionalBootstrapDoubleCountNotApplied=True,pmicFullLoadVoltageAndThermalStillConditional=True,enableDependency='PMICVDD3V3->R_GPIO_3V3->GPIO_IO->RAW_EN; noRAW->GPIOfeedback',rawCapLedgerSha256=sha((p/'raw-cap-ledger.json').read_bytes()),fullNativeDcPassed=False,physicalPass=False,manufacturingApproval=False)
(p/'load-ledger.json').write_text(json.dumps(ledger,indent=2)+'\n')
mapping={}
for i,s in sc.items():mapping[s['name']]=dict(sourceComponentId=i,mpn=s.get('manufacturer_part_number'),pins={str(q['pin_number']):dict(sourcePortId=q['source_port_id'],authoredName=q['name'],net=net(q))for q in sp[i]})
(p/'source-binding-map.json').write_text(json.dumps(dict(kind='SOURCE_BINDING_ONLY_NO_PHYSICAL_SOLVER_PLAN',sourceIntentSha256=sha((p/'source-intent.circuit.json').read_bytes()),components=mapping,notUsableAsCanonicalPlacedDcPlan=True,manufacturingApproval=False),separators=(',',':'))+'\n')
print(json.dumps(dict(rawNominalMicroF=nominal*1e6,rawUpperScreenMicroF=upper*1e6,rawSteadyA=.340,rawPeakA=peak,quietInputStartupA=quiet_in+inrush,carrierPreLimiterAdv3A=pre3)))
