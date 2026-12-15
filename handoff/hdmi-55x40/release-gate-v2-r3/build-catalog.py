#!/usr/bin/env python3
"""Five exact retained profiles over frozen r2; no native boxes, aliases or electrical approval."""
import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('repository',type=Path);p.add_argument('output',type=Path);a=p.parse_args();root=a.repository;sha=lambda b:hashlib.sha256(b).hexdigest();paths={'handoff/hdmi-55x40/release-gate-v2-r3/inputs/catalogue-r2.json':'01520fc4171ffde52e10db26cbd1cfd5931251f8e9078f43ed65ec7d7c5889c4','handoff/hdmi-55x40/retained-body-primary-review/primary-facts.json':'7dabc960dff346544a3644732d82ca0138054771bce22b0b3b5a5af92fa115e8'}
def load(path):
 b=(root/path).read_bytes();assert sha(b)==paths[path],'Reviewed input changed: '+path;return json.loads(b)
c=load(next(iter(paths)));path='handoff/hdmi-55x40/retained-body-primary-review/primary-facts.json';f=load(path);assert len(f['exactParts'])==5
for mpn,row in f['exactParts'].items():
 rule=dict(row['axisRule'],axisSineTolerance=1e-6,scope='Package/source body axes only; not DDR electrical, footprint, CPL or manufacturing qualification')
 if row.get('expectedSourcePinNamesByNumber'):rule['sourcePinNames']=row['expectedSourcePinNamesByNumber']
 c['byMpn'][mpn]=dict(bodyMaxMm=row['bodyMaxMm'],heightMaxMm=row['heightMaxMm'],expectedSourcePinCount=row['expectedSourcePinCount'],axisRule=rule,bodyView=row['bodyView'],basis='Reviewed exact retained manufacturer primary or explicitly archived manufacturer-authored mirror',primarySource=dict(factsPath=path,factsSha256=paths[path],url=row['primaryPdfUrl'],pdfSha256=row['primaryPdfSha256'],bodyPdfPage=row['bodyPdfPage'],manufacturerAuthoredMirror=row.get('manufacturerAuthoredMirror',False),currentManufacturerHostedMaximumSpecificationEstablished=row.get('currentManufacturerHostedMaximumSpecificationEstablished',True)))
assert all(m not in c['byMpn'] for m in ['DMN2053UW-TP','0402B102K500NT','TNPW0402402KBETP','TNPW0402105KBETP'])
c['catalogueRevision']=3;c['previousCatalogueSha256']=paths[next(iter(paths))];c['revision3ReviewedInputSha256']=paths;a.output.write_text(json.dumps(c,indent=2)+'\n');print(sha(a.output.read_bytes()))
