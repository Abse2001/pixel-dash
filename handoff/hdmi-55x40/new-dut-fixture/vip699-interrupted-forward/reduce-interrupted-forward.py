"""Explicitly partial interrupted-run diagnostics. Never relaxes normal-capture guards."""
import pathlib,json,hashlib,argparse,numpy as np
from runtime_deck import load_deck
p=argparse.ArgumentParser();p.add_argument('run',type=pathlib.Path);p.add_argument('model',type=pathlib.Path);p.add_argument('frozen_interruption',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();sha=lambda b:hashlib.sha256(b).hexdigest();freeze=json.loads(a.frozen_interruption.read_bytes());assert not(a.run/'run.json').exists() and freeze['runJsonAbsent'];assert freeze['lastLogReportedStep']==61318
for name,h in freeze['filesSha256'].items():assert sha((a.run/name).read_bytes())==h,'frozen partial file changed: '+name
m=json.loads((a.model/'receipt.json').read_bytes());inputmeta=json.loads((a.run/'input.json').read_bytes());recipe=json.loads((a.run/'runtime.recipe.json').read_bytes());assert pathlib.Path(recipe['modelDirectory']).resolve()==a.model.resolve();assert m['nativeSha256']==inputmeta['nativeSha256']=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';assert m['deckSha256']==inputmeta['modelDeckSha256']==recipe['modelDeckSha256'];assert sha(load_deck(a.run))==inputmeta['runDeckSha256']==recipe['deckSha256'];drive=m['excitedPort'];assert drive=='source_TX2'
data={v['name']:{leg+'_'+typ:np.loadtxt(a.run/(v['name']+'_'+leg+'_'+typ),comments='%') for leg in ['P','N'] for typ in ['ut','it']} for v in m['sourceAndReceiverPorts']};lo=max(v[0,0] for d in data.values() for v in d.values());hi=min(v[-1,0] for d in data.values() for v in d.values());assert [lo,hi]==freeze['partialCommonProbeSupportSeconds']
def ft(v,f,end):
 t=np.r_[lo,v[(v[:,0]>lo)&(v[:,0]<end),0],end];return np.trapezoid(np.interp(t,v[:,0],v[:,1])*np.exp(-2j*np.pi*f*t),t)
def modal(d,f,end):
 vp,vn,hp,hn=[ft(d[k],f,end) for k in ['P_ut','N_ut','P_it','N_it']];return {'d':(vp-vn,(-hp+hn)/2,100.),'c':((vp+vn)/2,-hp-hn,25.)}
freqs=[0.,74.25e6,371.25e6,742.5e6,1.485e9,2.97e9,4e9,5e9,8e9,10e9];spectral=[]
for f in freqs:
 windows=[]
 for frac in [.8,.9,1.]:
  end=lo+frac*(hi-lo);modes={n:modal(d,f,end) for n,d in data.items()};v,i,z=modes[drive]['d'];ain=(v+z*i)/(2*np.sqrt(z));assert abs(ain)>1e-30;ports={}
  for name,mm in modes.items():
   ports[name]={}
   for mode,(v,i,z) in mm.items():
    aa=(v+z*i)/(2*np.sqrt(z))/ain;b=(v-z*i)/(2*np.sqrt(z))/ain;ports[name][mode]={'incomingRealImag':[aa.real,aa.imag],'outgoingRealImag':[b.real,b.imag]}
  windows.append({'fraction':frac,'endSeconds':end,'sourceIncomingRealImag':[ain.real,ain.imag],'sourceIncomingAbs':abs(ain),'ports':ports})
 differences=[]
 for x,y in [(0,1),(1,2),(0,2)]:
  for name in data:
   for mode in ['d','c']:
    u=complex(*windows[x]['ports'][name][mode]['outgoingRealImag']);v=complex(*windows[y]['ports'][name][mode]['outgoingRealImag']);differences.append({'fractions':[windows[x]['fraction'],windows[y]['fraction']],'port':name,'mode':mode,'absoluteComplexDifference':abs(u-v),'relativeIfResponseAbove1eMinus6':abs(u-v)/abs(v) if abs(v)>1e-6 else None})
 spectral.append({'frequencyHz':f,'windows':windows,'differences':differences})
for wi in range(3):
 maximum=max(r['windows'][wi]['sourceIncomingAbs'] for r in spectral);dc=spectral[0]['windows'][wi]['sourceIncomingAbs']
 for r in spectral:r['windows'][wi]['sourceSpectrumRelativeToReportedMax']=r['windows'][wi]['sourceIncomingAbs']/maximum;r['windows'][wi]['sourceSpectrumRelativeToFiniteDC']=r['windows'][wi]['sourceIncomingAbs']/dc
rows=[]
for name,d in data.items():
 t=np.r_[lo,d['P_ut'][(d['P_ut'][:,0]>lo)&(d['P_ut'][:,0]<hi),0],hi];v={k:np.interp(t,q[:,0],q[:,1]) for k,q in d.items()};modes={'d':(v['P_ut']-v['N_ut'],(-v['P_it']+v['N_it'])/2,100.),'c':((v['P_ut']+v['N_ut'])/2,-v['P_it']-v['N_it'],25.)};out={}
 for mode,(vv,ii,z) in modes.items():
  peak=max(abs(vv));power=vv*vv/z;tail_start=lo+.8*(hi-lo);tail_t=np.r_[tail_start,t[(t>tail_start)&(t<hi)],hi];total=np.trapezoid(power,t);out[mode]={'peakTestVoltage':peak,'endAbsOverPeak':abs(vv[-1])/peak if peak else None,'last20percentV2OverRProxyFraction':np.trapezoid(np.interp(tail_t,t,power),tail_t)/total if total else None,'signedModalWorkProxyJ':np.trapezoid(vv*ii,t)}
 passive=[]
 if name!=drive:
  for leg in ['P','N']:
   u=d[leg+'_ut'];h=d[leg+'_it'];sel=(h[:,0]>=lo)&(h[:,0]<=hi);expected=np.interp(h[sel,0],u[:,0],u[:,1])/50;observed=h[sel,1];passive.append({'leg':leg,'relativeRmsHminusVover50':np.linalg.norm(observed-expected)/np.linalg.norm(expected) if np.linalg.norm(expected)>0 else None,'absoluteRmsCurrentDifference':np.sqrt(np.mean((observed-expected)**2))})
 rows.append({'port':name,'modes':out,'passiveLegs':passive,'activeSourceNotAssumedPassive':name==drive})
passive_frequency=[]
for row in spectral:
 f=row['frequencyHz'];ain=complex(*row['windows'][2]['sourceIncomingRealImag'])
 for name,d in data.items():
  if name==drive:continue
  for leg in ['P','N']:
   vv=ft(d[leg+'_ut'],f,hi);hh=ft(d[leg+'_it'],f,hi);err=hh-vv/50;passive_frequency.append({'frequencyHz':f,'port':name,'leg':leg,'absoluteHminusVover50AmpsSeconds':abs(err),'relativeHminusVover50':abs(err)/abs(vv/50) if abs(vv)>0 else None,'sqrt50CurrentMismatchOverDrivenIncidentAmplitude':np.sqrt(50)*abs(err)/abs(ain)})
for name,h in freeze['filesSha256'].items():assert sha((a.run/name).read_bytes())==h
result={'scope':'INTERRUPTED PARTIAL DIAGNOSTIC ONLY. No normal run receipt exists;95934 requested steps were NOT completed. No source/response settling or window convergence assumed; ratios are raw raised-fixture estimates, no AIR deembedding/HDMI pass. Less than one sinusoid cycle is not an impulse-transfer rejection criterion; actual tails/source Fourier/window bounds govern.1e-30 is division guard only, not measured noise floor.','interruptionReceiptSha256':sha(a.frozen_interruption.read_bytes()),'nativeSha256':m['nativeSha256'],'modelDeckSha256':m['deckSha256'],'runDeckSha256':inputmeta['runDeckSha256'],'drive':drive,'lastReportedStep':61318,'actualCommonSupportSeconds':[lo,hi],'spectral':spectral,'timeAndPassiveLoad':rows,'passiveFrequencyChecks':passive_frequency,'boardQualified':False};a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'partialCommonSupportSeconds':[lo,hi],'sourceAndTX2TimeRows':[v for v in rows if v['port'] in ['source_TX2','receiver_TX2']],'maxAbsolute90to100Difference':max(d['absoluteComplexDifference'] for r in spectral for d in r['differences'] if d['fractions']==[.9,1.])},indent=2))
