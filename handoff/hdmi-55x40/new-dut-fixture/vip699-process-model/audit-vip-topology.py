"""Actual native PEC edge graph and contact-bypass resistor readback, no marching."""
import pathlib,json,gzip,hashlib,base64,zlib,struct,sys,numpy as np
from xml.etree import ElementTree as E
from manufacturing_deck import load_deck
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
p=pathlib.Path(sys.argv[1]);raw=(p/'operator_dump.vtr').read_bytes();t=E.fromstring(raw);data={};coords=[]
for a in t.findall('.//DataArray'):
 if a.get('Name') not in ['vv','vi'] and a not in t.findall('.//Coordinates/DataArray'):continue
 text=''.join((a.text or '').split());n=struct.unpack('<I',base64.b64decode(text[:8])[:4])[0];h=4*(3+n);cut=4*((h+2)//3);v=struct.unpack('<'+'I'*(3+n),base64.b64decode(text[:cut])[:h]);b=base64.b64decode(text[cut:]);chunks=[];off=0
 for count in v[3:]:chunks.append(zlib.decompress(b[off:off+count]));off+=count
 q=np.frombuffer(b''.join(chunks),dtype={'Float32':'<f4','Float64':'<f8'}[a.get('type')]);assert np.isfinite(q).all()
 if a in t.findall('.//Coordinates/DataArray'):coords.append(q*1000)
 else:data[a.get('Name')]=q
X,Y,Z=[len(c) for c in coords];dims=(Z,Y,X,3);vv=data['vv'].reshape(dims);vi=data['vi'].reshape(dims);count=X*Y*Z
pec=(vv==0)&(vi==0);starts=[];ends=[]
for axis in range(3):
 indices=np.argwhere(pec[...,axis]);indices=indices[indices[:,2-axis]<[Z,Y,X][2-axis]-1];orig=(indices[:,0]*Y+indices[:,1])*X+indices[:,2];step=[1,X,X*Y][axis];starts.append(orig);ends.append(orig+step)
rr=np.concatenate(starts);cc=np.concatenate(ends);graph=sp.csr_matrix((np.ones(len(rr),dtype=np.int8),(rr,cc)),shape=(count,count));components,labels=connected_components(graph,directed=False)
def node(ijk):return (int(ijk[2])*Y+int(ijk[1]))*X+int(ijk[0])
def index(xyz):return [int(np.argmin(abs(c-v))) for c,v in zip(coords,xyz)]
meta=json.loads((p/'receipt.json').read_bytes());deck=E.fromstring(load_deck(p));axes=[np.fromstring(deck.find('.//'+k+'Lines').text,sep=',') for k in 'XYZ'];assert all(np.max(abs(a-b))<1e-9 for a,b in zip(axes,coords))
term={}
for port in meta['sourceAndReceiverPorts']:
 term[port['name']]={}
 for leg in ['P','N']:
  xyz=port[leg+'xyMm']+[port['fixtureZmm']];j=index(xyz);term[port['name']][leg]={'requestedMm':xyz,'indexXYZ':j,'actualGridNodeMm':[float(c[i]) for c,i in zip(coords,j)],'pecComponent':int(labels[node(j)])}
ground={}
for port in meta['sourceAndReceiverPorts']:
 xy=np.mean([port['PxyMm'],port['NxyMm']],axis=0).tolist();j=index(xy+[port['fixtureZmm']]);anchor=port['groundAnchorPad'];k=index(port['groundContactXyMm']+[.4987 if anchor['layer']=='top' else -.4987]);ground[port['name']]={'starComponent':int(labels[node(j)]),'anchorComponent':int(labels[node(k)])}
signalRoots={}
top={}
for lane in ['TX0','TX1','TX2','CLK']:
 for leg in ['P','N']:
  source=term['source_'+lane][leg]['pecComponent'];receiver=term['receiver_'+lane][leg]['pecComponent'];top[lane+'_'+leg+'_sourceToReceiverContinuous']=source==receiver;signalRoots['HDMI0_'+lane+'_'+leg]=source
top['eightSignalComponentsDistinct']=len(set(signalRoots.values()))==8
groots={v['starComponent'] for v in ground.values()}|{v['anchorComponent'] for v in ground.values()};top['allEightStarAndNativeGroundAnchorsContinuous']=len(groots)==1;top['allSignalsIsolatedFromGround']=not bool(groots&set(signalRoots.values()))
Rproof=[]
for le in deck.findall('.//LumpedElement'):
 axis=int(le.get('Direction'));b=le.find('Primitives/Box');lo=np.array([float(b.find('P1').get(k)) for k in 'XYZ']);hi=np.array([float(b.find('P2').get(k)) for k in 'XYZ']);lo,hi=np.minimum(lo,hi),np.maximum(lo,hi);indices=[]
 for k,c in enumerate(coords):
  where=(c[:-1]+c[1:])/2 if k==axis else c;indices.append(np.flatnonzero((where>=lo[k]-1e-9)&(where<=hi[k]+1e-9)))
 edges=[];shorted=0;bad=0
 for x in indices[0]:
  for y in indices[1]:
   for z in indices[2]:
    w=float(vv[z,y,x,axis]);v=float(vi[z,y,x,axis]);a=[int(x),int(y),int(z)];b=a.copy();b[axis]+=1;u=int(labels[node(a)]);vtx=int(labels[node(b)])
    if u==vtx:shorted+=1;continue
    if abs(1-w)<1e-12 or v<=0:bad+=1;continue
    edges.append((u,vtx,(1-w)/v))
 port=next(v for v in meta['sourceAndReceiverPorts'] if le.get('Name') in [v['name']+'_P_R',v['name']+'_N_R']);leg='P' if le.get('Name').endswith('_P_R') else 'N';rp=term[port['name']][leg]['pecComponent'];rn=ground[port['name']]['starComponent'];eq=None
 if rp!=rn and not bad:
  roots=sorted({a for a,b,g in edges}|{b for a,b,g in edges});lookup={r:i for i,r in enumerate(roots)};M=np.zeros((len(roots),len(roots)))
  for a,b,g in edges:
   i=lookup[a];j=lookup[b];M[i,i]+=g;M[j,j]+=g;M[i,j]-=g;M[j,i]-=g
  if rp in lookup and rn in lookup:
   fixed=[lookup[rp],lookup[rn]];free=[i for i in range(len(roots)) if i not in fixed];V=np.zeros(len(roots));V[fixed]=[1,0]
   try:V[free]=np.linalg.solve(M[np.ix_(free,free)],-M[np.ix_(free,fixed)]@V[fixed]);eq=float(1/(M@V)[lookup[rp]])
   except np.linalg.LinAlgError:pass
 Rproof.append({'name':le.get('Name'),'xmlOhm':float(le.get('R')),'actualOperatorPecNetworkEquivalentOhm':eq,'bypassedResistorEdges':shorted,'invalidOrUnresistedSelectedEdges':bad,'otherLumpedResistorRemovedForReadback':True})
# Test actual PEC components against interior points of all other native net polygons.
import shapely
from shapely.geometry import shape
from shapely.ops import unary_union
from collections import defaultdict
ctx=json.loads(gzip.decompress(pathlib.Path(sys.argv[2]).read_bytes()));nativeGroups=defaultdict(list)
for row in ctx['allLayerConductorContext']:nativeGroups[(row['layer'],row['net'])].append(shape(row['polygon']))
foreign=[];sampled=[];layers=['top','inner1','inner2','inner3','inner4','bottom'];zc=[.4987,.3742,.109,-.109,-.3742,-.4987]
for ly,zpos in zip(layers,zc):
 zidx=int(np.argmin(abs(coords[2]-zpos)));points=[];roots=[]
 for axis in [0,1]:
  ij=np.argwhere(pec[zidx,:,:,axis]);ij=ij[ij[:,1-axis]<[X,Y][axis]-1]
  for y,x in ij:
   point=[coords[0][x],coords[1][y]];point[axis]=(coords[axis][[x,y][axis]]+coords[axis][[x,y][axis]+1])/2;points.append(point);roots.append(int(labels[node([x,y,zidx])]))
 pts=np.array(points);roots=np.array(roots)
 for (layer,net),gs in nativeGroups.items():
  if layer!=ly or net in signalRoots:continue
  region=unary_union(gs).buffer(-.001);inside=shapely.contains_xy(region,pts[:,0],pts[:,1]);sampled.append({'layer':ly,'net':net,'interiorPecEdgeSamples':int(inside.sum())})
  bad=inside&np.isin(roots,list(signalRoots.values()))
  if bad.any():foreign.append({'layer':ly,'net':net,'sampleCount':int(bad.sum()),'firstXYmm':pts[bad][0].tolist(),'component':int(roots[bad][0])})
top['noSignalComponentAliasesForeignNativeCopper']=not foreign
top['all16LegResistorsRealizeNominalWithin1ppmFloat32Precision']=all(v['actualOperatorPecNetworkEquivalentOhm'] is not None and abs(v['actualOperatorPecNetworkEquivalentOhm']/v['xmlOhm']-1)<1e-6 and v['bypassedResistorEdges']==0 and v['invalidOrUnresistedSelectedEdges']==0 for v in Rproof)
result={'nativeSha256':meta['nativeSha256'],'deckSha256':meta['deckSha256'],'operatorSha256':hashlib.sha256(raw).hexdigest(),'nodes':count,'pecEdges':len(rr),'pecComponents':int(components),'terminals':term,'groundStarsAndAnchors':ground,'signalNetComponents':signalRoots,'topology':top,'resistors':Rproof,'foreignCopperAliases':foreign,'foreignCuInteriorSamples':sampled,'topologyPassed':all(top.values()),'scope':'Actual finite-grid PEC topology/DC resistor support, NOT continuous-nativeboard connectivity, ACcalibration or physicalreceiver qualification.'};(p/'pec-topology.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

sys.exit(0 if result['topologyPassed'] else 1)
