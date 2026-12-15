#!/usr/bin/env python3
"""Pinned full-temperature DC and explicitly conditional switching envelope."""
import pathlib,json,hashlib,math
p=pathlib.Path(__file__).parent
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
ru,rd=54200.,12000.
# TNPW e3 .1% initial +25ppm/K*100K +.1% endurance +20mohm absolute.
du=.001+.0025+.001+.02/ru;dd=.001+.0025+.001+.02/rd
lo=.594*(1+ru*(1-du)/(rd*(1+dd)))-50e-9*ru*(1+du)
hi=.606*(1+ru*(1+du)/(rd*(1-dd)))+50e-9*ru*(1+du)
dynamic=.075;low=lo-dynamic;high=hi+dynamic
assert low>=3.135 and high<=3.465
budget_path=p.parent/'adv-quiet-star-candidate/source-budget-delta.json'
budget=json.loads(budget_path.read_text());steady=budget['rawBuckOutputEngineeringA'];peak=budget['rawBuckPeakDuringFullLoadAndCapChargeEngineeringA']
rows=[]
for freq in [2.2e6,1.8e6,1.5e6,1.0e6]:
 L=.47e-6*.7;vin=5.5;vout=low;ripple=vout*(1-vout/vin)/(L*freq);pk=peak+.01+ripple/2
 rows.append(dict(frequencyHz=freq,frequencyIsSensitivityNotGuaranteedMinimum=True,ripplePeakToPeakA=ripple,peakInductorA=pk,minimumHighSideCurrentLimitA=1.7,belowMinimumCurrentLimit=pk<1.7,inductorRecommendedSaturationA=pk*1.3,idealCapRippleV=ripple/(8*freq*10e-6)))
# Derive frequency floor at worst peak load, not an invented vendor guarantee.
f_required=low*(1-low/5.5)/(.47e-6*.7*2*(1.7-peak-.01))
assert rows[1]['belowMinimumCurrentLimit'] and not rows[2]['belowMinimumCurrentLimit']
# A non-A PFM part cannot borrow the PWM feedback row while lightly loaded.
negative=dict(nonAAtLightLoadCannotUsePwmOnlyCorner=True,oneMicroHenryNotMarkedSupportedInTable8_3=True,oneMHzSensitivityExceedsMinimumCurrentLimit=not rows[3]['belowMinimumCurrentLimit'],oldCarrierCoupledVoltageProofNotReused=True)
out=dict(name='INTERNAL_RAW_TPS62824A_3V310',fragmentSha256=sha(p/'internal-raw.fragment.json'),scriptSha256=sha(pathlib.Path(__file__)),loadScenarioSha256=sha(budget_path),primary={'tiPdfSha256':'8a309f2a40486a380242d3f178eb4bda3ef4dca3deca647fa82f763d14866f63','tdkPdfSha256':'a3db8c72774e66d2f5cfd9ed97006471e9fe83e6d46f9dc9b46b2f65d512d953','ffSamsungPdfSha256':'fb290da6117f2c20e88778b0c294f80e59ce395cce908c353a79a2c1d7a2552f'},mpn='TPS62824ADMQR',continuousOutputRatingA=1,notTwoAmpPart=True,forcedPwm=True,fullTempFeedbackV=[.594,.606],junctionRangeC=[-40,125],inputOperatingRangeV=[2.4,5.5],feedbackLeakMaxA=50e-9,upperOhm=ru,lowerOhm=rd,nominalV=.6*(1+ru/rd),resistorDeviation=[du,dd],endurance8000hBasisNotArbitraryLifetime=True,dcLowV=lo,dcHighV=hi,requiredDynamicExcursionV=dynamic,dynamicBoundIsRequiredMeasurementNotVendorGuarantee=True,totalRequiredRangeV=[low,high],interfaceRequiredV=[3.135,3.465],rawPgRisingMaximumV=3.119,minimumConditionalPgMarginV=low-3.119,steadyAllowanceA=steady,startupAllowanceA=peak,additional10mASensitivityPeakA=peak+.01,capacitance=dict(inputNominalMicroF=22,outputNominalMicroF=22,minimumEffectiveInputMicroF=3,minimumEffectiveOutputMicroF=10,matrixRecommendedNominalInductorMicroH=.47,matrixRecommendedNominalOutputMicroF=22,anticipatedEffectiveInductanceMicroH=[.329,.564],anticipatedMatrixCapacitanceMicroF=[14.3,26.4],below14u3CeffRequiresExplicitStabilityQualification=True,guaranteedHotBiasedCeff=False),feedforward=dict(capacitanceFarad=1e-9,bottomResistanceOhm=rd,formula='Cff=12us/Rbottom',nominalTimeConstantSeconds=rd*1e-9),switchingRows=rows,requiredFrequencyForCurrentLimitAtGivenStressHz=f_required,frequencyGuaranteedMinimumAvailable=False,fpwmQuiescent8mATypicalOnly=True,efficiency85PercentIsAcceptanceRequirementNotGuarantee=True,thermalActualPathQualified=False,requiredOverallEfficiencyMinimum=.85,thermalAtPeakWithRequiredEfficiency=dict(maximumLossW=high*(peak+.01)*(1/.85-1),jedecThetaCperW=129.5,evmThetaCperW=71.4,notActualMountedPath=True,ambient85IsPreservedStressNotUserRequirement=True),activeDischarge75mAMinOnlyAtSwPoint0p4V=True,autonomousReverseCurrentProtectionNotEstablished=True,enableRailRampAndCollapseCaptureRequired=True,negativeControls=negative,physicalPass=False,manufacturingApproval=False)
(p/'electrical-contract.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
