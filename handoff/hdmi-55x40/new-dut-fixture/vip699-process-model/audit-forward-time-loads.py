"""Completed raw-capture modal/time/load audit; active source is not a passive V/R load."""
import pathlib,argparse,json,hashlib,numpy as np
p=argparse.ArgumentParser();p.add_argument('run',type=pathlib.Path);p.add_argument('model',type=pathlib.Path);a=p.parse_args();r=json.loads((a.run/'run.json').read_bytes());assert r['exitCode']==0 and r['guardStop'] is None and r['steps']==95934;assert 'Time for 95934 iterations' in(a.run/'solver.log').read_text();sha=lambda b:hashlib.sha256(b).hexdigest()
for name,h in r['filesSha256'].items():assert sha((a.run/name).read_bytes())==h
meta=json.loads((a.model/'receipt.json').read_bytes());drive=meta['excitedPort'];rows=[];spectral=[];freqs=[74.25e6,371.25e6,742.5e6,1.485e9,2.97e9,4e9,5e9,8e9,10e9]
def ft(v,f,lo,hi):
 t=np.r_[lo,v[(v[:,0]>lo)&(v[:,0]<hi),0],hi];return np.trapezoid(np.interp(t,v[:,0],v[:,1])*np.exp(-2j*np.pi*f*t),t)
for port in meta['sourceAndReceiverPorts']:
 name=port['name'];d={leg+'_'+typ:np.loadtxt(a.run/(name+'_'+leg+'_'+typ),comments='%') for leg in ['P','N'] for typ in ['ut','it']};assert all(np.isfinite(v).all() and np.all(np.diff(v[:,0])>0) for v in d.values());lo=max(v[0,0] for v in d.values());hi=min(v[-1,0] for v in d.values());ts=d['P_ut'][:,0];ts=ts[(ts>=lo)&(ts<=hi)];v={key:np.interp(ts,q[:,0],q[:,1]) for key,q in d.items()};vd=v['P_ut']-v['N_ut'];vc=(v['P_ut']+v['N_ut'])/2;idd=(-v['P_it']+v['N_it'])/2;ic=-v['P_it']-v['N_it'];mode={}
 for label,V,I,Z in [('d',vd,idd,100.),('c',vc,ic,25.)]:
  proxy=V*V/Z;total=np.trapezoid(proxy,ts);tail=ts>=ts[0]+.8*(ts[-1]-ts[0]);peak=float(max(abs(V)));mode[label]={'peakTestVoltage':peak,'finalAbsOverPeak':float(abs(V[-1])/peak) if peak else None,'last20percentV2OverRProxyFraction':float(np.trapezoid(proxy[tail],ts[tail])/total) if total else None,'signedWorkIntoModelJoulesProxy':float(np.trapezoid(V*I,ts))}
 loads=[]
 if name!=drive:
  for leg in ['P','N']:
   u=d[leg+'_ut'];h=d[leg+'_it'];t=h[:,0];sel=(t>=lo)&(t<=hi);expected=np.interp(t[sel],u[:,0],u[:,1])/50;measured=h[sel,1];err=measured-expected;loads.append({'leg':leg,'passiveRohm':50,'absoluteRmsCurrentDifferenceAmps':float(np.sqrt(np.mean(err**2))),'relativeRmsDifference':float(np.linalg.norm(err)/np.linalg.norm(expected)) if np.linalg.norm(expected)>0 else None})
   for f in freqs:
    V=ft(u,f,lo,hi);H=ft(h,f,lo,hi);expected=V/50;spectral.append({'port':name,'leg':leg,'frequencyHz':f,'absoluteComplexCurrentErrorAmpsSeconds':float(abs(H-expected)),'relativeComplexCurrentError':float(abs(H-expected)/abs(expected)) if abs(expected)>0 else None})
 rows.append({'port':name,'actualSupportSeconds':[lo,hi],'isActiveSource':name==drive,'modes':mode,'passiveLegChecks':loads,'activeSourceVoverRNotAssumed':name==drive})
out={'scope':'Raw normalized-test-field modal energy/tail and passive-port H versus V/50 checks. Active source is impressed excitation, NOT a passive V/R load. Voltage is not actual HDMI driver swing; signed modal V*I is a port-work proxy, not independently calibrated full Poynting power. No AIR errorbox transfer/deembedding/HDMI pass.','modelDeckSha256':meta['deckSha256'],'runReceiptSha256':sha((a.run/'run.json').read_bytes()),'allPortActualCommonSupportSeconds':[max(v['actualSupportSeconds'][0] for v in rows),min(v['actualSupportSeconds'][1] for v in rows)],'ports':rows,'passiveFrequencyChecks':spectral,'actualOperatorSourceRVerificationRequiredSeparately':True,'boardQualified':False};(a.run/'raw-time-load-audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'actualCommonSupportSeconds':out['allPortActualCommonSupportSeconds'],'passiveLegsChecked':sum(len(v['passiveLegChecks']) for v in rows)},indent=2))
