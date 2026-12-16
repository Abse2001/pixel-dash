import pathlib,sys,struct,base64,zlib,json,hashlib,re,numpy as np
from xml.etree import ElementTree as E
a=pathlib.Path(sys.argv[1]);b=pathlib.Path(sys.argv[2]);output=pathlib.Path(sys.argv[3]);sha=lambda x:hashlib.sha256(x).hexdigest()
def arrays(p):
 raw=(p/'operator_dump.vtr').read_bytes();t=E.fromstring(raw);out={};ci=0
 for q in t.findall('.//DataArray'):
  name=q.get('Name');coord=q in t.findall('.//Coordinates/DataArray')
  if coord:name='coordinate_'+str(ci);ci+=1
  data=''.join((q.text or '').split());n=struct.unpack('<I',base64.b64decode(data[:8])[:4])[0];size=4*(3+n);cut=4*((size+2)//3);header=struct.unpack('<'+'I'*(3+n),base64.b64decode(data[:cut])[:size]);packed=base64.b64decode(data[cut:]);buf=[];offset=0
  for count in header[3:]:buf.append(zlib.decompress(packed[offset:offset+count]));offset+=count
  payload=b''.join(buf);out[name]={'bytes':payload,'type':q.get('type'),'components':q.get('NumberOfComponents')}
 return raw,out
ra,aa=arrays(a);rb,bb=arrays(b);assert aa.keys()==bb.keys();rows=[]
for name,v in aa.items():
 w=bb[name];assert v['type']==w['type'] and v['components']==w['components'] and v['bytes']==w['bytes'],name;rows.append({'array':name,'type':v['type'],'bytes':len(v['bytes']),'sha256':sha(v['bytes']),'exactlyEqual':True})
log=(b/'solver.log').read_text();enabled=re.findall(r'AABB_CULL_UPDATE_RECEIPT supported=(\d+) fallback=(\d+)',log);assert enabled;enabled=list(map(int,enabled[-1]));assert enabled[0]>0
r={'originalDeckSha256':sha((a/'deck.xml').read_bytes()),'patchedDeckSha256':sha((b/'deck.xml').read_bytes()),'inputDecksExactlyEqual':(a/'deck.xml').read_bytes()==(b/'deck.xml').read_bytes(),'originalOperatorFileSha256':sha(ra),'patchedOperatorFileSha256':sha(rb),'all5VectorAnd3CoordinateArraysByteEqual':True,'arrays':rows,'patchUpdateCounts':{'supported':enabled[0],'fallback':enabled[1]},'scope':'Representative concave/all-axis/signedheight/cut/transform operator control. Not fullboard operator or calibration.','physicsBoardQualified':False};assert r['inputDecksExactlyEqual'];output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='arrays'},indent=2))
