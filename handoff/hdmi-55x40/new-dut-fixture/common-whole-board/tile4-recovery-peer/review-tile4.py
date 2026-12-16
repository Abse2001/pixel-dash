#!/usr/bin/env python3
"""Read-only finite tiled serializer peer; never launches EM or asserts operator equality."""
import argparse,gzip,json,pathlib,hashlib,collections,xml.etree.ElementTree as E
import numpy as np,shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
p=argparse.ArgumentParser();p.add_argument('parent',type=pathlib.Path);p.add_argument('tiled',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();H=lambda b:hashlib.sha256(b).hexdigest()
def read(d):
 r=json.loads((d/'receipt.json').read_bytes());groups={};headers={};other={};grid=None;rootAttrs={};h=hashlib.sha256()
 with gzip.open(d/'deck.xml.gz','rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 assert h.hexdigest()==r['deckSha256']
 with gzip.open(d/'deck.xml.gz','rb') as f:
  for ev,q in E.iterparse(f,events=['end']):
   name=q.get('Name','')
   if name.startswith('cu_') and q.find('Primitives') is not None:
    assert q.tag=='Metal';gs=[];attrs=[]
    for v in q.find('Primitives'):
     assert v.tag=='LinPoly';attrs.append(tuple(sorted(v.attrib.items())));gs.append(Polygon([(float(x.get('X1')),float(x.get('X2'))) for x in v.findall('Vertex')]))
    assert len(set(attrs))==1;groups[name]=gs;headers[name]={'tag':q.tag,'propertyAttributes':q.attrib.copy(),'primitiveAttributes':attrs[0],'nonPrimitiveChildren':[E.tostring(x).decode() for x in q if x.tag!='Primitives']};q.clear()
   elif name and q.find('Primitives') is not None:other[name]=E.tostring(q).decode();q.clear()
   elif q.tag=='RectilinearGrid':grid=E.tostring(q).decode();rootAttrs['grid']=q.attrib.copy();rootAttrs['axes']={k:np.array([float(x) for x in q.find(k+'Lines').text.split(',')]) for k in 'XYZ'};q.clear()
   elif q.tag=='FDTD':rootAttrs['FDTD']=E.tostring(q).decode();q.clear()
 return r,groups,headers,other,grid,rootAttrs
r0,g0,h0,o0,grid0,roots0=read(a.parent);r1,g1,h1,o1,grid1,roots1=read(a.tiled);assert r0['nativeSha256']==r1['nativeSha256']=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';assert r1['representationOnlyParentDeckSha256']==r0['deckSha256'];assert set(g0)==set(g1) and h0==h1 and o0==o1 and grid0==grid1 and roots0['FDTD']==roots1['FDTD'];proof=[]
for name in g0:
 d=unary_union(g0[name]).symmetric_difference(unary_union(g1[name])).area;assert d<1e-8,(name,d);proof.append({'property':name,'parentPrimitiveCount':len(g0[name]),'tilePrimitiveCount':len(g1[name]),'differenceMm2':d})
x,y=roots0['axes']['X'],roots0['axes']['Y'];xx,yy=np.meshgrid(x,y,indexing='ij');sets=[('gridnodes',xx.ravel(),yy.ravel())];xx,yy=np.meshgrid((x[:-1]+x[1:])/2,y,indexing='ij');sets.append(('XedgeMidpoints',xx.ravel(),yy.ravel()));xx,yy=np.meshgrid(x,(y[:-1]+y[1:])/2,indexing='ij');sets.append(('YedgeMidpoints',xx.ravel(),yy.ravel()));samples=[]
for ly in ['top','inner1','inner2','inner3','inner4','bottom']:
 polys0=[v for k,vs in g0.items() if k.startswith('cu_'+ly+'_') for v in vs];polys1=[v for k,vs in g1.items() if k.startswith('cu_'+ly+'_') for v in vs];t0,t1=STRtree(polys0),STRtree(polys1)
 for label,xs,ys in sets:
  pts=shapely.points(xs,ys)
  for pred in ['covered_by','within']:
   found=[]
   for tree in [t0,t1]:
    ids=tree.query(pts,predicate=pred);mask=np.zeros(len(pts),dtype=bool);mask[ids[0]]=True;found.append(mask)
   diff=np.flatnonzero(found[0]!=found[1]);samples.append({'layer':ly,'sampleSet':label,'predicate':pred,'samples':len(pts),'parentOccupied':int(found[0].sum()),'tiledOccupied':int(found[1].sum()),'mismatchCount':len(diff),'mismatches':[{'xyMm':[float(xs[i]),float(ys[i])],'parentOccupied':bool(found[0][i]),'tiledOccupied':bool(found[1][i])} for i in diff[:100]]})
print('sampledifferences',[(q['layer'],q['sampleSet'],q['predicate'],q['mismatchCount']) for q in samples if q['mismatchCount']],flush=True)
report={'checkerSha256':H(pathlib.Path(__file__).read_bytes()),'parentDeckSha256':r0['deckSha256'],'tiledDeckSha256':r1['deckSha256'],'nativeSha256':r0['nativeSha256'],'all1335CuPropertiesSameMetalPriorityAndZThickness':len(proof)==1335,'nonCuPropertiesByteEqual':True,'meshByteEqual':True,'fdtdExcitationBoundaryByteEqual':True,'propertyUnionProof':proof,'sampleOccupancy':samples,'totalLayerPredicateSamples':sum(q['samples'] for q in samples),'allBoundaryInclusiveSamplesEqual':all(q['mismatchCount']==0 for q in samples if q['predicate']=='covered_by'),'allStrictInteriorSamplesEqual':all(q['mismatchCount']==0 for q in samples if q['predicate']=='within'),'nativeOperatorGraphEqualityEstablished':False,'scope':'Finite continuous-geometry point predicates on actual XY gridnodes and both staggered XY edge-midpoint families for six copper layers. Boundary-inclusive covered_by and strict-interior within OR each actual serialized polygon separately. Not an openEMS PointInside implementation or all3D Yee/operator proof; via barrels and fixtures unchanged byte-for-byte.'};a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ['propertyUnionProof','sampleOccupancy']},indent=2))
