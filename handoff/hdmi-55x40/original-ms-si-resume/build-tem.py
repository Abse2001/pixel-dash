#!/usr/bin/env python3
"""New ideal homogeneous two-conductor TEM reference; NOT any historical or PCB deck."""
import argparse,pathlib,json,hashlib,math
from xml.etree import ElementTree as E
p=argparse.ArgumentParser();p.add_argument('output',type=pathlib.Path);p.add_argument('--load',type=float,default=100);p.add_argument('--step',type=float,default=.25);p.add_argument('--length',type=float,default=40);p.add_argument('--steps',type=int,default=12000);a=p.parse_args()
assert not a.output.exists();a.output.mkdir()
z0=376.730313668; width=z0/100; h=1.; length=a.length
root=E.Element('openEMS');fd=E.SubElement(root,'FDTD',NumberOfTimesteps=str(a.steps),endCriteria=str(10**(-44.76/10)),f_max='10000000000',OverSampling='4')
E.SubElement(fd,'Excitation',Type='0',f0='5000000000',fc='5000000000')
E.SubElement(fd,'BoundaryCond',xmin='1',xmax='1',ymin='1',ymax='1',zmin='0',zmax='0')
cs=E.SubElement(root,'ContinuousStructure',CoordSystem='0');grid=E.SubElement(cs,'RectilinearGrid',DeltaUnit='.001')
for axis,extent in [('X',width),('Y',length),('Z',h)]:
 n=math.ceil(extent/a.step);E.SubElement(grid,axis+'Lines').text=','.join(format(extent*i/n,'.17g') for i in range(n+1))
props=E.SubElement(cs,'Properties');counter=0
def prop(kind,name,attrs,start,stop):
 global counter
 q=E.SubElement(props,kind,dict(ID=str(counter),Name=name,**attrs));counter+=1
 b=E.SubElement(E.SubElement(q,'Primitives'),'Box',Priority='10')
 for label,pt in [('P1',start),('P2',stop)]:E.SubElement(b,label,{k:format(v,'.17g') for k,v in zip('XYZ',pt)})
for n,y,R in [(1,a.step,100.),(2,length-a.step,a.load)]:
 if R>0:prop('LumpedElement','resist'+str(n),{'Direction':'2','Caps':'1','R':str(R)},(0,y,0),(width,y,h))
 else:prop('Metal','short'+str(n),{},(0,y,0),(width,y,h))
 prop('ProbeBox','port_ut_'+str(n),{'Type':'0','Weight':'-1','NormDir':'-1'},(width/2,y,0),(width/2,y,h))
 # Standard lumped-resistor contour, not an interior traveling-wave current.
 prop('ProbeBox','port_it_'+str(n),{'Type':'1','Weight':'1','NormDir':'2'},(0,y, h/2),(width,y,h/2))
prop('Excitation','source',{'Type':'0','Excite':'0,0,-1'},(0,a.step,0),(width,a.step,h))
for n,y in [(1,length*.25),(2,length*.5),(3,length*.75)]:prop('ProbeBox','voltage_'+str(n),{'Type':'0','Weight':'-1','NormDir':'-1'},(width/2,y,0),(width/2,y,h))
prop('ProbeBox','field_E',{'Type':'2','Weight':'1','NormDir':'-1'},(width/2,length*.5,h/2),(width/2,length*.5,h/2))
prop('ProbeBox','field_H',{'Type':'3','Weight':'1','NormDir':'-1'},(width/2,length*.5,h/2),(width/2,length*.5,h/2))
raw=E.tostring(root);(a.output/'deck.xml').write_bytes(raw)
(a.output/'input.json').write_text(json.dumps({'scope':'NEW ideal air TEM reference, PEC plates/PMC transverse boundaries; not original fixture or board','deckSha256':hashlib.sha256(raw).hexdigest(),'generatorSha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),'analyticZohm':z0*h/width,'speedMetersPerSecond':299792458,'widthMm':width,'heightMm':h,'lengthMm':length,'loadOhm':a.load,'targetStepMm':a.step,'steps':a.steps,'energyResidualStopDb':-44.76,'probeYmm':[length*.25,length*.5,length*.75],'boardQualified':False},indent=2)+'\n')
