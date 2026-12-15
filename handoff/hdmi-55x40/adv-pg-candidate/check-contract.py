#!/usr/bin/env python3
"""LT3045/rail-monitor DC and logic contract; never a native/hardware pass."""
import json,pathlib,math
p=pathlib.Path(__file__).parent
screens=[]
for hours,age,ohm in [(1000,.0005,.01),(8000,.001,.02)]:
 def precision(v):return .0002+2e-6*100+age+ohm/v
 def trim(v):return .001+25e-6*100+age+ohm/v
 loR=18200*(1-precision(18200))+150*(1-trim(150))
 hiR=18200*(1+precision(18200))+150*(1+trim(150))
 low=98e-6*loR-.002-hiR*10e-9;high=102e-6*hiR+.002+hiR*10e-9
 # Actual proposed monitoring at each filtered1.8 endpoint, not the LDO pin.
 rt,rb=18700.,7500.;dt,db=precision(rt),precision(rb)
 pglo=.4975*(1+rt*(1-dt)/(rb*(1+db)))-15e-9*rt*(1+dt)
 pghi=.5025*(1+rt*(1+dt)/(rb*(1-db)))+15e-9*rt*(1+dt)
 # Receiver3.3 comes from carrierLT3041 PRElimiter, never high-toleranceRAWbuck.
 adv3rt,adv3rb=40700.,7500.
 topdev=.0002+5e-6*100+age+ohm/adv3rt
 botdev=precision(adv3rb)
 adv3pglo=.4975*(1+adv3rt*(1-topdev)/(adv3rb*(1+botdev)))-15e-9*adv3rt*(1+topdev)
 adv3pghi=.5025*(1+adv3rt*(1+topdev)/(adv3rb*(1-botdev)))+15e-9*adv3rt*(1+topdev)
 assert adv3pglo>3.15 and adv3pghi<3.2843241384115-.005
 filtered=low-.019
 bleedlo=low/(1500*(1+trim(1500)))
 assert filtered>pghi and pglo>1.71 and high<1.89 and bleedlo>.001
 screens.append(dict(hours=hours,rawLowV=low,rawHighV=high,allocatedDistributionAndFilterLossV=.019,
  filteredLowV=filtered,filteredPgLowV=pglo,filteredPgHighV=pghi,
  startMarginV=filtered-pghi,pgThresholdAboveAdiMinV=pglo-1.71,
  rawHighBelowAdiMaxV=1.89-high,bleederMinA=bleedlo,
  adv3PgLowV=adv3pglo,adv3PgHighV=adv3pghi,
  adv3FilteredLowV=3.2843241384115-.005,
  inputCornerIncludesFullLineLoadTemperature=True,rippleAndTransientQualified=False))
s=screens[-1]
bleedmax=s['rawHighV']/(1500*(1-trim(1500)))
load=.270+bleedmax+3*1.89/(18700+7500)
power=(3.465-s['rawLowV'])*load+3.465*.025
# Gate LOW uses an actual full-temp VOL row, not a scaled typical value.
switch_current=3.465/(10000*(1-.0045))+5e-6
low_oe=.4+switch_current*4.5+.002
off_oe=3.135-(5e-6+2e-6)*10000*(1+.0045)
buffer_off_oe=3.135-(5e-6+10e-6)*10000*(1+.0045)
sw_r=2200.;sw_dev=.001+.0025+.001+.02/sw_r
sw_drop=(210e-6+5e-6)*sw_r*(1+sw_dev)
assert sw_drop<.6 and 3.087-sw_drop>2
sw_sink=3.465/(sw_r*(1-sw_dev))+5e-6
assert sw_sink<.006
# Two monitor weakpullups max10uAeach;100kPD prevents PGhigh atRAW0.
pg_when_raw0=20e-6/(1/(10000*(1+.0045))+1/(100000*(1+.0045)))
assert low_oe<.8 and min(off_oe,buffer_off_oe)>2 and pg_when_raw0<.45
# RC budget must be measured; AVC Ci and boardparasitics have no guaranteedmax.
rc=10000*(1+.0045)*50e-12
rise_to_vih=-rc*math.log(1-2/off_oe)
# 40us is specifiedONLYat10%overdrive; show why it is not a valid-pixelbound.
fault_time=40e-6+80e-9+rise_to_vih
hold_for_pixel_bound=load*fault_time/(s['filteredLowV']-1.71)
r=dict(candidate='RAW_VCCA_LT3045_QUADMONITOR_TMUX_SOURCE_CONTRACT_NOT_ADOPTED',
 mpns={'advLdo':'LT3045IDD#TRPBF','monitors':['LTC2962HUD#TRPBF','LTC2962HUD#TRPBF'],
       'hostOpenDrain':'SN74LVC1G07DCKR','seriesSwitch':'TMUX1511RSVR'},
 nominalAdvRawV=1.835,advSetResistors=[{'description':'TNPU0603 18K2 0.02% T-20 ET1 e3','ohm':18200},{'mpn':'TNPW0402150RBEED','ohm':150}],
 bleeder={'mpn':'TNPW04021K50BEED','ohm':1500,'locatedBeforeDomainFilters':True},
 fullLineLoadTemperatureSetCurrentA=[98e-6,102e-6],fullRangeOffsetV=[-.002,.002],
 minimumLoadA=.001,outputRatingA=.500,dropoutMaxAt300mAFullTemperatureV=.350,
 inputEffectiveCapacitanceMinimumMicroF=4.7,outputStabilityEffectiveCapacitanceMinimumMicroF=10,
 outputEngineeringHoldCapacitanceTargetMicroF=20,esrMaxOhm=.020,eslMaxHenry=2e-9,
 setExternalLeakageBudgetA=10e-9,setLeakageQualified=False,
 screens=screens,
 thermal={'rawInputHighV':3.465,'outputCurrentEngineeringA':load,'groundCurrentEngineeringAllowanceA':.025,
 'groundCurrentRowIsAt500mA_NotGuaranteedAt271mA':True,'powerW':power,
 'vendorReferenceThetaCPerW':34,'junctionAtHypothetical85CUsingReferenceThetaC':85+34*power,
 'requiredMountedThetaFor125CAt85CBeforeUncertaintyCPerW':40/power,'mountedPathQualified':False},
 gate={'outputLowWorstFromStatedRowsAnd2mVPcbV':low_oe,'outputHighWithSwitchOffOrUnpoweredV':off_oe,
 'outputHighIfHostBufferUnpoweredButSwitchOnV':buffer_off_oe,
 'avcControlVihV':2,'avcControlVilV':.8,'pgNodeAtRaw0WithTwoMaxInternalPullupsV':pg_when_raw0,
 'tmuxControlVihV':1.2,'tmuxControlVilV':.45,'tmuxRonMaxOhm':4.5,
 'tmuxPoweredOffLeakageMaxA':2e-6,'tmuxPoweredOffSignalLimitV':3.6,
 'tmuxControlTransitionMaxNsAtDataSheetFixture':80,'tmuxTestLoadPf':15,
 'tmuxPowerOnMaxUsAt1usSupplyRamp':60,'tmuxPowerOffMaxUsAt1usSupplyRamp':4,
 'hostBufferIoffMaxA':10e-6,'hostBufferSupplyMaxStaticPlusDeltaAllowanceA':.000510,
 'softwareDisablePullupOhm':sw_r,'softwareDisablePullupMpn':'TNPW04022K20BEED',
 'softwareDisablePullupTotalDeviation':sw_dev,
 'hostV17ResetState':'L:highZwithpulldown;resetreleaseL/mode7',
 'hostV17Bank':'VDDSHV3 configured3.3Vonly',
 'hostResetPulldownMaxA':210e-6,'bufferInputLeakageMaxA':5e-6,
 'softwareInputResetWorstDropV':sw_drop,
 'softwareInputAt3p135V':3.135-sw_drop,'softwareInputAtPgMinimum3p087V':3.087-sw_drop,
 'softwareInputVihMarginAtPgMinimumV':3.087-sw_drop-2,
 'softwareEnabledSinkMaxA':sw_sink,'hostVolMaxAtSixMilliampFixtureV':.45,
 'threePointThreeGpioProfileOnly':True,'onePointEightProfileNotAdoptedOrScreened':True,
 'bufferIccMaxTenMicroampOnlyAtInputGroundOr5p5V':True,
 'bufferDeltaIccMax500MicroampOnlyAtInputVccMinus0p6V':True,
 'resetDropBelow0p6VDoesNotCreateUnstatedUniversalAnalogIccGuarantee':True,
 'hostLow0p45VFixtureIsNotExactGroundIccFixture':True,
 'controlQuiescentAndTransitionsStillRequireMeasurement':True,
 'oeRiseEngineeringCapBudgetPf':50,'oeRiseToVihEngineeringSeconds':rise_to_vih,
 'oeCapacitanceAndNonFixtureTimingQualified':False},
 monitors={'vccNet':'VIN_5V','dvccNet':'GND','rdisNet':'VIN_5V','resetOutputs':'WIRED_VIDEO_RAILS_OK',
 'resetPullup':'10k to RAW_CM4_3V3','resetPulldown':'100k to GND',
 'timeout':'RT tiedVIN_5V:160..240ms fulltemp afterallchannelsvalid',
 'fullTemperatureSupplyCurrentMaxEachA':.000210,'fullTemperatureResetLowMaxAt3mAV':.150,
 'inputAdjAccuracyV':[.4975,.5025],'inputAdjLeakageMaxA':15e-9,
 'senseToResetMaxSecondsAtTenPercentOverdrive':40e-6,
 'nearThresholdSenseToResetMaximumEstablished':False,
 'mrPulseMinimumSeconds':150e-9,'mrToResetMaxSeconds':1e-6,
 'channelMap':{'A.V1':'GPIO_IO fixed3.3V−6%:3.087..3.119V',
 'A.V2':'RAW_CM4_3V3 fixed3.3V−6%:3.087..3.119V',
 'A.V3':'ADV_DVDD_1V8 +ADJ18.7k/7.5k','A.V4':'ADV_AVDD_1V8 +ADJ18.7k/7.5k',
 'B.V1':'ADV_PLL_1V8 +ADJ18.7k/7.5k','B.V2':'VIN_5V fixed5V−6%:4.675..4.725V',
 'B.V3':'ADV_3V3 +ADJ40.7k/7.5k','B.V4':'unused +ADJ tiedVCC'},
 'gpioThresholdProtectsActual3VFunctionalEnvelopeNotProject3p135StaticScreen':True},
 shutdown={'normal':'AssertSW_nOEhigh, verifyHWOE>=2V, keepallrailsvalid>=10us beforewithdrawsupplies',
 'normalPowerDownRequiresSourceOrSoftwareCooperation':True,
 'abruptInputRemoval':'TMUX4usoffboundonlyat1usVDDfall/3.6Vsignal/15pFfixture; otherfallratesnotguaranteed',
 'localRailShort':'LTC40usboundstartsONLYafter10percentoverdrive; validpixelsnotguaranteedduringfault',
 'twentyMicroFCapGuaranteesFortyMicrosecondValidPixels':False,
 'effectiveCapRequiredForNaive40usValidPixelBoundMicroF':hold_for_pixel_bound*1e6,
 'absoluteMaximumAndBackfeedSafetyRequiresNativeTransientAudit':True},
 procurementAvailable=False,nativeAdopted=False,physicalPass=False,manufacturingReady=False)
(p/'electrical-contract.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
