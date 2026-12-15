#!/usr/bin/env python3
"""Three explicit newly authored exact orders; no aliases or native geometry writes."""
import argparse,json,hashlib,copy
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('repository',type=Path);p.add_argument('output',type=Path);a=p.parse_args();root=a.repository;sha=lambda b:hashlib.sha256(b).hexdigest()
paths={'handoff/hdmi-55x40/release-gate-v2-r4/inputs/catalogue-r3.json':'24ef27ed4afacd580464f7a8e7dc16d62ea08fdc31bef3f78fc79703b0f8b39e','handoff/hdmi-55x40/rext-placement-peer-review/inputs/power-facts-38.json':'e7e3893b80b14b213a573eaa8047897622ca5ba9364fb0c53198f3c6c942aeb4'}
for f in ['handoff/hdmi-55x40/retained-component-eco/ct-capacitor-proposal.json','handoff/hdmi-55x40/cpu-reset-schmitt-candidate/proposal.json','handoff/hdmi-55x40/rext-placement-peer-review/v45-source-land.json']:
 paths[f]=sha((root/f).read_bytes())
# The reviewed source contracts themselves are frozen here, not supplied by callers.
assert paths['handoff/hdmi-55x40/retained-component-eco/ct-capacitor-proposal.json']=='c002826a6f5fba4eb66e43e22eb01773addff97a805315e1b99988f2c62f0460'
assert paths['handoff/hdmi-55x40/cpu-reset-schmitt-candidate/proposal.json']=='7c9e47345ff1645860c9b6db2ac60cdc000e0152c00453d89c9fa94a6b76b3b1'
assert paths['handoff/hdmi-55x40/rext-placement-peer-review/v45-source-land.json']=='87e141ae1558ca9e01db07e77f36c958ac2b544b17d6c992d9963b51f4a2f66d'
def load(f):
 b=(root/f).read_bytes();assert sha(b)==paths[f];return json.loads(b)
c=load(next(iter(paths)));frozen='handoff/hdmi-55x40/rext-placement-peer-review/inputs/power-facts-38.json';load(frozen)
# Old38-part facts remain exact. Only their mutable historical pathname is repaired.
for q in c['byMpn'].values():
 ps=q.get('primarySource',{})
 if ps.get('factsPath')=='handoff/hdmi-55x40/power-body-facts-v2/facts.json' and ps.get('factsSha256')==paths[frozen]:ps['factsPath']=frozen
rule=lambda n,axis:dict(pinNumbers=n,canonicalAxisDirection=axis,axisSineTolerance=1e-6,scope='Unsigned body/source axes only; not CPL/pin1, routing or electrical qualification')
capPath='handoff/hdmi-55x40/retained-component-eco/ct-capacitor-proposal.json';cap=load(capPath)['facts'];assert cap['exactMpn']=='CL05C102JB5NNNC' and cap['bodyMaxMm']==[1.05,.55] and cap['heightMaxMm']==.55
c['byMpn'][cap['exactMpn']]=dict(bodyMaxMm=cap['bodyMaxMm'],heightMaxMm=cap['heightMaxMm'],expectedSourcePinCount=2,axisRule=rule([1,2],[1,0]),bodyView='Exact Samsung maximum body, two-terminal long axis; no land fallback',basis='Explicit new source order, not legacy Fenghua alias',primarySource=dict(factsPath=capPath,factsSha256=paths[capPath],url=cap['primaryUrl'],pdfSha256=cap['primaryPdfSha256'],pages=cap['pages']))
gPath='handoff/hdmi-55x40/cpu-reset-schmitt-candidate/proposal.json';g=load(gPath)['partFacts'];assert g['exactMpn']=='SN74LVC1G17DBVR' and g['conservativeBodyCanonicalMaxMm']==[2.25,3.55] and g['heightMaxMm']==1.45
c['byMpn'][g['exactMpn']]=dict(bodyMaxMm=g['conservativeBodyCanonicalMaxMm'],bareResinBodyMaxMm=g['bareBodyCanonicalMaxMm'],heightMaxMm=g['heightMaxMm'],expectedSourcePinCount=5,axisRule=dict(rule([1,3],[0,1]),nominalPinDistanceMm=1.9),bodyView='Exact TI DBV molded body plus allowed0.25mm flash per side; lead span separate',basis='Explicit new exact source order; no generic G07/G17 alias',primarySource=dict(factsPath=gPath,factsSha256=paths[gPath],url=g['primaryPdfUrl'],pdfSha256=g['primaryPdfSha256'],pages=[3,15,40]))
rPath='handoff/hdmi-55x40/rext-placement-peer-review/v45-source-land.json';r=load(rPath);assert r['part']=='TNPW0402887RBEED' and r['manufacturerBodyMaxXYMm']==[1.05,.55]
c['byMpn'][r['part']]=dict(bodyMaxMm=r['manufacturerBodyMaxXYMm'],heightMaxMm=r['heightMaxMm'],expectedSourcePinCount=2,axisRule=rule([1,2],[1,0]),bodyView='Exact Vishay maximum resistor body; two-terminal long axis',basis='Explicit887ohm new order with independent source/land review',primarySource=dict(factsPath=rPath,factsSha256=paths[rPath],url='https://www.vishay.com/docs/28758/tnpw_e3.pdf',pdfSha256='6f0508c568cb355aaf2accdd33fe3a780d3ea5ef207c4c9a71839a8acadc33a5',pages=[4,15]))
assert all(m not in c['byMpn'] for m in ['DMN2053UW-TP','0402B102K500NT','TNPW0402402KBETP','TNPW0402105KBETP'])
c['catalogueRevision']=4;c['previousCatalogueSha256']=paths[next(iter(paths))];c['revision4ReviewedInputSha256']=paths;a.output.write_text(json.dumps(c,indent=2)+'\n');print(sha(a.output.read_bytes()))
