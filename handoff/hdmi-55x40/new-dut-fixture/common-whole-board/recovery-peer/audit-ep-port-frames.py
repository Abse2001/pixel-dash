#!/usr/bin/env python3
"""Static serialized R/probe/excitation frame readback; no field solve."""
import argparse,pathlib,gzip,xml.etree.ElementTree as E,json,hashlib
p=argparse.ArgumentParser();p.add_argument('model',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();r=json.loads((a.model/'receipt.json').read_bytes());props={};fd=None
with gzip.open(a.model/'deck.xml.gz','rb') as f:
 for ev,q in E.iterparse(f,events=['end']):
  if q.tag=='FDTD':fd=E.fromstring(E.tostring(q));q.clear()
  elif q.get('Name') and q.find('Primitives') is not None:
   if q.tag in ['LumpedElement','ProbeBox','Excitation']:props[q.get('Name')]=E.fromstring(E.tostring(q))
   q.clear()
def bounds(q):return [[float(q.find('Primitives/Box/'+side).get(k)) for k in 'XYZ'] for side in ['P1','P2']]
def eq(a,b):assert all(abs(x-y)<1e-12 for ar,br in zip(a,b) for x,y in zip(ar,br)),(a,b)
rows=[]
for port in r['sourceAndReceiverPorts']:
 name=port['name'];axis=port['axis'];xyP=port['PxyMm'];xyN=port['NxyMm'];z=port['fixtureZmm'];star=[(p+n)/2 for p,n in zip(xyP,xyN)];sign=1 if xyN[axis]>xyP[axis] else -1
 for leg,xy,w in [('P',xyP,sign),('N',xyN,-sign)]:
  lo=[xy[0]-.03,xy[1]-.03,z-.03];hi=[xy[0]+.03,xy[1]+.03,z+.03];lo[axis]=min(star[axis],xy[axis]);hi[axis]=max(star[axis],xy[axis]);rr=props[name+'_'+leg+'_R'];assert float(rr.get('R'))==50 and int(rr.get('Direction'))==axis;eq(bounds(rr),[lo,hi])
  u=props[name+'_'+leg+'_ut'];assert u.get('Type')=='0' and int(u.get('Weight'))==w and u.get('NormDir')=='-1';ul=star+[z];uh=ul.copy();ul[axis]=lo[axis];uh[axis]=hi[axis];eq(bounds(u),[ul,uh])
  cur=props[name+'_'+leg+'_it'];assert cur.get('Type')=='1' and int(cur.get('Weight'))==w and int(cur.get('NormDir'))==axis;il=lo.copy();ih=hi.copy();il[axis]=ih[axis]=(star[axis]+xy[axis])/2;eq(bounds(cur),[il,ih])
  if name==r['excitedPort']:
   ex=props['source_excite_'+leg];vec=[float(v) for v in ex.get('Excite').split(',')];expected=[0.,0.,0.];expected[axis]=sign;assert vec==expected and ex.get('Type')=='0';eq(bounds(ex),[lo,hi])
  rows.append({'port':name,'leg':leg,'axis':axis,'voltageAndCurrentWeight':w,'RboxAndProbeCoordinatesMatchNativeTerminalStar':True})
assert len([q for q in props if q.startswith('source_excite_')])==2 and len(rows)==16
assert fd.find('Excitation').attrib=={'Type':'0','f0':'5000000000','fc':'5000000000'}
out={'checkerSha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),'deckSha256':r['deckSha256'],'portFrames':rows,'actualExcitedPort':r['excitedPort'],'onlyTwoDrivenLegs':True,'globalGaussianF0FcHz':[5000000000,5000000000],'nativeOperatorHSignAndReferenceCalibrationEstablishedByThisStaticCheck':False,'scope':'Declared XML coordinates/signs only. Native discretized port direction, resistance and waveform normalization must be verified independently.'};a.output.write_text(json.dumps(out,indent=2)+'\n');print('PASS16 actual R/probe frames and2driven-leg frames; no operator qualification')
