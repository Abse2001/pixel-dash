#!/usr/bin/env python3
"""Hash-bound native pilot terminal diagnostics; no incident-wave or source-power claim."""
import hashlib,io,json,pathlib,tarfile
import numpy as np
root=pathlib.Path(__file__).resolve().parents[1]/'recovered-tmds'
with tarfile.open(root/'tx2-separate-pilot-evidence.tar.gz') as t:
 receipt=json.load(t.extractfile('tx2-separate-pilot-run/receipt.json'))
 plan=json.load(t.extractfile('tx2-separate-pilot-plan.json'))
 blob=t.extractfile('tx2-separate-pilot-run/raw-captures.tar.gz').read()
assert hashlib.sha256(blob).hexdigest()==receipt['archiveSha256']
with tarfile.open(fileobj=io.BytesIO(blob),mode='r:gz') as t:
 raw={n:t.extractfile(n).read() for n in receipt['rawSha256']}
for n,h in receipt['rawSha256'].items(): assert hashlib.sha256(raw[n]).hexdigest()==h,n
def trace(n):
 a=np.loadtxt(io.BytesIO(raw[n]),comments=('%','#'))
 assert a.ndim==2 and a.shape[1]==2 and np.all(np.isfinite(a)) and np.all(np.diff(a[:,0])>0)
 return a

def cut(t,v,start,end):
 assert t[0]<=start<end<=t[-1]
 mask=(t>start)&(t<end)
 return np.r_[start,t[mask],end],np.r_[np.interp(start,t,v),v[mask],np.interp(end,t,v)]

def integ(t,v,start,end):
 t,v=cut(t,v,start,end)
 return float(np.trapezoid(v,t))

ports={}
for port in (1,2):
 v=trace(f'port_ut_{port}'); h=trace(f'port_it_{port}')
 start=max(v[0,0],h[0,0]); end=min(v[-1,0],h[-1,0])
 # Use voltage native samples inside common support, plus exact boundaries.
 t,V=cut(v[:,0],v[:,1],start,end)
 I=np.interp(t,h[:,0],h[:,1])
 passive=-I
 ref=V/100
 norm=np.linalg.norm(ref)
 peak=np.max(abs(V))
 last20=start+.8*(end-start)
 windows={}
 for label,lo,hi in [('full',start,end),('last20pct',last20,end)]:
  load=integ(t,V*V/100,lo,hi)
  power=integ(t,V*passive,lo,hi)
  windows[label]=dict(timeSeconds=[lo,hi],resistorDissipationProxyJ=load,passiveSignedTerminalWorkJ=power,relativeWorkDifference=(power-load)/load)
 # Sample-paired comparator intentionally ignores native H offset.
 naive=-h[:,1]
 naive_err=float(np.linalg.norm(naive-v[:,1]/100)/np.linalg.norm(v[:,1]/100))
 freqs=[.7425e9,1.485e9,2.97e9,4e9,5e9,10e9]
 ft=[]
 for f in freqs:
  z=[]
  for endfraction in (.8,.9,1.):
   ts,vs=cut(t,V,start,start+endfraction*(end-start))
   z.append(np.trapezoid(vs*np.exp(-2j*np.pi*f*ts),ts))
  den=abs(z[-1])
  ft.append(dict(frequencyHz=f,fullVoltageIntegralMagnitudeVs=float(den),prefix80RelativeComplexDifference=float(abs(z[0]-z[-1])/den) if den else None,prefix90RelativeComplexDifference=float(abs(z[1]-z[-1])/den) if den else None))
 ports[str(port)]=dict(nativeMagneticTimeOffsetSeconds=float(np.median(h[:,0]-v[:,0])),passiveConvention='-native H current; diagnostic sign inferred from passive resistor consistency',alignedPassiveCurrentRelativeRmsError=float(np.linalg.norm(passive-ref)/norm),unalignedSamplePairedRelativeRmsError=naive_err,voltagePeakTimeSeconds=float(v[np.argmax(abs(v[:,1])),0]),capturedVoltagePeakAbs=float(peak),endVoltageOverCapturedPeak=float(V[-1]/peak),last20PctDissipationFraction=windows['last20pct']['resistorDissipationProxyJ']/windows['full']['resistorDissipationProxyJ'],windows=windows,voltageWindowSensitivity=ft)

# Same-side nested H contours need not measure the same current: preserve witness,
# do not reconstruct accepted source power from them.
contours={}
for side in ('low','high'):
 a=trace(f'source_H_{side}_1'); b=trace(f'source_H_{side}_2')
 assert np.array_equal(a[:,0],b[:,0])
 contours[side]=dict(peakRatioInnerOverOuter=float(max(abs(a[:,1]))/max(abs(b[:,1]))),relativeRmsDifferenceToOuter=float(np.linalg.norm(a[:,1]-b[:,1])/np.linalg.norm(b[:,1])),innerFinalOverPeak=float(abs(a[-1,1])/max(abs(a[:,1]))),outerFinalOverPeak=float(abs(b[-1,1])/max(abs(b[:,1]))))
print(json.dumps(dict(scope='Archived native short pilot signed terminal and settling diagnostics; no calibrated incident wave, S parameters, accepted source power, or current-board qualification',native=plan['native'],deckSha256=plan['deckSha256'],pilotArchiveSha256=receipt['archiveSha256'],method='Linear interpolation only within native common support; trapezoid quadrature; 100 ohm resistor comparison; no extrapolation',ports=ports,sourceContourConsistency=contours,complianceEstablished=False),indent=2))
