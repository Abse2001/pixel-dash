#!/usr/bin/env python3
"""Independent calculations against explicit candidate acceptance conditions."""
import pathlib,json,hashlib,copy
p=pathlib.Path(__file__).parent
j=json.loads((p/'tps62913-source-contract.json').read_text())
def validate(q):
 assert q['exactMpn']=='TPS62913RPUR' and q['designJunctionUpperC']==125
 assert q['guaranteedSwitchingFrequencyHz'][0]==1.98e6
 assert q['sourcePins']['10']==['S_CONF','VIN_5V']
 assert q['sourcePins']['3']==['VO','CM4_3V3']
 assert q['singleLcEffectiveCapacitanceRequiredMicroF']==[40,200]
 assert q['prior25CTypicalBiasToleranceTemperatureAgingSensitivityMicroF']>=40
 assert q['fourCapUpperNominalToleranceMicroF']<=200
 assert q['totalAttachedRawCapacitanceMustStayBelow200uF']
 assert q['inductorCandidate']['requiredSaturationIncludingCharging20PercentA']<2.4
 assert q['conditionalInterfaceRangeV'][0]>=3.135 and q['conditionalInterfaceRangeV'][1]<=3.465
validate(j)
ru=j['upperResistor'][1];rd=j['lowerResistor'][1];du,dd=j['dividerGeneralMode8000hResistanceDeviation']
lo=.792*(1+ru*(1-du)/(rd*(1+dd)))-70e-9*ru*(1+du)
hi=.808*(1+ru*(1+du)/(rd*(1-dd)))+70e-9*ru*(1+du)
assert abs(lo-j['dcRangeV'][0])<1e-12 and abs(hi-j['dcRangeV'][1])<1e-12
maxGain=1+ru*(1+du)/(rd*(1-dd))
assert abs(maxGain-j['maximumDividerGainForChargingModel'])<1e-12
capCharge=200e-6*maxGain*82.5e-6/.47e-6
assert abs(capCharge-j['maximumRawCapacitorChargingCurrentA'])<1e-12
negative={}
for label,key,value in [('typicalOnlyFrequencyRejected','guaranteedSwitchingFrequencyHz',[None,2.42e6]),('insufficientCapRejected','prior25CTypicalBiasToleranceTemperatureAgingSensitivityMicroF',35),('wrongSconfRejected','sourcePins',{**j['sourcePins'],'10':['S_CONF','GND']})]:
 bad=copy.deepcopy(j);bad[key]=value
 try:validate(bad)
 except AssertionError:negative[label]=True
 else:raise AssertionError(label)
out=dict(sourceContractSha256=hashlib.sha256((p/'tps62913-source-contract.json').read_bytes()).hexdigest(),dcRangeV=[lo,hi],minimumRawChargingModelA=capCharge,negativeControls=negative,sourceDesignReviewOnly=True,noGeometryOrHardwarePass=True,manufacturingApproval=False)
(p/'source-check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
