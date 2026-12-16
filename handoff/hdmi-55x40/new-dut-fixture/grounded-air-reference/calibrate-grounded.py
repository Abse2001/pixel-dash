"""Known resistor calibration of grounded AIRfixture, no transfer to DUT."""
import pathlib,json,hashlib,numpy as np
from xml.etree import ElementTree as E
p=pathlib.Path('/workspace');data={};cases={};sha=lambda b:hashlib.sha256(b).hexdigest();base=E.fromstring((p/'hdmi-ms-grounded-air100-diff/deck.xml').read_bytes());baseRaw=E.tostring(base)
for R in [25,100,400,200]:
 d=p/('hdmi-ms-grounded-air'+str(R)+'-diff');run=json.loads((d/'march-run.json').read_bytes());assert run['exit']==0 and run['guardStop'] is None
 for name,h in run['files'].items():assert sha((d/name).read_bytes())==h,'wave/metadata hash mismatch'
 q=E.fromstring((d/'deck.xml').read_bytes())
 for v in q.findall('.//LumpedElement'):
  if v.get('Name').startswith('load_'):assert float(v.get('R'))==R/2;v.set('R','50.0')
 assert E.tostring(q)==baseRaw,'nonload fixture change'
 proof=json.loads((d/'ground-path-proof.json').read_bytes());assert all(proof['checks'].values())
 traces={name:np.loadtxt(d/name,comments='%') for name in [s+'_'+leg+'_'+typ for s in ['source','load'] for leg in ['P','N'] for typ in ['ut','it']]};assert all(np.isfinite(a).all() and np.all(np.diff(a[:,0])>0) for a in traces.values());data[R]=traces;cases[R]={'deckSha256':sha((d/'deck.xml').read_bytes()),'runSha256':sha((d/'march-run.json').read_bytes()),'nativeGroundProofSha256':sha((d/'ground-path-proof.json').read_bytes())}
lo=max(v[0,0] for d in data.values() for v in d.values());hi=min(v[-1,0] for d in data.values() for v in d.values())
def ft(a,f,end):
 ts=np.r_[lo,a[(a[:,0]>lo)&(a[:,0]<end),0],end];V=np.interp(ts,a[:,0],a[:,1]);return np.trapezoid(V*np.exp(-2j*np.pi*f*ts),ts)
rows=[]
for f in [74.25e6,371.25e6,.7425e9,1.485e9,2.97e9,4e9,5e9,8e9,10e9]:
 windows=[]
 for fraction in [.8,.9,1.]:
  end=lo+fraction*(hi-lo);obs={};sourceV=[];into=[];consistency=[]
  for R,d in data.items():
   V=ft(d['source_P_ut'],f,end)-ft(d['source_N_ut'],f,end);I=(-ft(d['source_P_it'],f,end)+ft(d['source_N_it'],f,end))/2;obs[R]=(V-100*I)/(V+100*I)
   if R!=200:sourceV.append(V);into.append(I)
   else:heldV=V;heldI=I
   lv=ft(d['load_P_ut'],f,end)-ft(d['load_N_ut'],f,end);li=(ft(d['load_P_it'],f,end)-ft(d['load_N_it'],f,end))/2
   cm=(ft(d['load_P_ut'],f,end)+ft(d['load_N_ut'],f,end))/2
   consistency.append({'RdiffOhm':R,'loadHvsVoverRRelativeComplexError':float(abs(li-lv/R)/abs(lv/R)),'loadVcmOverVdiff':float(abs(cm/lv))})
  gamma=np.array([-.6,0,.6]);ms=np.array([obs[R] for R in [25,100,400]]);a,b,c=np.linalg.solve(np.stack([np.ones(3),gamma,-ms*gamma],axis=1),ms);held=(a-obs[200])/(obs[200]*c-b)
  I0,Y=np.linalg.lstsq(np.stack([np.ones(3),-np.array(sourceV)],axis=1),into,rcond=None)[0];err=abs(I0-Y*heldV-heldI)/abs(heldI)
  windows.append({'fraction':fraction,'endSeconds':end,'independent200GammaRealImag':[float(held.real),float(held.imag)],'independent200AbsoluteGammaError':float(abs(held-1/3)),'nortonHoldoutCurrentRelativeError':float(err),'apparentSourceZdiffOhmRealImag':[float((1/Y).real),float((1/Y).imag)],'loadCurrentConsistency':consistency})
 rows.append({'frequencyHz':f,'windows':windows})
result={'scope':'Grounded AIR samefixture25/100/400 differential resistor standards and independent200holdout. Native resistor/groundpath verified. Not fullDUT/cable/device calibration; no gainfit hides topology error. Finitewindow frequency results need tail bounds.','cases':cases,'allGeometryMeshContactsExceptKnownLoadRByteEqual':True,'windowSeconds':[lo,hi],'modalConvention':'Vd=Vp-Vn,Id=(-Hp+Hn)/2 intoDUT; Vcm=(Vp+Vn)/2,Icm=-Hp-Hn. NativeHtimestamps honored. Differentialreference100Ω/common25Ω.','rows':rows,'transferredToDut':False,'boardQualified':False};dest=pathlib.Path(__file__).with_name('grounded-calibration.json');dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'maxHoldoutGammaError':max(v['windows'][-1]['independent200AbsoluteGammaError'] for v in rows),'maxNortonHoldoutError':max(v['windows'][-1]['nortonHoldoutCurrentRelativeError'] for v in rows),'capturedWindowSeconds':[lo,hi]},indent=2))
