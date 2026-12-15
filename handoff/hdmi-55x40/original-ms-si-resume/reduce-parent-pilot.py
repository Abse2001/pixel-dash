#!/usr/bin/env python3
"""Reproduce same-native TX2 parent/pilot overlap and longer-window diagnostics, no EM solve."""
import hashlib, io, json, pathlib, tarfile
import numpy as np
root=pathlib.Path(__file__).resolve().parents[1]/'recovered-tmds'
sha=lambda b:hashlib.sha256(b).hexdigest()
def unpack(path):
 with tarfile.open(path) as t:return {m.name:t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
a=unpack(root/'native-terminal-captures.tar.gz'); manifest=json.loads((root/'manifest.json').read_bytes())
assert sha((root/'native-terminal-captures.tar.gz').read_bytes())==manifest['archiveSha256']
for n,v in a.items():assert sha(v)==manifest['files'][n]['sha256'],n
p='precision-final-tx2-discrete-bounded-diagnostic-separate-source-snapped-foil/'
r=json.loads(a[p+'diagnostic-receipt.json'])
b=unpack(root/'tx2-separate-pilot-evidence.tar.gz'); plan=json.loads(b['tx2-separate-pilot-plan.json']); rr=json.loads(b['tx2-separate-pilot-run/receipt.json'])
assert sha(b['tx2-separate-pilot-run/raw-captures.tar.gz'])==rr['archiveSha256']
with tarfile.open(fileobj=io.BytesIO(b['tx2-separate-pilot-run/raw-captures.tar.gz'])) as t:c={n:t.extractfile(n).read() for n in rr['rawSha256']}
for n,v in c.items():assert sha(v)==rr['rawSha256'][n]
assert r['native']==plan['native'] and r['deckSha256']==plan['sourceDeckSha256']
def trace(raw):
 q=np.loadtxt(io.BytesIO(raw),comments=('%','#'));assert np.isfinite(q).all() and np.all(np.diff(q[:,0])>0);return q
ports={}
for port in (1,2):
 names=[f'port_ut_{port}',f'port_it_{port}']; comparisons={}
 for n in names:
  assert sha(a[p+n])==r['terminalSha256'][n]
  old=trace(a[p+n]); new=trace(c[n]); idx=[np.flatnonzero(np.isclose(old[:,0],x,rtol=0,atol=1e-23)) for x in new[:,0]]
  assert all(len(v)==1 for v in idx)
  common=old[[int(v[0]) for v in idx],1]
  comparisons[n]={'matchedSamples':len(new),'parentSamples':len(old),'maxAbsDifference':float(max(abs(common-new[:,1]))),'relativeRmsDifferenceToParent':float(np.linalg.norm(common-new[:,1])/np.linalg.norm(common))}
 v=trace(a[p+names[0]]); h=trace(a[p+names[1]]); end=min(v[-1,0],h[-1,0]); start=max(v[0,0],h[0,0]);t=v[(v[:,0]>=start)&(v[:,0]<=end),0];V=np.interp(t,v[:,0],v[:,1]);I=-np.interp(t,h[:,0],h[:,1]);power=V*V/100
 def integ_until(stop,f=0):
  ts=np.r_[t[t<stop],stop];vs=np.interp(ts,t,V);return np.trapezoid(vs*np.exp(-2j*np.pi*f*ts),ts)
 def energy_after(cut):
  ts=np.r_[cut,t[t>cut]];return float(np.trapezoid(np.interp(ts,t,power),ts))
 total=float(np.trapezoid(power,t)); pilotEnd=trace(c[names[0]])[-1,0]
 sensitivity=[]
 for f in (.7425e9,1.485e9,2.97e9,4e9):
  z=integ_until(t[-1],f); zz=integ_until(pilotEnd,f)
  sensitivity.append({'frequencyHz':f,'pilotCapVsLongerParentComplexIntegralDifference':float(abs(zz-z)/abs(z)),'note':'Finite-window sensitivity, NOT S21/loss/error bound'})
 ports[str(port)]={'commonTimeComparisons':comparisons,'parentCapturedEndSeconds':float(t[-1]),'pilotCapSeconds':float(pilotEnd),'parentEndVoltageOverPeak':float(abs(V[-1])/max(abs(V))),'parentLast20PercentDissipationFraction':energy_after(start+.8*(t[-1]-start))/total,'parentDissipationAfterPilotCapFraction':energy_after(pilotEnd)/total,'alignedPassiveCurrentRelativeRmsError':float(np.linalg.norm(I-V/100)/np.linalg.norm(V/100)),'longerWindowSensitivity':sensitivity}
print(json.dumps({'native':r['native'],'parentDeckSha256':r['deckSha256'],'pilotDeckSha256':plan['deckSha256'],'nativeArchiveSha256':manifest['archiveSha256'],'pilotRawArchiveSha256':rr['archiveSha256'],'scope':'New hash-bound reduction of existing exact957 traces. No solve/deck recovery, calibrated waves or postfix board claim.','acceptedPilotEnergyResidualDb':-44.76,'parentHistoricalEnergyResidualDb':r['lastReportedEnergyDb'],'port1':'far receiver','port2':'source side','ports':ports,'calibrationEstablished':False,'postfixQualified':False},indent=2))
