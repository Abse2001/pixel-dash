#!/usr/bin/env python3
"""Exact reviewed overlay on frozen catalogue r1; no family-prefix admission or native boxes."""
import argparse,json,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('repository',type=Path);p.add_argument('output',type=Path);a=p.parse_args();root=a.repository;sha=lambda b:hashlib.sha256(b).hexdigest()
inputs={
'handoff/hdmi-55x40/adv7513-candidate/combined-primary-increment/frozen-v2-tools/native-body-catalog.json':'b87e7215a9ba8487231976458a021a2a68151a45e730fdc4a615a4b83e44ad9b',
'handoff/hdmi-55x40/power-body-facts-v2/facts.json':'e7e3893b80b14b213a573eaa8047897622ca5ba9364fb0c53198f3c6c942aeb4',
'handoff/hdmi-55x40/retained-txu-body-review/primary-facts.json':'62628b14e4e150cb90ab79cdc4b8ca01fdbe44f92b35721755e9238091c60d84',
}
adv='handoff/hdmi-55x40/release-gate-v2-r2/adv-avc-primary-facts.json'
# This literal is populated only after the independent primary review.
inputs[adv]='478efd07ba4d22b15a26afe6845ed315419fd62ad8876f52c97ff7eed5bb9076'
def load(path):
 b=(root/path).read_bytes();assert sha(b)==inputs[path],path;return json.loads(b)
c=load(next(iter(inputs)));power=load('handoff/hdmi-55x40/power-body-facts-v2/facts.json');profile={
 'LT3041ADE#TRPBF':([1,7],[1,0],15), 'LT3045IDD#TRPBF':([1,5],[0,1],11),
 'LTC2962HUD#TRPBF':([1,4],[0,1],17),'TMUX1511RSVR':([2,4],[0,1],16),
 'TPS2553DBVR':([1,3],[0,1],6),'TPS259470LRPWR':(None,None,10),
 'SN74LVC1G07DCKR':([1,3],[0,1],5),'TLV62569DBVR':([1,3],[0,1],5)}
for mpn,row in power['exactSelectedPartFacts'].items():
 source=power['sources'][row['sourceId']];e=dict(bodyMaxMm=row['canonicalMaxBodyXYmm'],heightMaxMm=row['maxHeightMm'],bodyView='Manufacturer maximum body including documented external flash where applicable; no land/lead-envelope fallback',basis='Reviewed exact selected power fact; not historical alias equivalence',primarySource=dict(factsPath='handoff/hdmi-55x40/power-body-facts-v2/facts.json',factsSha256=inputs['handoff/hdmi-55x40/power-body-facts-v2/facts.json'],sourceId=row['sourceId'],url=source['url'],pdfSha256=source['sha256'],pages=source['pdfPages']))
 if mpn in profile:pins,axis,count=profile[mpn]
 else:
  assert mpn.startswith(('TNPU','TNPW','CL','MPZ')),mpn
  pins,axis,count=[1,2],[1,0],2
 e['expectedSourcePinCount']=count
 if pins:e['axisRule']=dict(pinNumbers=pins,canonicalAxisDirection=axis,axisSineTolerance=1e-6,scope='Body axis only; source cardinality, footprint/CPL and electrical qualifications remain separate')
 c['byMpn'][mpn]=e
f=load('handoff/hdmi-55x40/retained-txu-body-review/primary-facts.json');c['byMpn'][f['part']]=dict(bodyMaxMm=f['conservativeBodyMaxXYmm'],heightMaxMm=f['heightMaxMm'],bodyView='Resin body plus asymmetric manufacturer-permitted flash, separate from lead span',expectedSourcePinCount=14,axisRule=dict(pinNumbers=[1,7],canonicalAxisDirection=[0,1],nominalPinDistanceMm=3.9,axisSineTolerance=1e-6),primarySource=dict(factsPath='handoff/hdmi-55x40/retained-txu-body-review/primary-facts.json',factsSha256=inputs['handoff/hdmi-55x40/retained-txu-body-review/primary-facts.json'],url=f['url'],pdfSha256=f['pdfSha256'],page=f['packageOutlinePdfPage']))
for mpn,e in load(adv)['exactParts'].items():c['byMpn'][mpn]=e
c['catalogueRevision']=2;c['previousCatalogueSha256']=next(iter(inputs.values()));c['revision2ReviewedInputSha256']=inputs
a.output.write_text(json.dumps(c,indent=2)+'\n');print(sha(a.output.read_bytes()))
