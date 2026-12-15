"""DC resistor realization including transverse PEC bypass paths in native operator."""
import pathlib,base64,zlib,struct,json,hashlib,numpy as np
from xml.etree import ElementTree as E
p=pathlib.Path('/workspace/hdmi-ms-dut-fixture/source-air100-outward-operator');raw=(p/'operator_dump.vtr').read_bytes();t=E.fromstring(raw);arrays={};coords=[]
for q in t.findall('.//DataArray'):
 text=''.join((q.text or '').split());n=struct.unpack('<I',base64.b64decode(text[:8])[:4])[0];hs=4*(3+n);cut=4*((hs+2)//3);vals=struct.unpack('<'+'I'*(3+n),base64.b64decode(text[:cut])[:hs]);data=base64.b64decode(text[cut:]);parts=[];offset=0
 for count in vals[3:]:parts.append(zlib.decompress(data[offset:offset+count]));offset+=count
 v=np.frombuffer(b''.join(parts),dtype={'Float32':'<f4','Float64':'<f8'}[q.get('type')]);arrays[q.get('Name')]=v
 if q in t.findall('.//Coordinates/DataArray'):coords.append(v*1000)
dims=tuple(len(v) for v in coords[::-1])+(3,);vv=arrays['vv'].reshape(dims).astype(float);vi=arrays['vi'].reshape(dims).astype(float);deck=E.fromstring((p/'deck.xml').read_bytes());
import scipy.sparse as ss, scipy.sparse.linalg as sl
Z,Y,X=dims[:3];parent=np.arange(Z*Y*X)
def node(z,y,x):return (z*Y+y)*X+x
def find(v):
 while parent[v]!=v:parent[v]=parent[parent[v]];v=parent[v]
 return int(v)
def union(a,b):parent[find(b)]=find(a)
pec=(abs(vv)<1e-12)&(abs(vi)<1e-12)
for axis in range(3):
 for z,y,x in np.argwhere(pec[...,axis]):
  dest=[int(z),int(y),int(x)];dest[2-axis]+=1
  if dest[2-axis]<[Z,Y,X][2-axis]:union(node(int(z),int(y),int(x)),node(*dest))
reports=[]
for le in deck.findall('.//LumpedElement'):
 b=le.find('Primitives/Box');lo=np.array([float(b.find('P1').get(k)) for k in 'XYZ']);hi=np.array([float(b.find('P2').get(k)) for k in 'XYZ']);lo,hi=np.minimum(lo,hi),np.maximum(lo,hi);xs=np.flatnonzero((coords[0]>=lo[0]-1e-9)&(coords[0]<=hi[0]+1e-9));zs=np.flatnonzero((coords[2]>=lo[2]-1e-9)&(coords[2]<=hi[2]+1e-9));ys=np.flatnonzero(((coords[1][1:]+coords[1][:-1])/2>=lo[1]-1e-9)&((coords[1][1:]+coords[1][:-1])/2<=hi[1]+1e-9));edges=[];shorted=0
 for z in zs:
  for x in xs:
   for y in ys:
    w=vv[z,y,x,1];v=vi[z,y,x,1];assert abs(1-w)>1e-12 and v>0;R=v/(1-w);u=find(node(int(z),int(y),int(x)));vtx=find(node(int(z),int(y)+1,int(x)))
    if u==vtx:shorted+=1
    else:edges.append((u,vtx,1/R))
 P=[int(zs[len(zs)//2]),int(ys[0]),int(xs[len(xs)//2])];N=P.copy();N[1]=int(ys[-1]+1);rp=find(node(*P));rn=find(node(*N));assert rp!=rn;roots=sorted({u for u,v,g in edges}|{v for u,v,g in edges});idx={v:i for i,v in enumerate(roots)};M=np.zeros((len(roots),len(roots)))
 for u,v,g in edges:
  i=idx[u];j=idx[v];M[i,i]+=g;M[j,j]+=g;M[i,j]-=g;M[j,i]-=g
 fixed=[idx[rp],idx[rn]];free=[i for i in range(len(roots)) if i not in fixed];pot=np.zeros(len(roots));pot[fixed]=[1,0];pot[free]=np.linalg.solve(M[np.ix_(free,free)],-M[np.ix_(free,fixed)]@pot[fixed]);I=(M@pot)[idx[rp]];reports.append({'name':le.get('Name'),'xmlRohm':float(le.get('R')),'equivalentOhmIncludingAllNativePECEdgeUnions':float(1/I),'resistorEdgesBypassedByNativePECPaths':shorted,'resistorEdgesRemaining':len(edges),'otherResistorRemovedForThisDCReadback':True})
result={'scope':'Actual operator DC resistor network with all transverse PEC edges contracted; isolatedAIRcoupon only, no AC/source incident calibration.','operatorSha256':hashlib.sha256(raw).hexdigest(),'reports':reports};(p/'pec-network-readback.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
