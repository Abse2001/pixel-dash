#!/usr/bin/env python3
"""Independent decimal corner calculation; never edits a native circuit."""
import argparse, hashlib, json
from decimal import Decimal as D, getcontext
from pathlib import Path
getcontext().prec=40
p=argparse.ArgumentParser();p.add_argument('candidate',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
root=a.candidate
facts=json.loads((root/'primary-facts.json').read_text())
given=json.loads((root/'generated/electrical-contract.json').read_text())
lo,hi=map(lambda x:D(str(x)),given['preLimiterSourceV'])
def deviation(r,tcr):return D('.0002')+tcr*100+D('.001')+D('.02')/r
rt,rb=D(40200),D(7500);dt=deviation(rt,D('.000005'));db=deviation(rb,D('.000002'))
pglo=D('.4975')*(1+rt*(1-dt)/(rb*(1+db)))-D('15e-9')*rt*(1+dt)
pghi=D('.5025')*(1+rt*(1+dt)/(rb*(1-db)))+D('15e-9')*rt*(1+dt)
dr=D('.001')+D('.000025')*100+D('.001')+D('.02')/10
rh=10*(1+dr);divider=D('3.45')/(rt*(1-dt)+rb*(1-db))
outlo=lo-(rh+D('.116')+D('.020'))*(D('.005')+divider)-D('.008')-D('.002')
outhi=hi+D('.008');margin=outlo-pghi
assert D('3.15')<pglo<pghi<outlo<outhi<D('3.45')
for actual,expected in [(outlo,given['sourceAndOutputRequirements']['outputV'][0]),(outhi,given['sourceAndOutputRequirements']['outputV'][1]),(pglo,given['sourceAndOutputRequirements']['pgThresholdV'][0]),(pghi,given['sourceAndOutputRequirements']['pgThresholdV'][1])]:
    assert abs(actual-D(str(expected)))<D('1e-12')
fault=D('.070')**2*rh;allowed=D('.140')*(125-100)/(125-70)
assert fault<allowed
oldrt=D(40700);olddt=deviation(oldrt,D('.000005'))
oldpg=D('.5025')*(1+oldrt*(1+olddt)/(rb*(1-db)))+D('15e-9')*oldrt*(1+olddt)
assert oldpg>outlo
switch=facts['sources']['switch'];assert switch['temperatureJunctionC']==[-40,150]
assert switch['temperatureAmbientC']==[-40,125]
assert switch['ilimFixture']['currentMinMaxA']==[.034,.066]
assert switch['exactMpn']=='TPS22950YBHR'
rows=json.loads((root/'generated/rc.fragment.json').read_text())
parts={r['name']:r for r in rows if r['type']=='source_component'}
assert len(parts)==5
assert parts['R_ADV3_DAMP']['resistance']==10
assert parts['R_ADV3_DAMP']['manufacturer_part_number']=='TNPW080510R0BEED'
assert sum(D(str(parts[r]['resistance'])) for r in ['R_ADV3_ILIM_A','R_ADV3_ILIM_B'])==19200
pg=json.loads((root/'generated/pg-source.proposed.json').read_text())
assert pg['resistance']==40200 and pg['manufacturer_part_number']=='TNPU0603 40K2 0.02% T-50 ET1 e3'
controls={'old40K7PgFails':oldpg>outlo,'unlimited10OhmFailsGeneralContinuousPower':hi*hi/(10*(1-dr))>D('.140'),'20mAReceiverBreaks3V15Floor':lo-(rh+D('.136'))*(D('.020')+divider)-D('.010')<D('3.15')}
assert all(controls.values())
out={'scope':'Independent source-interface review; candidate is suitable for explicit held integration, not electrical or hardware release','inputsSha256':{n:sha(root/n) for n in ['primary-facts.json','build-candidate.py','check-electrical.py','generated/rc.fragment.json','generated/pg-source.proposed.json','generated/electrical-contract.json','retained-endpoint-binding.json']},'independentDecimal':{'outputV':list(map(str,[outlo,outhi])),'pgThresholdV':list(map(str,[pglo,pghi])),'pgReleaseMarginV':str(margin),'resistorFault70mAW':str(fault),'resistorGeneral100CAmbientAllowedW':str(allowed),'switchFaultConservativeW':str(hi*D('.070')),'thetaFor150CAt85CReferenceOnly':str(D(65)/(hi*D('.070')))},'negativeControls':controls,'logicReview':{'ONtiedToOwnInput':True,'FAULTunused':True,'twoSeriesIlimResistorsNotParallel':True,'noSecondL_ADV_3PathAllowed':True,'PG40K2T50RequiredExplicitECO':True,'switch150CJunctionIsRecommendedOperatingNotAbsMaxOnly':True,'tableTemperatureScopeMustNotBeExtendedBeyondPublishedFixtures':True},'conditions':['Add the separate 1mA PRE-filter reserve to carrier-source load and thermal ledgers; do not borrow the receiver 5mA allocation.','Retire L_ADV_3 source/ports once and bind actual input/output taps; maintain the four existing endpoint ports.','The 5mA receiver, 30..70mA current envelope, hot RON <=116mOhm, route resistance <=20mOhm, output Ceff 0.5..15uF, 8mV dynamic and 2mV DC reserves are requirements, not completed guarantees.','5us current response, 3us reverse response and reverse activation/release are typical; qualify short pulse/average resistor power and startup/collapse/backfeed.','38uA reverse leakage only covers ON low/VIN0/VOUT5 fixture; it is not all intermediate ramp states.','Reference theta135.8C/W is not actual mounted theta; require actual junction within150C and within the intended published electrical-characteristic temperature scope.','RC is an explicit ADI reference-filter deviation; measured RF noise/receiver and PG capture remain required.','No native/whole-board DC/DRC/CAM or physical pass follows from this source review.'],'conditionalSourceIntegrationPeerAck':True,'nativeAdopted':False,'manufacturingHold':True}
a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'pgMarginV':str(margin),'sourcePeerAck':True,'nativeAdopted':False}))
