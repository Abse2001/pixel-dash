#!/usr/bin/env python3
import pathlib,json,hashlib
p=pathlib.Path(__file__).parent;raw=(p/'facts.json').read_bytes();f=json.loads(raw)['exactSelectedPartFacts']
def valid(mpn,xy,angle):
 if mpn not in f:return False
 want=f[mpn]['canonicalMaxBodyXYmm'];want=want[::-1] if angle%180==90 else want
 return all(abs(x-y)<1e-9 for x,y in zip(xy,want))
assert valid('TNPU060318K2HWEA00',[1.7,.95],0)
assert not valid('TNPU060318K2HWEA00',[1.6,.95],0)
assert valid('SN74LVC1G07DCKR',[2.65,1.9],90)
assert not valid('SN74LVC1G07DCKR',[1.9,2.65],90)
assert not valid('TNPW0402402KBEED',[1.05,.55],0)
assert not valid('TNPW0402105KBETP',[1.05,.55],0)
assert f['TPS2553DBVR']['canonicalMaxBodyXYmm']==[2.25,3.55]
r=dict(factsSha256=hashlib.sha256(raw).hexdigest(),negativeControls={'oldTNPU0603LengthRejected':True,'unswappedDCK90AxesRejected':True,'outOfRange402k0402NotAliased':True,'old105kPbFamilyNotAliased':True},positiveChecks=3,manufacturingApproval=False)
(p/'negative-controls.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
