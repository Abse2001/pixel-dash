"""Actual native PEC edge graph and contact-bypass resistor readback, no marching."""
import pathlib,json,gzip,hashlib,base64,zlib,struct,sys,numpy as np
from xml.etree import ElementTree as E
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
