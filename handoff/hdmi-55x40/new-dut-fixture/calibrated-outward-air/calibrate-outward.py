"""Hash-bound known-load reflection/normalization study; AIRfixture only, no DUTcal inheritance."""
import pathlib,json,hashlib,numpy as np
from xml.etree import ElementTree as E
p=pathlib.Path(__file__).parent;data={};cases={};sha=lambda b:hashlib.sha256(b).hexdigest();base=E.fromstring((p/'source-air100-outward/deck.xml').read_bytes());baseR=next(q for q in base.find('.//Properties') if q.get('Name')=='known_load').get('R');baseRaw=E.tostring(base)
for R in [25,100,400,200]:
 d=p/('source-air'+str(R)+'-outward');r=json.loads((d/'run.json').read_bytes());assert r['exit']==0 and r['stopCause'] is None
 for n,q in r['files'].items():assert sha((d/n).read_bytes())==q['sha256']
 t=E.fromstring((d/'deck.xml').read_bytes());q=next(q for q in t.find('.//Properties') if q.get('Name')=='known_load');assert float(q.get('R'))==R;q.set('R',baseR);assert E.tostring(t)==baseRaw,'other fixture/mesh/source changed'
 proof=json.loads((p/(d.name+'-operator')/'pec-network-readback.json').read_bytes())
 for v in proof['reports']:assert v['resistorEdgesBypassedByNativePECPaths']==0 and abs(v['equivalentOhmIncludingAllNativePECEdgeUnions']/v['xmlRohm']-1)<1e-6
 traces={n:np.loadtxt(d/n,comments='%') for n in ['source_ut','source_it','load_ut','load_it']};assert all(np.isfinite(v).all() and np.all(np.diff(v[:,0])>0) for v in traces.values());data[R]=traces;cases[R]={'deckSha256':sha((d/'deck.xml').read_bytes()),'operatorSha256':proof['operatorSha256'],'runReceiptSha256':sha((d/'run.json').read_bytes())}
lo=max(v[0,0] for d in data.values() for v in d.values());hi=min(v[-1,0] for d in data.values() for v in d.values())
def ft(a,f,end):
 ts=np.r_[lo,a[(a[:,0]>lo)&(a[:,0]<end),0],end];V=np.interp(ts,a[:,0],a[:,1]);return np.trapezoid(V*np.exp(-2j*np.pi*f*ts),ts)
rows=[]
for f in [74.25e6,371.25e6,.7425e9,1.485e9,2.97e9,4e9,5e9,8e9,10e9]:
 windows=[]
 for fraction in [.8,.9,1.]:
  end=lo+fraction*(hi-lo);observed={};sourceV=[];into=[];loadConsistency=[]
  for R,d in data.items():
   V=ft(d['source_ut'],f,end);I=-ft(d['source_it'],f,end);observed[R]=(V-100*I)/(V+100*I)
   if R!=200:sourceV.append(V);into.append(I)
   else:heldV=V;heldI=I
   loadConsistency.append({'Rohm':R,'relativeComplexOhmicCurrentError':float(abs(ft(d['load_it'],f,end)-ft(d['load_ut'],f,end)/R)/abs(ft(d['load_ut'],f,end)/R))})
  gamma=np.array([-.6,0,.6]);ms=np.array([observed[R] for R in [25,100,400]]);aa,bb,cc=np.linalg.solve(np.stack([np.ones(3),gamma,-ms*gamma],axis=1),ms);held=(aa-observed[200])/(observed[200]*cc-bb)
  I0,Y=np.linalg.lstsq(np.stack([np.ones(3),-np.array(sourceV)],axis=1),into,rcond=None)[0];pred=I0-Y*heldV;err=abs(pred-heldI)/abs(heldI)
  windows.append({'windowFraction':fraction,'endSeconds':end,'independent200CalibratedGammaRealImag':[float(held.real),float(held.imag)],'independent200AbsoluteGammaError':float(abs(held-1/3)),'nortonHeldoutCurrentRelativeError':float(err),'apparentSourceImpedanceOhmRealImag':[float((1/Y).real),float((1/Y).imag)],'loadCurrentConsistency':loadConsistency})
 rows.append({'frequencyHz':f,'windows':windows})
result={'scope':'Actual known25/100/400Ω + independent200Ω AIRsourcefixture study. ActualnativePECnetwork verifiesstandards; this does NOT characterize fullDUT/receiver/cable errorboxes. No gainfit used to conceal bypassedresistors.','cases':cases,'sameMeshMaterialSourceAndContactsVerified':True,'commonCapturedWindowSeconds':[lo,hi],'nativeIntoNetworkCurrentConvention':'-source_it; +load_it is passive load current; explicit native timestamps honored','rows':rows,'calibrationTransferredToDut':False,'electricalBoardQualified':False};(p/'outward-calibration.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'maxFinalWindowHoldoutGammaError':max(x['windows'][-1]['independent200AbsoluteGammaError'] for x in rows),'maxFinalWindowNortonHoldoutCurrentError':max(x['windows'][-1]['nortonHeldoutCurrentRelativeError'] for x in rows),'windowSeconds':[lo,hi]},indent=2))
