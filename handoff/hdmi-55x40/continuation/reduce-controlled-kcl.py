#!/usr/bin/env python3
"""Reproduce signed collocated source balance from retained native et; no solver."""
import hashlib,io,json,pathlib,tarfile
import numpy as np
r=pathlib.Path(__file__).resolve().parents[1]/'recovered-tmds'
def arc(n):
 with tarfile.open(r/n) as t:return {m.name:t.extractfile(m).read() for m in t if m.isfile()}
def sha(b):return hashlib.sha256(b).hexdigest()
def tr(b):
 a=np.loadtxt(io.BytesIO(b),comments=('%','#'))
 assert a.shape[1]==2 and np.isfinite(a).all() and (np.diff(a[:,0])>0).all()
 return a
raw=arc('tx2-controlled-raw.tar.gz'); prov=arc('tx2-replay-provenance.tar.gz'); setup=arc('tx2-controlled-run-setup.tar.gz')
receipt=json.loads(raw['diagnostic-receipt.json']); source=json.loads(prov['tx2-collocated-source-readback/receipt.json'])
# The controlled deck changes only stopping policy; separately bind its parent source deck.
plan=json.loads(setup['plan.json']) if 'plan.json' in setup else None
if plan is None:
 for n,b in setup.items():
  if n.endswith('.json'):
   q=json.loads(b)
   if 'originalSha' in q:plan=q;break
assert plan['originalSha']==source['collocatedDeckSha256'] and plan['runSha']==receipt['deckSha256']
assert receipt['native']==source['native'] and not receipt['separateSource']
for n,h in receipt['terminalSha256'].items():assert sha(raw[n])==h,n
assert sha(raw['et'])==source['waveformSha256']
E=tr(raw['et']); V=tr(raw['port_ut_2']); H=tr(raw['port_it_2']); dt=source['waveformDtSeconds']; gain=source['signedSourceAperWaveformUnit']; R=source['resistanceOhm']
start=max(E[0,0]+dt,V[0,0],H[0,0]);end=min(E[-1,0]-dt,V[-1,0],H[-1,0]); results={}
for name,fraction in [('prefix80',.8),('prefix90',.9),('full',1.)]:
 stop=start+(end-start)*fraction
 mask=(H[:,0]>=start)&(H[:,0]<=stop);t=H[mask,0];h=H[mask,1];v=np.interp(t,V[:,0],V[:,1]);shunt=v/R
 sourceI=np.interp(t,E[:,0],E[:,1])*gain
 active=(abs(sourceI)>.01*max(abs(sourceI)))|(abs(shunt)>.01*max(abs(shunt)))
 result={}
 for label,offset in [('nativeTimestamp',0),('previousEHalfStep',-.5*dt),('nextEHalfStep',.5*dt)]:
  i=np.interp(t+offset,E[:,0],E[:,1])*gain
  kcl=h+shunt-i
  result[label]=dict(normalizedKclRms=float(np.linalg.norm(kcl[active])/np.linalg.norm(shunt[active])),peakKclA=float(max(abs(kcl))),netSignedKclChargeC=float(np.trapezoid(kcl,t)))
 results[name]=dict(timeSeconds=[float(t[0]),float(t[-1])],samples=len(t),activeSamples=int(sum(active)),sourcePeakA=float(max(abs(sourceI))),shuntPeakA=float(max(abs(shunt))),magneticPeakA=float(max(abs(h))),sourceTimestampVariants=result)
print(json.dumps(dict(scope='Native source balance reproducibility diagnostic for sealed historical collocated deck; no calibrated incident/transmission wave or current-board conclusion',native=source['native'],controlledDeckSha256=receipt['deckSha256'],parentCollocatedDeckSha256=source['collocatedDeckSha256'],sourceReadbackSha256=sha(prov['tx2-collocated-source-readback/receipt.json']),rawEtSha256=sha(raw['et']),signedSourceAperNativeWaveformUnit=gain,resistanceOhm=R,method='Interpolate source and resistor voltage onto native magnetic timestamps; explicit ±half-step source timing sensitivity, no extrapolation; 1%-peak union active mask fixed across timing variants',windows=results,complianceEstablished=False),indent=2))
