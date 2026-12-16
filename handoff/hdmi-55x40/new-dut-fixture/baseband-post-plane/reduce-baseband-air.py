"""Same-AIR fixture calibration rebind/holdout and native post-current orientation, no DUT transfer."""
import pathlib,json,hashlib,numpy as np
from xml.etree import ElementTree as E
base=pathlib.Path('/workspace/hdmi-ms-baseband-air');sha=lambda b:hashlib.sha256(b).hexdigest();new={};old={};receipts={}
def read(p,steps):
 r=json.loads((p/'march-run.json').read_bytes());assert r['exit']==0 and r['guardStop'] is None;assert ('Time for '+str(steps)+' iterations') in (p/'march.log').read_text()
 for n,h in r['files'].items():assert sha((p/n).read_bytes())==h
 return {n:np.loadtxt(p/n,comments='%') for n in r['files'] if n.endswith(('_ut','_it'))}
for R in [25,100,400,200]:old[str(R)+'-diff']=read(pathlib.Path('/workspace/hdmi-ms-grounded-air'+str(R)+'-diff'),80000)
old['100-common']=read(pathlib.Path('/workspace/hdmi-ms-grounded-air100-common'),80000)
for case in ['100-diff','100-common','200-diff']:
 p=base/(case+'-post40k-t1');new[case]=read(p,40000);r=json.loads((p/'march-run.json').read_bytes());assert r['stepsRequested']==40000;tree=E.parse(p/'deck.xml');ex=tree.find('./FDTD/Excitation');assert float(ex.get('f0'))==0 and float(ex.get('fc'))==10e9;assert json.loads((p/'operator-parity.json').read_bytes())['all5VectorAnd3CoordinateArraysExactlyEqual'];assert all(json.loads((p/'ground-path-proof.json').read_bytes())['checks'].values());receipts[case]={'runSha256':sha((p/'march-run.json').read_bytes()),'deckSha256':sha((p/'deck.xml').read_bytes()),'nativeOperatorParitySha256':sha((p/'operator-parity.json').read_bytes())}
def bounds(d):return max(v[0,0] for v in d.values()),min(v[-1,0] for v in d.values())
def ft(v,f,lo,hi):
 t=np.r_[lo,v[(v[:,0]>lo)&(v[:,0]<hi),0],hi];return np.trapezoid(np.interp(t,v[:,0],v[:,1])*np.exp(-2j*np.pi*f*t),t)
def modal(d,port,mode,f,lo,hi):
 vp,vn,hp,hn=[ft(d[port+'_'+k],f,lo,hi) for k in ['P_ut','N_ut','P_it','N_it']]
 if mode=='d':return vp-vn,(-hp+hn)/2,100.
 return (vp+vn)/2,-hp-hn,25.
def gamma(d,mode,f,lo,hi):
 v,i,z=modal(d,'source',mode,f,lo,hi);return (v-z*i)/(v+z*i),(v+z*i)/(2*np.sqrt(z))
freqs=[0.,74.25e6,371.25e6,742.5e6,1.485e9,2.97e9,4e9,5e9,8e9,10e9];rows=[]
for f in freqs:
 obs=[];vv=[];ii=[]
 for R in [25,100,400]:
  d=old[str(R)+'-diff'];lo,hi=bounds(d);g,a=gamma(d,'d',f,lo,hi);obs.append(g);v,i,z=modal(d,'source','d',f,lo,hi);vv.append(v);ii.append(i)
 targets=np.array([-.6,0,.6]);observed=np.array(obs);aa,bb,cc=np.linalg.solve(np.stack([np.ones(3),targets,-observed*targets],axis=1),observed);oldI0,Y=np.linalg.lstsq(np.stack([np.ones(3),-np.array(vv)],axis=1),ii,rcond=None)[0];windows=[]
 for frac in [.8,.9,1.]:
  results={}
  for case,d in new.items():
   lo,hi=bounds(d);hi=lo+frac*(hi-lo);mode='c' if case.endswith('common') else 'd';g,ain=gamma(d,mode,f,lo,hi);v,i,z=modal(d,'source',mode,f,lo,hi);results[case]={'rawGamma':g,'sourceIncoming':ain,'sourceV':v,'sourceI':i,'windowSeconds':[lo,hi]}
  g100=results['100-diff']['rawGamma'];g200=results['200-diff']['rawGamma'];cal100=(aa-g100)/(g100*cc-bb);cal200=(aa-g200)/(g200*cc-bb);I0new=results['100-diff']['sourceI']+Y*results['100-diff']['sourceV'];prediction=I0new-Y*results['200-diff']['sourceV'];actual=results['200-diff']['sourceI'];od=old['100-common'];olo,ohi=bounds(od);oldcm,_=gamma(od,'c',f,olo,ohi)
  windows.append({'fraction':frac,'known100CorrectedGammaRealImag':[cal100.real,cal100.imag],'known100AbsoluteGammaError':abs(cal100),'independent200CorrectedGammaRealImag':[cal200.real,cal200.imag],'independent200AbsoluteGammaError':abs(cal200-1/3),'fixedOldNortonY_New100Amplitude_200RelativeCurrentError':abs(prediction-actual)/abs(actual),'CM100RawGammaDifferenceFromSameOldFixture':abs(results['100-common']['rawGamma']-oldcm),'sourceIncomingAmplitudeByCase':{k:abs(v['sourceIncoming']) for k,v in results.items()},'sourceIncomingRealImagByCase':{k:[v['sourceIncoming'].real,v['sourceIncoming'].imag] for k,v in results.items()},'newWindowsSeconds':{k:v['windowSeconds'] for k,v in results.items()}})
 source_changes={case:abs(complex(*windows[1]['sourceIncomingRealImagByCase'][case])-complex(*windows[2]['sourceIncomingRealImagByCase'][case]))/abs(complex(*windows[2]['sourceIncomingRealImagByCase'][case])) for case in new}
 rows.append({'sourceIncoming90to100RelativeComplexChangeByCase':source_changes,'frequencyHz':f,'oldThreeStandardErrorBoxABCRealImag':[[z.real,z.imag] for z in [aa,bb,cc]],'oldNortonYRealImag':[Y.real,Y.imag],'windows':windows})
orientation=[];tails=[]
for case,d in new.items():
 lo,hi=bounds(d);mode='c' if case.endswith('common') else 'd';R=25 if mode=='c' else int(case.split('-')[0]);vp=ft(d['post_P_ut'],0,lo,hi);vn=ft(d['post_N_ut'],0,lo,hi);hp=ft(d['post_P_top_it'],0,lo,hi);hn=ft(d['post_N_top_it'],0,lo,hi);lp=ft(d['load_P_it'],0,lo,hi);ln=ft(d['load_N_it'],0,lo,hi);V=vp-vn if mode=='d' else(vp+vn)/2;I=(-hp+hn)/2 if mode=='d' else-hp-hn;IL=(lp-ln)/2 if mode=='d' else lp+ln
 pairs=[]
 for leg in ['P','N']:
  a=d['post_'+leg+'_top_it'];b=d['post_'+leg+'_bottom_it'];assert np.array_equal(a[:,0],b[:,0]);err=max(abs(a[:,1]+b[:,1]));assert err==0;pairs.append({'leg':leg,'oppositeWeightsExactlyNegateEverySample':True})
 orientation.append({'case':case,'mode':mode,'positiveIntoDUT_topZWeightPlus':True,'bottomZWeightMinusGivesOppositeIntoDUT':True,'postCurrentOverPositiveLoadCurrentDCRealImag':[(I/IL).real,(I/IL).imag],'postPathVoverIntoCurrentDCohmRealImag':[(V/I).real,(V/I).imag],'nominalLoadModeOhm':R,'oppositeWeightPairs':pairs,'notHighFrequencyVoverRConstraint':True})
 for name,v in d.items():
  if not name.startswith(('source_','load_')):continue
  ts=np.r_[lo,v[(v[:,0]>lo)&(v[:,0]<hi),0],hi];val=np.interp(ts,v[:,0],v[:,1]);power=val*val;start=lo+.8*(hi-lo);tt=np.r_[start,ts[(ts>start)&(ts<hi)],hi];total=np.trapezoid(power,ts);tails.append({'case':case,'trace':name,'finalAbsOverPeak':abs(val[-1])/max(abs(val)) if max(abs(val)) else None,'last20percentSquaredTraceFraction':np.trapezoid(np.interp(tt,ts,power),tt)/total if total else None})
for wi in range(3):
 for case in new:
  peak=max(r['windows'][wi]['sourceIncomingAmplitudeByCase'][case] for r in rows)
  for r in rows:r['windows'][wi].setdefault('sourceIncomingRelativeBandPeakByCase',{})[case]=r['windows'][wi]['sourceIncomingAmplitudeByCase'][case]/peak
out={'scope':'NewGaussian0/10GHz SAME AIRfixture reference-control only. Fixed old25/100/400 errorbox and NortonY computed from frozen oldfullcaptures, NOT fitted to new200. New100 sets source amplitude only; new200 is independentholdout. AIRnotDUTdeembedding; nochip/receiver/complianceclaim. DC is finiteintegral; actualtail/windowerrors govern, no mincyclegate. Postcurrentorientation is validated separately from highfrequencyV/R.','caseReceipts':receipts,'rows':rows,'postOrientation':orientation,'rawTails':tails,'transferredToDUT':False,'qualified':False};(base/'baseband-air-reduction.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'maxFull200GammaError':max(r['windows'][-1]['independent200AbsoluteGammaError'] for r in rows),'maxFull100GammaError':max(r['windows'][-1]['known100AbsoluteGammaError'] for r in rows),'maxFullNortonHoldoutError':max(r['windows'][-1]['fixedOldNortonY_New100Amplitude_200RelativeCurrentError'] for r in rows),'postOrientation':orientation},indent=2))
