#!/usr/bin/env python3
"""Small isolated air coupon reusing actual DUT raised source; not full-DUT calibration."""
import pathlib,json,gzip,hashlib,copy,sys,math
from xml.etree import ElementTree as E
import numpy as np
p=pathlib.Path(__file__).parent;out=pathlib.Path(sys.argv[1]);R=float(sys.argv[2]);assert not out.exists() and math.isfinite(R) and R>0
orig=gzip.decompress((p/'tx2-partitioned-v3/deck.xml.gz').read_bytes());r=json.loads((p/'tx2-partitioned-v3/receipt.json').read_bytes());t=E.fromstring(orig);port=r['sourceAndReceiverPorts'][0];assert port['axis']==1;P=port['PxyMm'];N=port['NxyMm'];root=E.Element('openEMS');fd=copy.deepcopy(t.find('FDTD'));fd.set('NumberOfTimesteps','80000');root.append(fd);cs=E.SubElement(root,'ContinuousStructure',CoordSystem='0');grid=E.SubElement(cs,'RectilinearGrid',DeltaUnit='.001');axes=[]
for axis,c,lo,hi in [('X',P[0],P[0]-2,P[0]+2),('Y',(P[1]+N[1])/2,min(P[1],N[1])-2,max(P[1],N[1])+2),('Z',.65,-1.2,2.4)]:
 v=list(np.arange(lo,hi+.001,.2))+[lo,hi]
 if axis=='X':v+=list(np.linspace(c-.1,c+.1,9))+[c-.03,c,c+.03]
 if axis=='Y':v+=list(np.linspace(P[1],N[1],21))
 if axis=='Z':v+=list(np.arange(.4,.901,.025))+[.4812,.4987,.5162,.77,.8,.83]
 keep=[]
 for x in sorted(v):
  if not keep or x-keep[-1]>.003:keep.append(x)
 axes.append(keep);E.SubElement(grid,axis+'Lines').text=','.join(format(x,'.17g') for x in keep)
props=E.SubElement(cs,'Properties');old=t.find('.//Properties');wanted=['source_raised_contacts','source_R','source_excite','source_ut','source_it']
for name in wanted:props.append(copy.deepcopy(next(q for q in old if q.get('Name')==name)))
nextid=max(int(v.get('ID')) for v in props)+1
pad=E.SubElement(props,'Metal',Name='coupon_pad_bridges',ID=str(nextid));pr=E.SubElement(pad,'Primitives')
for xy in [P,N]:
 b=E.SubElement(pr,'Box',Priority='20');E.SubElement(b,'P1',X=str(xy[0]-.03),Y=str(xy[1]-.03),Z='.45');E.SubElement(b,'P2',X=str(xy[0]+.03),Y=str(xy[1]+.03),Z='.5162')
load=copy.deepcopy(next(q for q in old if q.get('Name')=='source_R'));load.set('ID',str(nextid+1));load.set('Name','known_load');load.set('R',str(R))
for v in load.findall('.//Box/P1'):v.set('Z','.44')
for v in load.findall('.//Box/P2'):v.set('Z','.46')
props.append(load)
for name,newname in [('source_ut','load_ut'),('source_it','load_it')]:
 q=copy.deepcopy(next(v for v in props if v.get('Name')==name));q.set('Name',newname);q.set('ID',str(nextid+2));nextid+=1
 for v in q.findall('.//Box/P1'):v.set('Z','.45' if name.endswith('ut') else '.44')
 for v in q.findall('.//Box/P2'):v.set('Z','.45' if name.endswith('ut') else '.46')
 props.append(q)
raw=E.tostring(root);out.mkdir();(out/'deck.xml').write_bytes(raw);sha=lambda b:hashlib.sha256(b).hexdigest();(out/'input.json').write_text(json.dumps({'deckSha256':sha(raw),'generatorSha256':sha(pathlib.Path(__file__).read_bytes()),'dutDeckSha256':sha(orig),'sourcePropertyNamesCopiedUnchanged':wanted,'sourceSourceNativeSha256':r['nativeSha256'],'loadOhm':R,'cells':math.prod(map(len,axes)),'scope':'Small isolated AIR reference with actual raised source properties; added .45mm-height known load. No substrate, neighboring copper, matched receiver fixture, or full-DUT deembedding inheritance.','boardQualified':False},indent=2)+'\n')
print((out/'input.json').read_text())
