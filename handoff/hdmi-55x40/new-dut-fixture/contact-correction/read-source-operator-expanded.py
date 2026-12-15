import pathlib,base64,zlib,struct,json,hashlib,numpy as np
from xml.etree import ElementTree as E
p=pathlib.Path('/workspace/hdmi-ms-dut-fixture/source-air100-operator');raw=(p/'operator_dump.vtr').read_bytes();t=E.fromstring(raw);arrays={};coords=[]
for q in t.findall('.//DataArray'):
 text=''.join((q.text or '').split());n=struct.unpack('<I',base64.b64decode(text[:8])[:4])[0];hs=4*(3+n);cut=4*((hs+2)//3);vals=struct.unpack('<'+'I'*(3+n),base64.b64decode(text[:cut])[:hs]);data=base64.b64decode(text[cut:]);parts=[];offset=0
 for count in vals[3:]:parts.append(zlib.decompress(data[offset:offset+count]));offset+=count
 v=np.frombuffer(b''.join(parts),dtype={'Float32':'<f4','Float64':'<f8'}[q.get('type')]);arrays[q.get('Name')]=v
 if q in t.findall('.//Coordinates/DataArray'):coords.append(v*1000)
dims=tuple(len(v) for v in coords[::-1])+(3,);vv=arrays['vv'].reshape(dims).astype(float);vi=arrays['vi'].reshape(dims).astype(float);deck=E.fromstring((p/'deck.xml').read_bytes());rows=[]
for le in deck.findall('.//LumpedElement'):
 axis=int(le.get('Direction'));assert axis==1;b=le.find('Primitives/Box');low=[float(b.find('P1').get(k)) for k in 'XYZ'];high=[float(b.find('P2').get(k)) for k in 'XYZ'];low,high=np.minimum(low,high),np.maximum(low,high)
 low[[0,2]]-=.1;high[[0,2]]+=.1
 xs=np.flatnonzero((coords[0]>=low[0]-1e-9)&(coords[0]<=high[0]+1e-9));zs=np.flatnonzero((coords[2]>=low[2]-1e-9)&(coords[2]<=high[2]+1e-9));ys=np.flatnonzero(((coords[1][1:]+coords[1][:-1])/2>=low[1]-1e-9)&((coords[1][1:]+coords[1][:-1])/2<=high[1]+1e-9));branches=[];pec=0;free=0;redges=[]
 for z in zs:
  for x in xs:
   total=0
   for y in ys:
    w=vv[z,y,x,axis];v=vi[z,y,x,axis]
    if abs(w)<1e-12 and abs(v)<1e-12:pec+=1;continue
    if abs(1-w)<1e-12:free+=1;total=np.inf;continue
    R=v/(1-w);assert R>0;redges.append(R);total+=R
   branches.append(total)
 finite=[r for r in branches if np.isfinite(r) and r>0];eq=1/sum(1/r for r in finite) if finite else None
 rows.append({'name':le.get('Name'),'xmlRohm':float(le.get('R')),'equivalentOhmUnderRectangularSeriesParallelInterpretation':eq,'xyzSelectedCounts':[len(xs),len(ys),len(zs)],'PECedgeCount':pec,'unresistedAirEdgeCount':free,'finiteParallelBranches':len(finite),'edgeResistanceRangeOhm':[min(redges),max(redges)] if redges else None})
(p/'readback-expanded.json').write_text(json.dumps({'scope':'Native resistor realization diagnostic on isolated air coupon. Series/parallel interpretation requires electrode equipotential and complete selected branch support; not accepted sourcecurrent calibration.','operatorSha256':hashlib.sha256(raw).hexdigest(),'rows':rows},indent=2)+'\n');print((p/'readback-expanded.json').read_text())
