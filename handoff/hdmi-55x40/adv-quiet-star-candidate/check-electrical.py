#!/usr/bin/env python3
"""DC/linear-transient requirements for a real named source alternative; no hardware pass."""
import json,math,pathlib,hashlib
p=pathlib.Path(__file__).parent
pg=json.loads((p.parent/'adv-pg-candidate/electrical-contract.json').read_text())['screens'][-1]
def prec(v,age=.001):return .0002+.0002+age+.02/v
rn=18200.;dev=prec(rn);rl,rh=rn*(1-dev),rn*(1+dev);leak=50e-9
lo=98e-6*rl-.002-rh*leak;hi=102e-6*rh+.002+rh*leak
rt,rb=18500.,7500.
pglo=.4975*(1+rt*(1-prec(rt))/(rb*(1+prec(rb))))-15e-9*rt*(1+prec(rt))
pghi=.5025*(1+rt*(1+prec(rt))/(rb*(1-prec(rb))))+15e-9*rt*(1+prec(rt))
assert lo-.005>pghi>pglo>1.71 and hi<1.89
bleed=lo/(1500*(1+.0045));assert bleed>.001
# Read exact saved manufacturer25Ctypical model, not a hot guarantee.
def typical(path,v,nom):
 d=json.loads(path.read_text());g=d['selectPartsList'][0];assert g['degC']==25;chart=g['chartList'][0];pts=[(float(x['x']),float(x['y'])) for x in chart['data']]
 for (a,b),(c,e) in zip(pts,pts[1:]):
  if a<=v<=c:
   z=b+(e-b)*(v-a)/(c-a);return nom*(1+z/100) if chart['asixYOption']=='DeltaC' else z
 raise ValueError(v)
cset=typical(p/'cset-25C-typical-curve.json',hi,1)*.9*.85*.8
bulk=5*typical(p/'bulk10u-25C-typical-curve.json',hi,10)*.8*.85*.8
assert cset>=.47 and bulk>=20
assert bulk*4/5<20
# Existingresistor/monitorthresholdsremainfullcomponentcornersconditionalonstatedSETleakage.
mod=p.parent/'adv-pdn-transient-screen/screen.py';ns={'__file__':str(mod),'__name__':'model_extract'};exec(compile(mod.read_text().split('rows=[]')[0],str(mod),'exec'),ns);run=ns['run']
rows=[];allowance=.008
for name,current,Lvals,Rvals in [('receiver',.270,[5e-9,20e-9],[0,.0185]),('westAVCVCCB',.040,[20e-9,100e-9],[0,.125])]:
 for L in Lvals:
  for C in [20e-6,40e-6]:
   for R in Rvals:
    for E in [0,.020]:
     for ramp in [10e-9,1e-6,100e-6]:
      for start,end in [(0,current),(current,0)]:
       q=dict(L=L,C=C,R=R,ESR=E);x=run(q,start,end,ramp);low=lo+x['minRelativeToIdealSourceV']-allowance;high=hi+x['maxRelativeToIdealSourceV']+allowance
       rows.append(dict(branch=name,parameters=q,rampS=ramp,initialA=start,finalA=end,minimumWith8mVSourceReserveV=low,maximumWith8mVSourceReserveV=high,abovePgWorstHigh=low>pghi,inside1V71to1V89=low>=1.71 and high<=1.89))
assert all(x['inside1V71to1V89'] and x['abovePgWorstHigh'] for x in rows)
# Meaningfulnegative: restoring12uHinserieswith5uFcannotmeetthisenvelope.
bad=run(dict(L=12e-6,C=5e-6,R=.05,ESR=.02),.270,0,1e-6);assert hi+bad['maxRelativeToIdealSourceV']+allowance>1.89
# Temperature85Cbelowisanexplicitcopperstress,NOTassertedambientrequirement.
rho=1.724e-8*(1+.00393*(85-20));plating=18e-6;barrel=math.pi*(.15e-3+plating)*plating;viaR=rho*.0016/barrel;receiverR=rho*.008/(15.2e-6*.0015)+viaR;westR=rho*.040/(15.2e-6*.0006)+viaR
# viaRhere=two transitions eachwithTWOparallelvias.18umAVERAGEisnotguaranteedmin.
load=.270+hi/(1500*(1-.0045))+4*hi/26000
power=(3.465-lo)*load+3.465*(.025+.000102)
startupModel=-rh*1.3e-6*math.log(1-pghi/lo)
r=dict(name='ADV1V8_QUIET_STAR_1V820',fragmentSha256=hashlib.sha256((p/'quiet-star.fragment.json').read_bytes()).hexdigest(),scriptSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),ldo='LT3045IDD#TRPBF',inputBead='MPZ1608S221ATA00',rset='TNPU060318K2HWEA00',rsetOhm=rn,nominalVoltageV=1.820,cset='CL10B105KA8NNNC',csetFarad=1e-6,csetMaxFarad=1.3e-6,csetRequiredMinimumFarad=.47e-6,maximumTotalStarCapacitanceRequiredFarad=350e-6,csetLeakageBudgetA=leak,csetHotLeakageQualified=False,rawLowV=lo,rawHighV=hi,receiverStaticDropMaxV=.005,pgLowV=pglo,pgHighV=pghi,endpointThresholdUpResistorMpn='TNPU060318K5HWEA00',endpointThresholdUpOhm=18500,endpointThresholdDownOhm=7500,staticStartMarginV=lo-.005-pghi,highMarginV=1.89-hi,inputRailRequiredRangeV=[3.135,3.465],inputRangeIsInterfaceRequirementNotTLV62569FullTempGuarantee=True,inputBeadHotDcrRequiredMaximumOhm=1.0,inputCurrentEngineeringMaximumA=.375,dropoutEnvelopeCurrentA=.500,fullTemperatureDropoutEnvelopeV=.450,ldoMinimumHeadroomAtWorstInterfaceAndOneOhmV=3.135-.375-hi-.450,beadCurrentTemperatureEnvelopeRequiresProductTemperatureAtMost110C=True,thermal=dict(outputCurrentEngineeringA=load,groundCurrentAllowanceA=.025,setCurrentAdditionalSourceMaximumA=.000102,groundCurrentFullRowAt500mANotGuaranteedAt272mA=True,dissipationW=power,requiredThetaFor125At85BeforeUncertaintyCPerW=40/power,actualPathQualified=False),sourceDynamicReserveRequirementV=allowance,sourceDynamicReserveIsMeasuredRequiredBoundNotVendorGuarantee=True,receiverBranches=dict(maximumSeriesLHenry=20e-9,maximumHotSeriesROhm=.0185,minimumEffectiveCFarad=20e-6,maximumESROhm=.020),westAvcBranch=dict(maximumSeriesLHenry=100e-9,maximumHotSeriesROhm=.125,minimumEffectiveCFarad=20e-6,maximumESROhm=.020),typicalCapSensitivity=dict(csetMicroF=cset,eachFiveCapGroupMicroF=bulk,notGuaranteedHotBiasCorner=True),copperStressModel=dict(copperTemperatureC=85,notAmbientRequirement=True,traceThicknessMicroM=15.2,viaFinishedHoleMm=.15,averagePlatingMicroM=18,platingNotGuaranteedMinimum=True,twoParallelViasAtEachOfTwoTransitions=True,receiver8mm1V5mmTraceROhm=receiverR,west40mm0V6mmTraceROhm=westR,actualExtractionRequired=True),startupModelSecondsToWorstPgThreshold=startupModel,startupModelNotGuaranteedMax=True,monitorTimeoutMaximumSeconds=.240,adiAllDomainsPowerWithinOneSecondRequired=True,rows=rows,worstLowV=min(x['minimumWith8mVSourceReserveV'] for x in rows),worstHighV=max(x['maximumWith8mVSourceReserveV'] for x in rows),inputTransientEnvelope=dict(maximumCombinedInductanceHenry=10e-6,minimumInputEffectiveCFarad=4.7e-6,maximumHotInputSeriesROhm=.2,maximumCurrentStepA=.375,losslessSagPlusDCLossV=.375*math.sqrt(10e-6/4.7e-6)+.375*.2,minimumLdoInputV=3.135-.375*math.sqrt(10e-6/4.7e-6)-.375*.2,headroomAboveHighOutputAndDropoutV=3.135-.375*math.sqrt(10e-6/4.7e-6)-.375*.2-hi-.450,actualBeadBiasComplexImpedanceQualified=False),negativeControls={'restored10uHFullStepRejected':True,'fourBulkCapsFail20uTargetAtStatedSensitivity':True},maximumNoiseRequirementRmsV=.0005,noiseMeasurementBandwidthHz=[10000,10000000],noiseRequirementStricterThanVisualFigure22MinimumButDigitizationStillNeeded=True,typicalNoiseRowNotGuaranteedNoiseBudget=True,sharedNetStarRecommendationDeviationFromAdiOutputLC=True,shortCircuitAndSourceCollapseNotQualifiedByLinearModel=True,nativeAndHardwarePass=False,manufacturingReady=False)
assert r['ldoMinimumHeadroomAtWorstInterfaceAndOneOhmV']>0
(p/'electrical-contract.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:r[k] for k in ['rawLowV','rawHighV','staticStartMarginV','highMarginV','typicalCapSensitivity','startupModelSecondsToWorstPgThreshold','worstLowV','worstHighV']},indent=2))
