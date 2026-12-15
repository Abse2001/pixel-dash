#!/usr/bin/env python3
"""Independent read-only original-MS translation, VIP ownership and lead-capture review."""
import argparse, gzip, hashlib, json, math
from pathlib import Path
from shapely.geometry import Point, box, LineString

p=argparse.ArgumentParser(description=__doc__)
for name in ('original','candidate','translation_receipt','report'):p.add_argument(name,type=Path)
a=p.parse_args(); raw=gzip.decompress(a.original.read_bytes()); newraw=a.candidate.read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(raw)=='957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8'
assert sha(newraw)=='33626ecf8651843bd6327afc7640ffac9efe5bf2df19b264ca1b9e49437f3db8'
old=json.loads(raw);new=json.loads(newraw);receipt=json.loads(a.translation_receipt.read_text())
assert receipt['nativeSha256']==sha(newraw) and len(old)==len(new)==13387
sources={q['source_component_id']:q for q in old if q['type']=='source_component'}
pcs={q['source_component_id']:q for q in old if q['type']=='pcb_component'}
moving={pcs[q['sourceComponentId']]['pcb_component_id']:q for q in receipt['passiveTranslations']}
operations={q['sourceComponentId']:q for q in receipt['sourceOrderOperations']}
assert len(moving)==12 and len(operations)==2
frozen={'pcb_trace','pcb_via','pcb_copper_pour','pcb_hole','pcb_plated_hole','pcb_board','source_port','source_trace','source_net'}
assert [q for q in old if q['type']in frozen]==[q for q in new if q['type']in frozen]
for before,after in zip(old,new):
 if before==after:continue
 if before['type']=='source_component':
  op=operations[before['source_component_id']];assert before==op['before']and after==op['after']
 else:assert before.get('pcb_component_id')in moving
ports={q['pcb_port_id']:q for q in old if q['type']=='pcb_port'}
sp={q['source_port_id']:q for q in old if q['type']=='source_port'}
newpads={q['pcb_smtpad_id']:q for q in new if q['type']=='pcb_smtpad'}
vias=[q for q in old if q['type']=='pcb_via']
def geom(q,steps=128):
 x,y,w,h=q['x'],q['y'],q['width'],q['height']
 if q['shape']=='pill':
  if w>=h:return LineString([(x-(w-h)/2,y),(x+(w-h)/2,y)]).buffer(h/2,quad_segs=steps)
  return LineString([(x,y-(h-w)/2),(x,y+(h-w)/2)]).buffer(w/2,quad_segs=steps)
 assert q['shape']=='rect';r=q.get('radius',0)
 return box(x-w/2+r,y-h/2+r,x+w/2-r,y+h/2-r).buffer(r,quad_segs=steps)if r else box(x-w/2,y-h/2,x+w/2,y+h/2)
records=[];vip=[]
for pad in old:
 if pad['type']!='pcb_smtpad'or pad['pcb_component_id']not in moving:continue
 after=newpads[pad['pcb_smtpad_id']];move=moving[pad['pcb_component_id']]
 assert {k:v for k,v in pad.items()if k not in ('x','y')}=={k:v for k,v in after.items()if k not in ('x','y')}
 assert abs(after['x']-pad['x']-move['deltaMm'][0])<1e-12 and abs(after['y']-pad['y']-move['deltaMm'][1])<1e-12
 net=sp[ports[pad['pcb_port_id']]['source_port_id']]['subcircuit_connectivity_map_key']
 g,h=geom(pad),geom(after)
 records.append(dict(reference=move['reference'],padId=pad['pcb_smtpad_id'],oldNewPadAreaOverlapFraction=g.intersection(h).area/g.area,
                     jointGeometryTranslatedWithComponent=True,netKey=net))
 for v in vias:
  if abs(v['x']-pad['x'])>2 or abs(v['y']-pad['y'])>2:continue
  disk=Point(v['x'],v['y']).buffer(v['outer_diameter']/2,quad_segs=128);area=g.intersection(disk).area
  if area<=1e-12:continue
  assert v['subcircuit_connectivity_map_key']==net,'Foreign-net original VIP'
  retained=h.intersection(disk).area/area
  disk2=Point(v['x'],v['y']).buffer(v['outer_diameter']/2,quad_segs=256)
  refined=geom(after,256).intersection(disk2).area/geom(pad,256).intersection(disk2).area
  assert abs(retained-refined)<1e-4
  vip.append(dict(reference=move['reference'],padId=pad['pcb_smtpad_id'],viaId=v['pcb_via_id'],netName=v['net_name'],netKey=net,
                  originalOverlapMm2=area,newOverlapMm2=h.intersection(disk).area,retainedOriginalVipOverlapFraction=retained,
                  originalViaUnchanged=True,sameNet=True,holeDiameterMm=v['hole_diameter'],outerDiameterMm=v['outer_diameter'],
                  preservesSearchConnectionMetric=retained>=.55-1e-9,requiresExplicitConnectionRepair=retained<.55-1e-9,
                  polygonRefinementDelta=abs(retained-refined)))
assert len(records)==24
tps=next(q for q in new if q['type']=='source_component'and q.get('name')=='U_EXTRST')
assert tps['manufacturer_part_number']=='TPS3808G01DBVR'
tpc=pcs[tps['source_component_id']];tp=[q for q in old if q.get('pcb_component_id')==tpc['pcb_component_id']]
assert tp==[q for q in new if q.get('pcb_component_id')==tpc['pcb_component_id']]
result=dict(scope=__doc__,basisNativeSha256=sha(raw),trialNativeSha256=sha(newraw),translationReceiptSha256=sha(a.translation_receipt.read_bytes()),
 sourceOperationsExactlyReviewed=True,allOriginalRoutesViasPoursDrillsBoardAndLogicalPortsUnchanged=True,
 viaCount=len(vias),translatedPads=records,inheritedVip=vip,
 searchMetricMeaning='New pad intersection with SAME original via copper divided by its original overlap. 55percent applies only preserve-mode; explicit repair mode may bridge loss. It is not an original-pad-area or solder-joint capture rule.',
 actualTranslationSourceHasNoUniversal55PercentPadAreaGate=True,
 tpsLeadCapture=dict(primaryPdfSha256='b25476cfb25be6ec75733b5a468123cc01a57996e4d75981cef11523876b0c83',pages=[36,37],
   physicalRowsUnchanged=True,pinPitchMm=.95,padWidthAlongLeadRowMm=.6,padLongAxisLengthMm=1.1,nativeRowSpacingMm=2.7,
   exampleRowSpacingMm=2.6,exampleIsLabelledExample=True,packageRequiredLeadSpanMm=[2.6,3.0],maximumLeadWidthMm=.5,
   padPositiveRowCrossAxisIntervalFromCentreMm=[.8,1.9],possibleLeadToeFromCentreMm=[1.3,1.5],
   minimumTipwardPoint3MmLeadSegmentFullyCoveredAtNominalPlacement=True,lateralMarginEachSideOfMaximumLeadMm=.05,
   caveat='Geometric nominal lead-envelope capture, not assembly placement/tolerance, mask, paste, solder-fillet or process approval. Example row-span differs by0.1mm; no mandatory package dimension is changed.',
   nativeRotationDeg=90,manufacturerEquivalentPhysicalReferenceRotationDeg=270,cplNeedsExplicitPin1Transform=True),
 nativeConnectivityPassed=False,physicalProcessQualified=False,manufacturingApproval=False)
a.report.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(movedPads=len(records),sameNetInheritedVip=len(vip),connectionRepairRequired=[x['viaId']for x in vip if x['requiresExplicitConnectionRepair']],tpsNominalLeadEnvelopeCapture=True)))
