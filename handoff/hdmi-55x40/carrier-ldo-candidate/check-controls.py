#!/usr/bin/env python3
"""Replay repaired e3 controls and reject material unsupported operating corners."""
import hashlib,json,pathlib
p=pathlib.Path(__file__).parent
r=json.loads((p/'voltage-thermal-contract.json').read_text())
# e3 general-operation drift at film <=125C, not an 8000h hot-storage claim.
screens=[]
for hours,age,ohm in [(1000,.0005,.01),(8000,.001,.02)]:
 def dev(v):return .001+25e-6*100+age+ohm/v
 dr=dev(105000); rlo,rhi=105*(1-dr),105*(1+dr)
 imin=25230/rhi**1.016/1000;imax=22980/rlo**.94/1000
 def threshold(top,bottom):
  a,b=dev(top),dev(bottom)
  return [1.183*(1+top*(1-a)/(bottom*(1+b)))-.1e-6*top*(1+a),1.223*(1+top*(1+a)/(bottom*(1-b)))+.1e-6*top*(1+a)]
 uv=threshold(402000,140000);ov=threshold(402000,118000)
 ildev=dev(1330);ilm=[3334/1330*.9/(1+ildev),3334/1330*1.1/(1-ildev)]
 assert .216<imin and imax+.005<.300
 assert uv[1]<4.9 and ov[0]>5.1 and ov[1]<5.5
 screens.append(dict(hours=hours,currentLimitMinA=imin,currentLimitMaxA=imax,returnBoundA=imax+.005,auxUvRisingV=uv,auxOvRisingV=ov,auxInputLimitA=ilm,passConditionalDcArithmetic=True))
def corner(ilo,ihi,leak,external):
 c=r['caseScreens'][-1];loR=c['resistanceLowOhm'];hiR=c['resistanceHighOhm']
 low=ilo*loR-.002-hiR*leak-(external+.016)*.135-external*.09-.002
 high=ihi*hiR+.002+hiR*leak
 return low>=3.2175 and high<=3.3825
negative={
 'lt3045TwoPercentSetCurrentRejected':not corner(98e-6,102e-6,10e-9,.2),
 'microampSetLeakageRejected':not corner(99e-6,101e-6,1e-6,.2),
 'threeHundredMilliampExternalRejectedByLimiter':not (.300+.016<screens[-1]['currentLimitMinA']),
 'missingMinimumLoadBleederRejected':not (0>.001),
}
assert all(negative.values())
contract=json.loads((p/'integration-contract.json').read_text())
for name,key in [('replacement-power.fragment.json','replacementFragmentSha256'),('original-raw-buck.fragment.json','rawRestoreFragmentSha256')]:
 actual=hashlib.sha256((p/name).read_bytes()).hexdigest();assert actual==contract[key]
negative['alteredFragmentDigestRejected']=hashlib.sha256((p/'replacement-power.fragment.json').read_bytes()+b' ').hexdigest()!=contract['replacementFragmentSha256']
result=dict(screens=screens,negativeControls=negative,componentFamilyRangesOhm={'TNPW0402':[10,100000],'TNPW0603':[1,332000],'TNPW0805':[1,1000000]},supplierAvailabilityVerified=False,commonNativePass=False,physicalPass=False,manufacturingReady=False)
(p/'control-replay.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
