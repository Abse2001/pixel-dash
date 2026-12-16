import pathlib,json,hashlib,numpy as np
p=pathlib.Path('/workspace');out={}
for case in ['100-diff','25-diff','400-diff','200-diff','100-common']:
 d=p/('hdmi-ms-grounded-air'+case);m=json.loads((d/'input.json').read_text());run=json.loads((d/'march-run.json').read_text());assert run['exit']==0 and run['guardStop'] is None
 rows={}
 for side in ['source','load']:
  traces={n:np.loadtxt(d/(side+'_'+n),comments='%') for n in ['P_ut','N_ut','P_it','N_it']};lo=max(a[0,0] for a in traces.values());hi=min(a[-1,0] for a in traces.values());ts=traces['P_ut'][:,0];ts=ts[(ts>=lo)&(ts<=hi)];v={n:np.interp(ts,a[:,0],a[:,1]) for n,a in traces.items()};vd=v['P_ut']-v['N_ut'];vc=(v['P_ut']+v['N_ut'])/2;id=(v['P_it']-v['N_it'])/2;ic=v['P_it']+v['N_it'];R=m['loadOhmDifferential'] if side=='load' else 100
  selected=vc if m['drive']=='common' else vd;expected=vc/(R/4) if m['drive']=='common' else vd/R;measured=ic if m['drive']=='common' else id;energy=selected**2/R;total=np.trapezoid(energy,ts);tail=ts>=ts[0]+.8*(ts[-1]-ts[0]);peak=float(max(abs(selected)))
  row={'captureSeconds':[float(ts[0]),float(ts[-1])],'peakVoltage':peak,'finalAbsVoltageOverPeak':float(abs(selected[-1])/peak),'last20PercentV2OverRProxyFraction':float(np.trapezoid(energy[tail],ts[tail])/total),'leakageOtherModeRmsOverDrivenMode':float(np.linalg.norm(vd if m['drive']=='common' else vc)/np.linalg.norm(selected))}
  if side=='load':row['passiveHvsVoverRModalRmsRelativeError']=float(np.linalg.norm(measured-expected)/np.linalg.norm(expected))
  rows[side]=row
 out[case]={'deckSha256':m['deckSha256'],'marchReceiptSha256':hashlib.sha256((d/'march-run.json').read_bytes()).hexdigest(),'groundPathProofSha256':hashlib.sha256((d/'ground-path-proof.json').read_bytes()).hexdigest(),'rows':rows}
r={'scope':'GroundedAIR modal/time-domain normalization only. Common100is a matched reference control, not three-standardCMcalibration. Differential knownstandards have independent200holdout separately. Nothing transferred towholeboard or device.','cases':out,'boardQualified':False};dest=pathlib.Path(__file__).with_name('grounded-modes.json');dest.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
