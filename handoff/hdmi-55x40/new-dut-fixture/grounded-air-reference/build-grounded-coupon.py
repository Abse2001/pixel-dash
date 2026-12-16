#!/usr/bin/env python3
"""New grounded AIR reference. Not PCB/device calibration; two resistor legs share PEC ground."""
import pathlib,sys,json,hashlib,copy,math
from xml.etree import ElementTree as E
import numpy as np
p=pathlib.Path(__file__).parent;out=pathlib.Path(sys.argv[1]);load=float(sys.argv[2]);mode=sys.argv[3] if len(sys.argv)>3 else 'diff'
assert not out.exists() and load>0 and math.isfinite(load) and mode in ['diff','common']
base=(p/'source-air100-outward/deck.xml').read_bytes();old=E.fromstring(base);root=E.Element('openEMS');fd=copy.deepcopy(old.find('FDTD'));fd.set('NumberOfTimesteps','80000');fd.set('endCriteria','1e-100');root.append(fd)
cs=E.SubElement(root,'ContinuousStructure',CoordSystem='0');grid=E.SubElement(cs,'RectilinearGrid',DeltaUnit='.001');props=E.SubElement(cs,'Properties');counter=0
x=-21.024972;yp=-16.550058;yn=-16.049932;mid=(yp+yn)/2
axes=[]
for k,c,lo,hi,critical in [('X',x,x-4,x+4,[x-.03,x,x+.03]),('Y',mid,mid-4,mid+4,list(np.linspace(yp,mid,11))+list(np.linspace(mid,yn,11))+[yp-.06,yn+.06]),('Z',0,-2.5,3.5,[0,.44,.45,.46,.4812,.4987,.5162,.77,.8,.83])]:
 vals=sorted(list(np.arange(lo,hi+.001,.2))+[lo,hi]+critical);v=[]
 for a in vals:
  if v and a-v[-1]<.003:
   if a in critical:v[-1]=a
  else:v.append(a)
 axes.append(v);E.SubElement(grid,k+'Lines').text=','.join(format(a,'.17g') for a in v)
def prop(tag,name,attrs={}):
 global counter
 counter+=1;q=E.SubElement(props,tag,Name=name,ID=str(counter),**attrs);E.SubElement(q,'Primitives');return q
def box(q,lo,hi):
 b=E.SubElement(q.find('Primitives'),'Box',Priority='30');E.SubElement(b,'P1',**dict(zip('XYZ',map(str,lo))));E.SubElement(b,'P2',**dict(zip('XYZ',map(str,hi))))
q=prop('Metal','P_N_outward_contacts')
for y,sign in [(yp,-1),(yn,1)]:box(q,[x-.03,y+min(0,sign*.06),.44],[x+.03,y+max(0,sign*.06),.83])
g=prop('Metal','local_PEC_ground')
box(g,[x-1.5,mid-1.25,0],[x+1.5,mid+1.25,0]);box(g,[x-.03,mid,0],[x+.03,mid,.83])
for side,z,R in [('source',.8,100.),('load',.45,load)]:
 for leg,y,w in [('P',yp,1),('N',yn,-1)]:
  low=min(y,mid);high=max(y,mid);q=prop('LumpedElement',side+'_'+leg+'_R',{'Direction':'1','Caps':'1','R':str(R/2)});box(q,[x-.03,low,z-.01],[x+.03,high,z+.01])
  if side=='source':
   q=prop('Excitation',side+'_'+leg+'_excite',{'Type':'0','Excite':'0,'+str(1 if mode=='diff' else w)+',0'});box(q,[x-.03,low,z-.01],[x+.03,high,z+.01])
  q=prop('ProbeBox',side+'_'+leg+'_ut',{'Type':'0','Weight':str(w),'NormDir':'-1'});box(q,[x,low,z],[x,high,z])
  cy=(y+mid)/2;q=prop('ProbeBox',side+'_'+leg+'_it',{'Type':'1','Weight':str(w),'NormDir':'1'});box(q,[x-.03,cy,z-.01],[x+.03,cy,z+.01])
raw=E.tostring(root);out.mkdir();(out/'deck.xml').write_bytes(raw);sha=lambda b:hashlib.sha256(b).hexdigest();(out/'input.json').write_text(json.dumps({'deckSha256':sha(raw),'generatorSha256':sha(pathlib.Path(__file__).read_bytes()),'parentOutwardAirDeckSha256':sha(base),'loadOhmDifferential':load,'loadOhmEachLeg':load/2,'sourceOhmEachLeg':50,'commonModeReferenceOhm':25,'drive':mode,'cells':math.prod(map(len,axes)),'dimensions':list(map(len,axes)),'groundBladeYmm':mid,'groundPlaneZmm':0,'scope':'NEW isolated grounded AIR reference, no DUT calibration transfer. PEC ground plane/blade ties both resistor midpoints. Two50ohm source legs, each loadR/2. No device/board pass. Native PEC groundpath and resistor realization require operator proof.','boardQualified':False},indent=2)+'\n');print((out/'input.json').read_text())
