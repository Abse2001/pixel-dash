#!/usr/bin/env python3
"""Raw two-drive wave matrix with explicit native signs/scales; no implicit calibration or S-pass."""
import argparse,pathlib,json,hashlib,io
import numpy as np
sha=lambda b:hashlib.sha256(b).hexdigest()
def transform(a,f,lo,hi):
 a=np.asarray(a);assert a.ndim==2 and a.shape[1]==2 and np.isfinite(a).all() and np.all(np.diff(a[:,0])>0)
 assert a[0,0]<=lo<hi<=a[-1,0];t=np.r_[lo,a[(a[:,0]>lo)&(a[:,0]<hi),0],hi];v=np.interp(t,a[:,0],a[:,1]);return np.trapezoid(v*np.exp(-2j*np.pi*f*t),t)
def waves(dataset,convention,f):
 traces=[dataset[k] for k in ['source_ut','source_it','receiver_ut','receiver_it']];lo=max(q[0,0] for q in traces);hi=min(q[-1,0] for q in traces);vals=[transform(v,f,lo,hi) for v in traces];a=[];b=[]
 for k,port in enumerate(['source','receiver']):
  c=convention[port];assert c['intoDutCurrentSign'] in [-1,1] and c['currentScale']>0 and c['voltageScale']>0 and c['referenceOhm']>0
  V=vals[2*k]*c['voltageScale'];I=vals[2*k+1]*c['intoDutCurrentSign']*c['currentScale'];Z=c['referenceOhm'];a.append((V+Z*I)/(2*np.sqrt(Z)));b.append((V-Z*I)/(2*np.sqrt(Z)))
 return np.array(a),np.array(b)
def solve(first,second,convention,f):
 ac=[];bc=[]
 for dataset in [first,second]:
  a,b=waves(dataset,convention,f);ac.append(a);bc.append(b)
 A=np.stack(ac,axis=1);B=np.stack(bc,axis=1);cond=np.linalg.cond(A);assert np.isfinite(cond) and cond<1e6,'independent-drive matrix singular/ill-conditioned';return B@np.linalg.inv(A),float(cond)
def selftest():
 t=np.arange(0,2e-9,1e-12);h=t+.5e-12
 pulse=lambda x:np.exp(-((x-.5e-9)/.08e-9)**2)*np.cos(2*np.pi*3e9*(x-.5e-9))
 conv={p:{'voltageScale':1,'currentScale':1,'intoDutCurrentSign':1,'referenceOhm':100} for p in ['source','receiver']};data=[]
 for excitation in [0,1]:
  d={}
  for k,port in enumerate(['source','receiver']):
   at=lambda x:pulse(x) if k==excitation else np.zeros_like(x)
   bt=lambda x:.1*pulse(x-20e-12) if k==excitation else .85*pulse(x-100e-12)
   d[port+'_ut']=np.column_stack((t,10*(at(t)+bt(t))));d[port+'_it']=np.column_stack((h,(at(h)-bt(h))/10))
  data.append(d)
 errors=[]
 for f in [.7425e9,1.485e9,2.97e9,4e9,5e9]:
  S,cond=solve(*data,conv,f);expected=np.array([[.1*np.exp(-2j*np.pi*f*20e-12),.85*np.exp(-2j*np.pi*f*100e-12)],[.85*np.exp(-2j*np.pi*f*100e-12),.1*np.exp(-2j*np.pi*f*20e-12)]]);err=float(abs(S-expected).max());assert err<1e-6;errors.append({'frequencyHz':f,'maxComplexError':err,'driveConditionNumber':cond})
 rejected=False
 try:solve(data[0],data[0],conv,1.485e9)
 except AssertionError:rejected=True
 assert rejected
 bad=data[0]['source_ut'].copy();bad[[0,1]]=bad[[1,0]];rejected=False
 try:transform(bad,1.485e9,0,1e-9)
 except AssertionError:rejected=True
 assert rejected
 return {'scope':'Synthetic algebra/time-stagger verification only. NOT original native traces/board simulation.','nativeHalfSampleOffsetSeconds':.5e-12,'cases':errors,'sameDriveSingularNegativeRejected':True,'nonmonotonicTimeNegativeRejected':True,'boardQualified':False}
p=argparse.ArgumentParser();p.add_argument('--selftest',action='store_true');p.add_argument('--runs',nargs=2,type=pathlib.Path);p.add_argument('--conventions',type=pathlib.Path);p.add_argument('--frequencies',nargs='+',type=float,default=[.7425e9,1.485e9,2.97e9,4e9]);a=p.parse_args()
if a.selftest:print(json.dumps(selftest(),indent=2));raise SystemExit()
assert a.runs and a.conventions,'Two actual run directories and independently determined native current conventions are required'
conv=json.loads(a.conventions.read_bytes());data=[];receipts=[]
for folder in a.runs:
 r=json.loads((folder/'run-receipt.json').read_bytes());d={}
 for name in ['source_ut','source_it','receiver_ut','receiver_it']:
  raw=(folder/name).read_bytes();assert sha(raw)==r['terminalSha256'][name];d[name]=np.loadtxt(io.BytesIO(raw),comments=('%','#'))
 assert r['nativeSha256']==conv['nativeSha256'] and r['fixtureInvariantSha256']==conv['fixtureInvariantSha256'];data.append(d);receipts.append(r)
assert receipts[0]['excitedPort']!=receipts[1]['excitedPort'] and {r['excitedPort'] for r in receipts}=={'source','receiver'}
rows=[]
for f in a.frequencies:
 S,cond=solve(*data,conv,f);rows.append({'frequencyHz':f,'rawSReal':S.real.tolist(),'rawSImag':S.imag.tolist(),'driveConditionNumber':cond})
print(json.dumps({'nativeSha256':conv['nativeSha256'],'fixtureInvariantSha256':conv['fixtureInvariantSha256'],'scope':'Explicit signed/scaled raw native wave ratios only; calibration/deembedding not applied, no electrical pass.','rows':rows,'calibrationApplied':False,'deembeddingApplied':False,'boardQualified':False},indent=2))
