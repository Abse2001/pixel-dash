#!/usr/bin/env python3
"""Guaranteed-row DC arithmetic and separately conditional thermal screen."""
import json,pathlib,hashlib
p=pathlib.Path(__file__).parent
# MFR order descriptions are authoritative; encoded ordering candidates require
# supplier validation. E192165/167/453 values are real preferred values.
base=[16500.,16700.];trim=45.3
out=[]
for hours,aging,ohms in [(1000,.0005,.01),(8000,.001,.02)]:
 db=[.0002+2e-6*100+aging+ohms/r for r in base]
 dt=.001+25e-6*100+aging+ohms/trim
 loR=sum(r*(1-d) for r,d in zip(base,db))+trim*(1-dt)
 hiR=sum(r*(1+d) for r,d in zip(base,db))+trim*(1+dt)
 low=99e-6*loR-.002-hiR*10e-9;high=101e-6*hiR+.002+hiR*10e-9
 loss=.216*.135+.200*.090+.002
 out.append(dict(enduranceHours=hours,resistorEnduranceTemperatureC=125,resistorTemperatureOffsetK=100,resistanceLowOhm=loR,resistanceHighOhm=hiR,sourceLowV=low,sourceHighV=high,loadedCarrierLowV=low-loss,noLoadCarrierHighV=high,remainingLowMarginMv=(low-loss-3.2175)*1000,remainingHighMarginMv=(3.3825-high)*1000,allocatedLossV=loss,dcCornerPass=low-loss>=3.2175 and high<=3.3825,rippleAndTransientQualified=False))
assert all(x['dcCornerPass'] for x in out)
# Bleeder located PRE-limiter; output-dividerSETcurrent is NOT outputload.
bleed=3010.;bd=.001+.0025+.001+.02/bleed
minimum_bleed=out[1]['sourceLowV']/(bleed*(1+bd));assert minimum_bleed>.001
maximum_bleed=out[1]['sourceHighV']/(bleed*(1-bd))
iout=.200+.016+maximum_bleed
#50mA is deliberately conservative thermal/source allowance equal to maximum
# published1Agroundcurrent row, not a guaranteed216mA specification.
ground_allowance=.050
power=(5.10-out[1]['sourceLowV'])*iout+5.10*ground_allowance
r=dict(candidate='LT3041_CARRIER_AUX300_INCOMPLETE',manufacturingReady=False,physicalPass=False,commonNativePass=False,mpn='LT3041ADE#TRPBF',nominalSetResistanceOhm=sum(base)+trim,nominalOutputV=100e-6*(sum(base)+trim),setCurrentFullRangeMicroA=[99,101],offsetFullRangeV=[-.002,.002],sourceTableIncludesLineLoadTemperature=True,extraTypicalRegulationAdded=False,setNodeExternalLeakageBudgetA=10e-9,setNodeLeakageQualified=False,externalCarrierBudgetA=.200,postLimiterInternalBudgetA=.016,limiterResistanceMaxOhm=.135,singleCarrierContactResistanceMaxOhm=.090,pcbLossAllocatedV=.002,bleederResistanceOhm=bleed,bleederBeforeLimiter=True,minimumBleederA=minimum_bleed,maximumBleederA=maximum_bleed,bleederPartCandidate='TNPW04023K01BEED',caseScreens=out,thermal=dict(inputHighV=5.10,outputCurrentA=iout,groundCurrentEngineeringAllowanceA=ground_allowance,groundCurrentAllowanceIsNotGuaranteedAtThisLoad=True,dissipationEngineeringW=power,referenceVendorBoardThetaCPerW=[34,37],junctionAtHypothetical85CAmbientForReferenceThetaC=[85+power*t for t in [34,37]],requiredEffectiveThetaFor125CAt85CAmbientBeforeMarginCPerW=40/power,actualMountedThetaKnown=False),resistorSources=[dict(description='TNPU0603 16K5 0.02% T-20 ET1 e3',ohm=16500,tolerance=.0002,tcrPerK=2e-6),dict(description='TNPU0603 16K7 0.02% T-20 ET1 e3',ohm=16700,tolerance=.0002,tcrPerK=2e-6),dict(mpn='TNPW040245R3BEED',ohm=45.3,tolerance=.001,tcrPerK=25e-6)],procurementAvailabilityVerified=False,manufacturerResistorOrderDescriptionAllowed=True,reverseProtection='LT3041 functionaldescription explicitly protectsOUTaboveIN forINopen/ground/intermediate; fulltemp/SETloadedreverseleakage maximum NOT established by25C SETopen row.',stabilityRequirements=dict(inputEffectiveCapacitanceMicroF=10,outputEffectiveCapacitanceMicroF=20,outputEsrMaxOhm=.020,outputEslMaxHenry=2e-9,setCapacitanceMaxMicroF=22,hotBiasAgingCeffQualified=False),sourceUrls=['https://www.analog.com/media/en/technical-documentation/data-sheets/lt3041.pdf','https://www.vishay.com/docs/28779/tnpu_e3.pdf','https://www.vishay.com/docs/28758/tnpw_e3.pdf'])
(p/'voltage-thermal-contract.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
