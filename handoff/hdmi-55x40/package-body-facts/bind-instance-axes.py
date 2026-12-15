#!/usr/bin/env python3
"""Bind reviewed package axes to actual native lands; no clearance qualification."""
import json,pathlib,hashlib,gzip,math,argparse
p=pathlib.Path(__file__).parent;a=argparse.ArgumentParser();a.add_argument('native',type=pathlib.Path);a.add_argument('--expected-sha256',required=True);a.add_argument('--out',type=pathlib.Path,required=True);args=a.parse_args()
b=args.native.read_bytes();b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
sha=hashlib.sha256(b).hexdigest();assert sha==args.expected_sha256
n=json.loads(b);fr=(p/'reviewed-package-facts.json').read_bytes();facts=json.loads(fr)
sc={q['source_component_id']:q for q in n if q['type']=='source_component'}
sp={(q['source_component_id'],str(q['pin_number'])):q for q in n if q['type']=='source_port' and 'pin_number' in q}
pp={q['source_port_id']:q for q in n if q['type']=='pcb_port' and 'source_port_id' in q}
def rotate(w,h,angle):
 c,s=abs(math.cos(math.radians(angle))),abs(math.sin(math.radians(angle)))
 return [round(c*w+s*h,9),round(s*w+c*h,9)]
rows=[];aliases=[]
for q in n:
 if q['type']!='pcb_component':continue
 c=sc[q['source_component_id']];mpn=c.get('manufacturer_part_number');conditional=False
 if mpn in facts['unsupportedOrderingAliases']:
  mapping=facts['exactManufacturerPartMappings'][facts['unsupportedOrderingAliases'][mpn]['possibleBaseManufacturerPart']];conditional=True
 elif mpn in facts['exactManufacturerPartMappings']:mapping=facts['exactManufacturerPartMappings'][mpn]
 else:continue
 fam=facts['families'][mapping['family']];angle=q.get('rotation',0)
 result=dict(reference=c['name'],manufacturerPart=mpn,packageFamily=mapping['family'],
  nativeRotationDeg=angle,nativeSide=q['layer'],nativeCenterMm=q['center'],
  doNotPlace=q.get('do_not_place',False),canonicalBareBodyXYMaxMm=fam['canonicalBareBodyXYMaxMm'],
  canonicalBodyIncludingFlashMaxMm=fam['conservativeBodyXYIncludingFlashMaxMm'],
  worldBareBodyXYMaxMm=rotate(*fam['canonicalBareBodyXYMaxMm'],angle),
  worldBodyIncludingFlashMaxMm=rotate(*fam['conservativeBodyXYIncludingFlashMaxMm'],angle),
  seatedHeightMaxMm=fam['seatedPackageHeightMaxMm'],sourcePdf=mapping['source'],sourcePdfPage=mapping['pdfPage'],
  sourcePdfSha256=facts['sources'][mapping['source']]['sha256'],
  exactOrderingVerified=not conditional,undersideClearanceQualified=False)
 if mapping['family']=='DRV0006A':result['axisBinding']='Squarebody; cardinalorientationdoesnotchangesize'
 else:
  try:
   one=pp[sp[(c['source_component_id'],'1')]['source_port_id']];three=pp[sp[(c['source_component_id'],'3')]['source_port_id']]
   dx,dy=one['x']-three['x'],one['y']-three['y'];length=math.hypot(dx,dy)
   assert abs(length-fam['pin1ToPin3PitchMm'])<.001
   w,h=fam['conservativeBodyXYIncludingFlashMaxMm'];from_lands=[round(abs(dy/length)*w+abs(dx/length)*h,9),round(abs(dx/length)*w+abs(dy/length)*h,9)]
   result['observedPin1MinusPin3Mm']=[dx,dy];result['worldFlashEnvelopeFromActualPinRowMm']=from_lands
   result['nativeRotationMatchesActualLandRow']=all(abs(x-y)<1e-6 for x,y in zip(from_lands,result['worldBodyIncludingFlashMaxMm']))
   result['axisBinding']='Actualpin1/pin3landcentersverified'
  except (KeyError,AssertionError):
   result['axisBinding']='Nometadataoverride;actualpinrowbindingunresolved';result['nativeRotationMatchesActualLandRow']=False
 (aliases if conditional else rows).append(result)
negative={'dbv90DegreeAxisSwapDetected':rotate(2.25,3.55,90)==[3.55,2.25] and rotate(2.25,3.55,0)!=rotate(2.25,3.55,90),
 'bareDbvBodyRejectedAsFlashInclusive':rotate(1.75,3.05,0)!=rotate(2.25,3.55,0),
 'nominalOnePointFiveNotApprovedByHeightFact':not facts['mechanicalBoardClearanceApproved'],
 'unsupportedTps3808TpSuffixNotPromotedToExactMpn':'TPS3808G01DBVR-TP' not in facts['exactManufacturerPartMappings']}
assert all(negative.values())
r=dict(nativeSha256=sha,factsSha256=hashlib.sha256(fr).hexdigest(),instances=rows,
 conditionalUnsupportedOrderingInstances=aliases,negativeControls=negative,
 axisBindingUnresolved=[q['reference'] for q in rows if q.get('nativeRotationMatchesActualLandRow') is False],
 bodyClearanceChecked=False,physicalPass=False,manufacturingReady=False)
args.out.write_text(json.dumps(r,indent=2)+'\n');print(len(rows),'exactinstances',len(aliases),'conditionalorderingaliases;unresolvedaxes',r['axisBindingUnresolved'])
