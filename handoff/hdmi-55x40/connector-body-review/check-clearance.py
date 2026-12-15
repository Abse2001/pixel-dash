#!/usr/bin/env python3
"""Source-bound header/pullup max-envelope screen and explicit unadopted move opportunity."""
import pathlib,json,argparse,hashlib,gzip,math
from shapely.geometry import box
from shapely.affinity import rotate
p=argparse.ArgumentParser();p.add_argument('native',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();b=a.native.read_bytes();b=gzip.decompress(b) if a.native.suffix=='.gz' else b;r=json.loads(b);sha=hashlib.sha256(b).hexdigest();assert sha in ['957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8','5f0dbdccd268ae7019fff969cc395c500adc8f9d9bc7bdc8e57471a0b83cc53e']
s={q['source_component_id']:q for q in r if q['type']=='source_component'};pcs={s[q['source_component_id']]['name']:q for q in r if q['type']=='pcb_component'}
assert s[pcs['J2']['source_component_id']]['manufacturer_part_number']=='DF40C-100DP-0.4V(51)';assert s[pcs['R_HDMI_SCL_PU']['source_component_id']]['manufacturer_part_number']=='0402WGF1801TCE'
assert pcs['J2']['layer']==pcs['R_HDMI_SCL_PU']['layer']=='bottom';assert pcs['J2']['rotation']==0 and pcs['R_HDMI_SCL_PU']['rotation']==90
for ref,xy in [('J2',(-2.5,-16.96)),('R_HDMI_SCL_PU',(-13.5,-18.55))]:assert math.dist(tuple(pcs[ref]['center'][k] for k in ['x','y']),xy)<1e-8
j=pcs['J2'];x,y=j['center']['x'],j['center']['y'];envelopes={'resin':box(x-21.72/2,y-2.05/2,x+21.72/2,y+2.05/2),'overallConservativeOccupied':box(x-21.72/2,y-3.17/2,x+21.72/2,y+3.17/2)}
trials=[]
# Compare legacy, identified manufacturer-authored mirror and larger sensitivity.
for length,width in [(1.05,.55),(1.10,.55),(1.10,.60)]:
 for cx in [-13.5,-13.9]:
  cy=-18.55;rr=rotate(box(cx-length/2,cy-width/2,cx+length/2,cy+width/2),90,origin=(cx,cy));z={name:dict(gapMm=g.distance(rr),overlapMm2=g.intersection(rr).area) for name,g in envelopes.items()};trials.append(dict(resistorBodyMm=[length,width],role='Manufacturer-authored mirrored primary maximum' if (length,width)==(1.10,.55) else 'Legacy or engineering sensitivity',centerMm=[cx,cy],adopted=False,envelopes=z,passesPoint1MmForBothBounds=all(q['gapMm']>=.1-1e-8 for q in z.values())))
out=dict(scope=__doc__,nativeSha256=sha,checkerSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),factsSha256=hashlib.sha256((pathlib.Path(__file__).parent/'primary-facts.json').read_bytes()).hexdigest(),resistorFactsSha256=hashlib.sha256((pathlib.Path(__file__).parent/'uniohm-body-facts.json').read_bytes()).hexdigest(),trials=trials,existingPositionHasRequiredGap=False,proposedMoveHasBothConservativeEnvelopeGaps=all(q['passesPoint1MmForBothBounds'] for q in trials if q['centerMm'][0]==-13.9),resistorBodyVerifiedAgainstIdentifiedManufacturerAuthoredMirror=True,currentManufacturerHostedCopyVerified=False,proposalCopperDrillRouteAndAllNeighborChecksPassed=False,originalNativeModified=False,physicalCollisionMeasured=False,manufacturingHold=True);a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'existingPositionPass':False,'proposalConservativeBodyOpportunity':out['proposedMoveHasBothConservativeEnvelopeGaps']}))
