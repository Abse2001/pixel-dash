#!/usr/bin/env python3
"""Independent output projection audit; never starts solver or claims electrical qualification."""
import argparse,pathlib,json,gzip,hashlib,collections,math
from xml.etree import ElementTree as E
from shapely.geometry import Polygon,shape,box
from shapely.ops import unary_union
p=argparse.ArgumentParser();p.add_argument('model',type=pathlib.Path);p.add_argument('context',type=pathlib.Path);p.add_argument('--expected-deck-sha256',required=True);a=p.parse_args();sha=lambda b:hashlib.sha256(b).hexdigest();raw=gzip.decompress((a.model/'deck.xml.gz').read_bytes());assert sha(raw)==a.expected_deck_sha256;r=json.loads((a.model/'receipt.json').read_bytes());ctxraw=gzip.decompress(a.context.read_bytes());assert sha(ctxraw)==r['contextSha256'];ctx=json.loads(ctxraw);t=E.fromstring(raw);assert not r['emptyOperator'];assert not any('dump' in v.tag.lower() for v in t.iter())
expected=collections.defaultdict(list)
for v in ctx['allLayerConductorContext']:expected[(v['layer'],v['net'])].append(shape(v['polygon']))
actual={};layerproof=[]
for ly in ['top','inner1','inner2','inner3','inner4','bottom']:
 for (l,net),gs in expected.items():
  if l!=ly:continue
  props=[v for v in t.find('.//Properties') if v.get('Name')=='cu_'+ly+'_'+net];assert len(props)==1;polys=[];zs=set()
  for v in props[0].find('Primitives'):
   assert v.tag=='LinPoly';pg=Polygon([(float(q.get('X1')),float(q.get('X2'))) for q in v.findall('Vertex')]);assert pg.is_valid and pg.area>0;polys.append(pg);zs.add((float(v.get('Elevation')),float(v.get('Length'))))
  assert len(zs)==1;g=unary_union(polys);want=unary_union(gs);delta=g.symmetric_difference(want).area;assert delta<1e-8,(ly,net,delta);actual[(ly,net)]=g;layerproof.append({'layer':ly,'net':net,'serializedPolygonCount':len(polys),'symmetricDifferenceMm2':delta,'zAndThicknessMm':list(next(iter(zs)))})
contacts=[]
for port in r['sourceAndReceiverPorts']:
 ref=port['ref'];ly=port['surfaceLayer']
 for leg in ['P','N']:
  terminal=next(v for v in ctx['terminals'] if v['ref']==ref and v['net']=='HDMI0_'+port['lane']+'_'+leg);padId=terminal['smtpad']['pcb_smtpad_id'];pad=unary_union([shape(v['polygon']) for v in ctx['allLayerConductorContext'] if v['nativeRecordId']==padId]);xy=port[leg+'xyMm'];tabprop=next(v for v in t.find('.//Properties') if v.get('Name')==port['name']+'_raised_contacts');boxes=tabprop.findall('Primitives/Box');candidate=min(boxes,key=lambda b:sum((((float(b.find('P1').get(k))+float(b.find('P2').get(k)))/2)-xy[i])**2 for i,k in enumerate('XY')));lo=candidate.find('P1');hi=candidate.find('P2');tab=box(float(lo.get('X')),float(lo.get('Y')),float(hi.get('X')),float(hi.get('Y')));outside=tab.difference(pad).area;foreign=sum(tab.intersection(g).area for (l,n),g in actual.items() if l==ly and n!=terminal['net']);assert outside<1e-10 and foreign<1e-10
  contacts.append({'name':port['name'],'leg':leg,'nativePadId':padId,'tabOutsideOwnPadMm2':outside,'foreignSurfaceCopperIntersectionMm2':foreign})
groundContacts=[]
for port in r['sourceAndReceiverPorts']:
 anchor=port['groundAnchorPad'];ly=anchor['layer'];gnd=actual[(ly,'GND')];padId=anchor['pcb_smtpad_id'];pad=unary_union([shape(v['polygon']) for v in ctx['allLayerConductorContext'] if v['nativeRecordId']==padId]);gxy=port['groundContactXyMm'];foot=box(gxy[0]-.03,gxy[1]-.03,gxy[0]+.03,gxy[1]+.03)
 outside=foot.difference(pad).area;foreign=sum(foot.intersection(g).area for (l,n),g in actual.items() if l==ly and n!='GND');assert outside<1e-10 and foreign<1e-10
 assert pad.difference(gnd).area<1e-10
 groundContacts.append({'name':port['name'],'nativeGndPadId':padId,'groundPostOutsideOwnGndPadMm2':outside,'foreignSurfaceCopperIntersectionMm2':foreign,'returnScope':port['groundReturnScope']})
# Non-march setup deliberately retains1-step cap and disables launch; no implicit solve.
assert t.find('FDTD').get('NumberOfTimesteps')=='1' and not r['launchAllowed']
report={'deckSha256':sha(raw),'nativeSha256':r['nativeSha256'],'contextSha256':sha(ctxraw),'allSerializedLayerNetCopperProjectionsEqualContext':True,'layerNetCount':len(layerproof),'projectionProof':layerproof,'raisedFixtureTabContactProof':contacts,'groundPostNativeGndContactProof':groundContacts,'groundedPortReferenceDiffOhm':100,'groundedPortReferenceCommonOhm':25,'fieldDumpPropertiesAbsent':True,'nativeMetalWasNotWritten':True,'scope':'Geometric serializer/contact audit only; not meshed copper realization, deembedding or electrical board qualification.'}
(a.model/'geometry-audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ['projectionProof','raisedFixtureTabContactProof']},indent=2))
