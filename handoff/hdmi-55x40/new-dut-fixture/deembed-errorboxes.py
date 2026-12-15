#!/usr/bin/env python3
"""Explicit equal-real-Z two-port error-box removal; no inferred calibration standards."""
import argparse,json,pathlib,hashlib
import numpy as np
def stot(s,z):
 assert np.shape(s)==(2,2) and np.isfinite(s).all() and z>0 and abs(s[1,0])>1e-12
 a,b,c,d=s[0,0],s[0,1],s[1,0],s[1,1]
 return np.array([[((1+a)*(1-d)+b*c)/(2*c),z*((1+a)*(1+d)-b*c)/(2*c)],[((1-a)*(1-d)-b*c)/(2*z*c),((1-a)*(1+d)+b*c)/(2*c)]])
def ttos(t,z):
 a,b,c,d=t.ravel();den=a+b/z+c*z+d;assert abs(den)>1e-12
 return np.array([[(a+b/z-c*z-d)/den,2*np.linalg.det(t)/den],[2/den,(-a+b/z-c*z+d)/den]])
def deembed(measured,left,right,z):
 assert np.linalg.cond(left)<1e8 and np.linalg.cond(right)<1e8
 return ttos(np.linalg.solve(left,stot(measured,z))@np.linalg.inv(right),z)
def test():
 rows=[]
 for f in [.7425e9,1.485e9,2.97e9,4e9,5e9]:
  z=100.;theta=2*np.pi*f*100e-12;dut=np.array([[np.cos(theta),1j*z*np.sin(theta)],[1j*np.sin(theta)/z,np.cos(theta)]]);left=np.array([[1.,10.],[0,1.]]);right=np.array([[1,0],[1j*2*np.pi*f*.3e-12,1]])
  raw=ttos(left@dut@right,z);out=deembed(raw,left,right,z);expected=ttos(dut,z);err=float(abs(out-expected).max());assert err<1e-12;rows.append({'frequencyHz':f,'maxComplexError':err})
 rejected=False
 try:deembed(np.eye(2,dtype=complex),np.zeros((2,2)),np.eye(2),100)
 except AssertionError:rejected=True
 assert rejected
 return {'scope':'Synthetic cascade/algorithm check only, not native fixture characterization.','cases':rows,'singularErrorBoxRejected':True,'boardQualified':False}
p=argparse.ArgumentParser();p.add_argument('--selftest',action='store_true');p.add_argument('--raw',type=pathlib.Path);p.add_argument('--errorboxes',type=pathlib.Path);p.add_argument('--expected-errorboxes-sha256');a=p.parse_args()
if a.selftest:print(json.dumps(test(),indent=2));raise SystemExit()
assert a.raw and a.errorboxes and a.expected_errorboxes_sha256
b=a.errorboxes.read_bytes();assert hashlib.sha256(b).hexdigest()==a.expected_errorboxes_sha256;e=json.loads(b);raw=json.loads(a.raw.read_bytes());assert e['fixtureInvariantSha256']==raw['fixtureInvariantSha256'] and e['nativeSha256']==raw['nativeSha256']
assert e['normalization']=='equal-real-Z two-port after signed modal calibration';rows=[]
for r in raw['rows']:
 q=next(v for v in e['rows'] if v['frequencyHz']==r['frequencyHz']);s=np.array(r['rawSReal'])+1j*np.array(r['rawSImag']);left=np.array(q['leftReal'])+1j*np.array(q['leftImag']);right=np.array(q['rightReal'])+1j*np.array(q['rightImag']);out=deembed(s,left,right,e['referenceOhm']);rows.append({'frequencyHz':r['frequencyHz'],'SReal':out.real.tolist(),'SImag':out.imag.tolist()})
print(json.dumps({'nativeSha256':raw['nativeSha256'],'fixtureInvariantSha256':raw['fixtureInvariantSha256'],'errorboxesSha256':hashlib.sha256(b).hexdigest(),'rows':rows,'mathematicalDeembeddingApplied':True,'physicalErrorBoxCharacterizationNotVerifiedByThisTool':True,'boardQualified':False},indent=2))
