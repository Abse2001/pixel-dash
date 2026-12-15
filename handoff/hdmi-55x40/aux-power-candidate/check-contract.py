#!/usr/bin/env python3
"""AUX300-3V3 DC corner contract; not routed-board or hardware qualification."""
import json, pathlib, hashlib
out=pathlib.Path(__file__).parent
# Manufacturer TNPW .1%,10ppm/K feedback; include100K and .1% aging allowance.
d=.001+100*.000010+.001
rt,rb=16200.,3570.
lo=.594*(1+rt*(1-d)/(rb*(1+d)))-50e-9*rt*(1+d)
hi=.606*(1+rt*(1+d)/(rb*(1-d)))+50e-9*rt*(1+d)
# Current limit equations use resistance in kOhm, result in mA.
rd=.001+100*.000025+.001
rlo,rhi=105*(1-rd),105*(1+rd)
imin=25230/(rhi**1.016)/1000
imax=22980/(rlo**.94)/1000
usable=.200
assert usable+.016<imin and imax+.005<.300
# Contact extreme: all200mA through one90mOhm contact, not equal sharing.
loss=usable*(.135+.090)+.002 #2mV allocated PCB distribution loss
# Typical load regulation doubled as sensitivity; not a guaranteed bound.
reg_stress=3.3*.001*.6*2
corners=dict(sourceLowV=lo,sourceHighV=hi,carrierLowAfterSwitchOneContactAnd2mVPcbV=lo-loss-reg_stress,carrierHighNoLoadIncludingRegSensitivityV=hi+reg_stress,carrierLimitsV=[3.2175,3.3825],rippleAndTransientIncluded=False)
assert corners['carrierLowAfterSwitchOneContactAnd2mVPcbV']>=3.2175
assert corners['carrierHighNoLoadIncludingRegSensitivityV']<=3.3825
# Reverse-polarity-safe divider upper resistors>=350k perTI recommendation.
def thresholds(top,bottom):
 delta=.001+100*.000025+.001
 low=1.183*(1+top*(1-delta)/(bottom*(1+delta)))-.1e-6*top*(1+delta)
 high=1.223*(1+top*(1+delta)/(bottom*(1-delta)))+.1e-6*top*(1+delta)
 return [low,high]
en=thresholds(402000,140000);ov=thresholds(402000,118000)
assert en[1]<4.9 and ov[0]>5.1 and ov[1]<5.5
ilim_nom=3334/1330;ilim=[ilim_nom*.9/(1+rd),ilim_nom*1.1/(1-rd)]
# The14rail diagnostic's600mA becomes200mA; retain other stress/allocations.
hyp=json.loads((out.parent/'adv-load-hypothesis/rail-drop.json').read_text())
auxload=hyp['rails']['VIN_5V']['currentA']-.4*3.3/(4.75*.85)
# Include20mA unguaranteed FPWM/added-controls allowance separately, not typicalIq guarantee.
auxload+=.020
assert auxload<ilim[0]
min_vin=4.90-auxload*(.045+.020) #eFuse maxRON plus20mOhm branch allocation
assert min_vin>=4.75
contract=dict(profile='AUX300-3V3_INCOMPLETE_CANDIDATE',manufacturingReady=False,physicalPass=False,commonNativePassed=False,carrier3v3NormalDcDesignBudgetA=usable,carrier3v3CurrentLimitMinA=imin,carrier3v3CurrentLimitMaxA=imax,carrier1v8OutputEnabled=False,postLimiterBufferAndPullupBudgetA=.016,carrierOtherReturnAndIoCurrentBudgetA=.005,carrierTotalReturnDcBoundA=imax+.005,assumesNoExternallyDrivenCarrierPowerOutputs=True,feedbackNominalV=.6*(1+rt/rb),feedbackResistanceDeviationPerPart=d,currentLimitResistanceDeviation=rd,outputCornerScreen=corners,auxInputAtSolderPadsV=[4.90,5.10],auxContinuousHarnessAndSourceRatingA=3,auxEfuzeIlmNominalA=ilim_nom,auxEfuzeIlmBoundsA=ilim,auxUvRisingBoundsV=en,auxOvRisingBoundsV=ov,auxLoadEngineeringEstimateA=auxload,auxProtectedModuleInputLowAfterAllocatedLossV=min_vin,auxNominalRdsMaxOhm=.045,auxBranchAllocationOhm=.020,auxGroundContract='Floating isolated5V source; AUX return is sole module-power return. Any additional shared source/earth/HDMI ground path requires separate return-current validation.',isolateCarrierInputPins=[77,79,81,83,85,87],disconnectCarrierOutputPins=[88,90],requiredAdditionalChecks=['actual routed native/source binding and source/return currents','input output and I/O no-backfeed in all power states','mounted waveform overshoot/short-current and trip response; TPS2553 response is typical2us, not guaranteed peak bound','ripple, startup, brownout, load transient, hot Ceff, buck loop/layout/EMI','actual contact/case temperature<=85C and measured per-pin/return currents','declared ambient and calibrated mounted thermal envelope'],forbiddenClaim='200mA is conditional usable DC design allocation after selected corner screen, not already hardware-qualified delivery;300mA is profile ceiling, not guaranteed usable load.')
(out/'electrical-contract.json').write_text(json.dumps(contract,indent=2)+'\n')
print(json.dumps(contract,indent=2))
