#!/usr/bin/env python3
"""Independent completed-probe reader. No solver, writes only explicit output path."""
from pathlib import Path
import argparse,json,hashlib,math,bisect,cmath
import numpy as np
FREQS=[0.,74.25e6,371.25e6,742.5e6,1.485e9,2.97e9,4e9,5e9,8e9,10e9]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):
 a=np.loadtxt(p,comments='%');assert a.ndim==2 and a.shape[1]==2 and np.isfinite(a).all() and np.all(np.diff(a[:,0])>0)
 return a
# Independently assembled trapezoid weights; no reducer imports or np.trapezoid.
def integrate(a,lo,hi,f=0):
 assert a[0,0]<=lo<hi<=a[-1,0]
 ii=np.flatnonzero((a[:,0]>lo)&(a[:,0]<hi));t=np.concatenate(([lo],a[ii,0],[hi]));v=np.concatenate(([np.interp(lo,a[:,0],a[:,1])],a[ii,1],[np.interp(hi,a[:,0],a[:,1])]))
 dt=np.diff(t);weights=np.concatenate(([dt[0]],dt[:-1]+dt[1:],[dt[-1]]))*.5
 return complex(np.dot(weights*v,np.cos(2*np.pi*f*t))-1j*np.dot(weights*v,np.sin(2*np.pi*f*t)))
def modes(d,lo,hi,f):
 vp,vn,hp,hn=[integrate(d[k],lo,hi,f)for k in ('P_ut','N_ut','P_it','N_it')]
 # Into DUT current is opposite outward native contour orientation.
 return {'d':(vp-vn,(-hp+hn)/2,100.),'c':((vp+vn)/2,-hp-hn,25.)}
def wave(v,i,z):return ((v+z*i)/(2*math.sqrt(z)),(v-z*i)/(2*math.sqrt(z)))
def run_capture(run,model):
 rr=json.loads((run/'run.json').read_text());meta=json.loads((model/'receipt.json').read_text())
 assert rr['exitCode']==0 and rr['guardStop']is None and rr['steps']==95934
 assert 'Time for 95934 iterations'in(run/'solver.log').read_text()
 inp=json.loads((run/'input.json').read_text());recipe=json.loads((run/'runtime.recipe.json').read_text())
 assert rr['nativeSha256']==inp['nativeSha256']==meta['nativeSha256']=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
 assert rr['modelDeckSha256']==inp['modelDeckSha256']==recipe['modelDeckSha256']==meta['deckSha256']=='28a4d36e98362e7ab5bacf34033a7fd869188814992860e30410d420707bfef8'
 assert rr['runDeckSha256']==inp['runDeckSha256']==recipe['deckSha256']=='348a1c5ca1a305332f9acfba3833751db6413b53a2eb327ef64a6e63b2fa99de','wrong frozen95934 run deck'
 assert recipe['steps']==inp['steps']==95934 and Path(recipe['modelDirectory']).resolve()==model.resolve()
 names=[p['name']for p in meta['sourceAndReceiverPorts']];assert len(names)==8 and len(set(names))==8
 expected={n+'_'+k for n in names for k in ('P_ut','N_ut','P_it','N_it')}|{'input.json','runtime.recipe.json','solver.log'};assert expected<=set(rr['filesSha256']),'missing mandatory raw or metadata hash'
 for n,h in rr['filesSha256'].items():assert digest(run/n)==h
 d={n:{k:load(run/(n+'_'+k))for k in ('P_ut','N_ut','P_it','N_it')}for n in names}
 lo=max(a[0,0]for x in d.values()for a in x.values());hi=min(a[-1,0]for x in d.values()for a in x.values());drive=meta['excitedPort'];rows=[]
 for f in FREQS:
  windows=[]
  for fraction in (.8,.9,1.):
   end=lo+fraction*(hi-lo);m={n:modes(x,lo,end,f)for n,x in d.items()};ai=wave(*m[drive]['d'])[0];assert abs(ai)>1e-30
   out={}
   for n,x in m.items():
    out[n]={}
    for mode,value in x.items():
     a,b=wave(*value);out[n][mode]={'incoming':[float((a/ai).real),float((a/ai).imag)],'outgoing':[float((b/ai).real),float((b/ai).imag)]}
   windows.append(dict(fraction=fraction,endSeconds=end,drivenAAbs=abs(ai),drivenA=[float(ai.real),float(ai.imag)],ports=out))
  comparisons=[]
  for left,right in [(0,1),(1,2),(0,2)]:
   for n in names:
    for mode in ['d','c']:
     x=complex(*windows[right]['ports'][n][mode]['outgoing']);y=complex(*windows[left]['ports'][n][mode]['outgoing']);comparisons.append(dict(port=n,mode=mode,fractions=[windows[left]['fraction'],windows[right]['fraction']],absoluteComplexError=abs(x-y),responseMagnitude=abs(x),relativeError=abs(x-y)/abs(x)if abs(x)>0 else None))
  afull=complex(*windows[2]['drivenA']);a90=complex(*windows[1]['drivenA'])
  rows.append(dict(frequencyHz=f,windows=windows,windowDifferences=comparisons,drivenIncident90to100AbsoluteComplexRelativeToFull=abs(a90-afull)/abs(afull)))
 for j in range(3):
  peak=max(r['windows'][j]['drivenAAbs']for r in rows)
  for row in rows:row['windows'][j]['drivenARelativeReportedFrequencyPeak']=row['windows'][j]['drivenAAbs']/peak
 tails={}
 for n,x in d.items():
  tails[n]={}
  for k,a in x.items():
   sq=a.copy();sq[:,1]**=2;energy=integrate(sq,lo,hi).real;tail=integrate(sq,lo+.8*(hi-lo),hi).real;tails[n][k]=dict(firstSeconds=float(a[0,0]),lastSeconds=float(a[-1,0]),maximumNativeTimeStepSeconds=float(max(np.diff(a[:,0]))),finalAbsOverPeak=float(abs(a[-1,1])/max(abs(a[:,1])))if max(abs(a[:,1]))else None,last20percentSquaredTraceFraction=tail/energy if energy else None)
 return dict(scope='Independent raw raised-plane finite-window readback; source floor unknown, not S-parameter/compliance/device qualification. No AIR calibration transferred.',nativeSha256=meta['nativeSha256'],drive=drive,runReceiptSha256=digest(run/'run.json'),commonSupportSeconds=[lo,hi],all32HashesVerified=True,rows=rows,rawTraceTails=tails,qualified=False)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('run',type=Path);p.add_argument('model',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=run_capture(a.run,a.model);a.output.write_text(json.dumps(r,indent=2)+'\n');print('Independent completed32 reader finished; no qualification asserted')
