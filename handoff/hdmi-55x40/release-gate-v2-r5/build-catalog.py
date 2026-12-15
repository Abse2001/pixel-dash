#!/usr/bin/env python3
"""Deliberate r5 exact PRIMARY95 bodies and independently reviewed DD10 axes; no aliases."""
import argparse,json,hashlib,copy
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('repository',type=Path);p.add_argument('output',type=Path);a=p.parse_args();sha=lambda b:hashlib.sha256(b).hexdigest()
paths={'handoff/hdmi-55x40/release-gate-v2-r5/inputs/catalogue-r4.json':'c90f7895888733e97e076aa9c98cfbc228e3d8abea55cf9cbb354b810fe46640','handoff/hdmi-55x40/primary-power-source-contract/body-facts.json':'18f1a10f3ee61ffd68b25a79b59e9bd5311f943bb8468f6b77b59381f405a968','handoff/hdmi-55x40/primary95-axis-peer-review/review.json':'50ef2ed37613bcfb8af9ce0c490d6457946611fcf6d2facfbe6cb2b7cdaf2a70'}
def read(path):
 b=(a.repository/path).read_bytes();assert sha(b)==paths[path],path;return json.loads(b)
oldpath,factpath,peerpath=paths;c=read(oldpath);facts=read(factpath);peer=read(peerpath);assert peer['elevenFunctionsAndLandDimensionsMatchIndependentTopCouponUnderBottomMirror'] and all(peer['negativeControls'].values())
# Explicit reviewed maximums guard the exact source facts; never read candidate width/height.
profiles={'CL05B103KB5NNNC':([1.05,.55],.55,2,[1,2],[1,0]),'TPS62913RPUR':([2.1,2.1],1.,10,[1,3],[0,1]),'TFM201610ALM-2R2MTAA':([2.2,1.8],1.,2,[1,2],[1,0]),'TNPW040231K2BEED':([1.05,.55],.4,2,[1,2],[1,0]),'SN74AUP1G07DCKR':([1.9,2.65],1.1,5,[1,3],[0,1]),'TNPU060318K5HWEA00':([1.7,.95],.55,2,[1,2],[1,0]),'TNPW04021K50BEED':([1.05,.55],.4,2,[1,2],[1,0])}
for mpn,(body,height,pins,axis_pins,axis)in profiles.items():
 assert mpn not in c['byMpn'];f=facts['exactSelectedPartFacts'][mpn];assert f==peer['newExactMpnFacts'][mpn] and f['canonicalMaxBodyXYmm']==body and f['maxHeightMm']==height;s=facts['sources'][f['sourceId']]
 c['byMpn'][mpn]=dict(bodyMaxMm=body,heightMaxMm=height,expectedSourcePinCount=pins,axisRule=dict(pinNumbers=axis_pins,canonicalAxisDirection=axis,axisSineTolerance=1e-6,scope='Unsigned body axis/cardinality only; exact pin functions, footprint/CPL, electrical and height qualification remain separate'),bodyView='Exact manufacturer maximum body including documented flash; source-pin axis bound independently; no native/land extent fallback',basis='Explicit exact PRIMARY95 order, actual source62 adoption and independent package facts; no historical alias equivalence',primarySource=dict(factsPath=factpath,factsSha256=paths[factpath],sourceId=f['sourceId'],url=s['url'],pdfSha256=s['sha256'],pages=s.get('pdfPages',[1])))
entry=c['byMpn']['LT3045IDD#TRPBF'];assert entry['bodyMaxMm']==[3.1,3.1] and entry['expectedSourcePinCount']==11 and entry['axisRule']['pinNumbers']==[1,5] and entry['axisRule']['canonicalAxisDirection']==[0,1]
entry['axisRule']['canonicalAxisDirection']=[1,0];entry['axisRevision5Review']=dict(path=peerpath,sha256=paths[peerpath],reason='Actual full11 source/function/land map equals independent primary DD10 TOP coupon under BOTTOM mirror. Canonical horizontal pin1→5 axis isX. Body remains3.1square; no native/CPL change.')
assert all(m not in c['byMpn'] for m in ['DMN2053UW-TP','0402B102K500NT','TNPW0402402KBETP','TNPW0402105KBETP','CUSTOM_2X20AWG_HAND_SOLDER_TERMINATION'])
c['catalogueRevision']=5;c['previousCatalogueSha256']=paths[oldpath];c['revision5ReviewedInputSha256']=paths;a.output.write_text(json.dumps(c,indent=2)+'\n');print(sha(a.output.read_bytes()))
