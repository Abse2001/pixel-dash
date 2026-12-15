#!/usr/bin/env python3
"""Conditional RC/current-limit/PG design requirements, not native or bench proof."""
import argparse,hashlib,json,math
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('carrier_contract',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
raw=a.carrier_contract.read_bytes();assert hashlib.sha256(raw).hexdigest()=='18630a4f3c321c8c6d0c018436756416fc9e74bde03061e236c386efcb3a45de'
carrier=json.loads(raw)['caseScreens'][1];lo=carrier['sourceLowV'];hi=carrier['sourceHighV']
def prec(r,age=.001):return .0002+2e-6*100+age+.02/r
def standard(r):return .001+25e-6*100+.001+.02/r
rt,rb=40200.,7500.
#2ppm is unavailable at40K2 in the reviewed TNPU0603 range; preserve5ppm.
dt=.0002+5e-6*100+.001+.02/rt;db=prec(rb)
pglo=.4975*(1+rt*(1-dt)/(rb*(1+db)))-15e-9*rt*(1+dt)
pghi=.5025*(1+rt*(1+dt)/(rb*(1-db)))+15e-9*rt*(1+dt)
rdlo,rdhi=10*(1-standard(10)),10*(1+standard(10))
ilimpairs=[(19100,standard(19100)),(100,standard(100))]
ilimrlo=sum(v*(1-d)for v,d in ilimpairs);ilimrhi=sum(v*(1+d)for v,d in ilimpairs)
# Manufacturer34..66mA is the19.2k fixture, Vdrop=.5V. Scaling by the
# published typical exponent is a sensitivity, not a new guaranteed row.
imin=.034*(19200/ilimrhi)**1.072;imax=.066*(19200/ilimrlo)**1.072
required_fault_limit=.070;assert imax<required_fault_limit
divider=3.45/(rt*(1-dt)+rb*(1-db));i=.005+divider
ron_requirement=.116 # explicit engineering maximum required at actual rail/load
route_r_requirement=.020
dynamic_reserve=.008
additional_dc_reserve=.002
outputlo=lo-(rdhi+ron_requirement+route_r_requirement)*i-dynamic_reserve-additional_dc_reserve
outputhi=hi+dynamic_reserve
assert 3.15<pglo<pghi<outputlo<outputhi<3.45
clo,chi=.5e-6,12e-6
timeconstant_max=(rdhi+ron_requirement+route_r_requirement)*chi
startup_to_pg=-timeconstant_max*math.log(1-pghi/(lo-(rdhi+ron_requirement+route_r_requirement)*i))
resistor_fault=required_fault_limit**2*rdhi
# General operation gives an8000h row; advanced has no8000h value.
# Require measured local ambient≤100C and actual film≤125C, includingfault.
resistor_allowed100=.140*(125-100)/(125-70)
assert resistor_fault<resistor_allowed100
switch_fault=hi*required_fault_limit
attenuation=1/math.sqrt(1+(2*math.pi*1.98e6*rdlo*clo)**2)
controls={
 'old40700UpFailsNewFilteredLow':.5025*(1+40700*(1+(.0002+.0005+.001+.02/40700))/(rb*(1-db)))+15e-9*40700*(1+(.0002+.0005+.001+.02/40700))>outputlo,
 'unlimitedSeries0402FaultExceedsP70':hi**2/rdlo>.130,
 '66mARowIsNot5mAReceiverBudget':.066>.005,
 'noSourceMarginIfReceiverBudgetRaisedTo20mA':lo-(rdhi+ron_requirement+route_r_requirement)*(.020+divider)-dynamic_reserve-additional_dc_reserve<3.15,
 'wrong500mADeviceCannotUse50mAFixture':.500>.070}
assert all(controls.values())
out=dict(scope=__doc__,producerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
 carrierContractSha256=hashlib.sha256(raw).hexdigest(),preLimiterSourceV=[lo,hi],
 sourceAndOutputRequirements=dict(receiverAllocationA=.005,pgDividerMaximumA=divider,
   additionalPreFilterInputCurrentReserveA=.001,
   additionalReserveIncludesIqProgrammingAndLeakageButMustBeVerified=True,
   carrierLdoIncrementalDissipationAt1mAReserveW=(5.10-lo)*.001,
   minimumEffectiveOutputCF=clo,maximumEffectiveOutputCF=chi,
   addedSeriesResistorOhm=[rdlo,rdhi],switchRonRequiredMaximumOhm=ron_requirement,
   routeResistanceRequiredMaximumOhm=route_r_requirement,
   additionalDcReserveV=additional_dc_reserve,dynamicReserveRequiredV=dynamic_reserve,
   outputV=[outputlo,outputhi],pgThresholdV=[pglo,pghi],minimumPgReleaseMarginV=outputlo-pghi),
 ilim=dict(exactNominalSeriesOhm=[19100,100],resistorCornerOhm=[ilimrlo,ilimrhi],
   tableFixtureRohm=19200,tableFixtureVdropV=.5,tableGuaranteedA=[.034,.066],
   fixtureInputRangeV=[1.8,5.5],fixtureTemperatureC=[-40,125],
   scaledByTypicalExponentSensitivityA=[imin,imax],requiredActualMaximumA=required_fault_limit,
   requiredActualMinimumA=.030,actualLimitsQualified=False,
   currentLimitResponse5usTypicalNotGuaranteedMaximum=True),
 rc=dict(inductorRemoved=True,idealRcHasNoLcRinging=True,maximumTimeConstantS=timeconstant_max,
   idealStepTimeToWorstPgS=startup_to_pg,sourceAndSwitchRampNotBoundedByThisTime=True,
   ideal1p98MHzAttenuationAtMinimumC=attenuation,
   capEsrEslAndActualRfNoiseMustBeMeasured=True),
 faultThermal=dict(resistorAt70mA_W=resistor_fault,resistor100CAmbientGeneralEnvelopeW=resistor_allowed100,
   resistorLocalAmbientRequiredMaximumC=100,resistorFilmRequiredMaximumC=125,
   eightThousandHourGeneralDriftSensitivityUsed=True,advancedMode8000hDriftNotInvented=True,
   switchDissipationAt70mA_W=switch_fault,
   requiredThetaFor150JunctionAtHypothetical85AmbientCPerW=(150-85)/switch_fault,
   vendorReferenceWcspThetaCPerW=135.8,actualThetaUnknown=True,
   shortDetectionExcursionResponseAndPulseDurationRemainToVerify=True,
   noUseOfTypicalShutdownThresholdAsGuaranteedProtection=True),
 integration=dict(retireL_ADV_3Once=True,retainC_ADV_3AndEndpoint100nF=True,
   pgUpChangesTo='TNPU0603 40K2 0.02% T-50 ET1 e3',pgDownUnchanged=True,
   exactDevice='TPS22950YBHR',forbiddenLowCurrentSubstitutions=['TPS22950LYBHR','TPS22950CDDCR'],
   enableTiedToOwnPreLimiterInput=True,rawBuckNeverUsedAsReceiver3VSource=True,
   physicalDownstreamPgSenseStillRequired=True),negativeControls=controls,
 limits=['This is a proposed conditional interface, not a universal guarantee or release result',
   '34..66mA current row is Vdrop=.5V; verify actual lowdrop/fault/Rtolerance corners',
   '116mOhm Ron is a conservative requirement, not an invented guarantee across arbitrary input/load',
   '5mA receiver allocation, effective C, source reserves, theta and short response need final hardware evidence',
   'Actual native copper/source/DRC/CAM and assembly gates must be rerun after explicit adoption'],
 nativeAdopted=False,manufacturingHold=True)
a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'outputV':[outputlo,outputhi],'pgV':[pglo,pghi],'pgMarginV':outputlo-pghi,'controls':controls}))
