"""READ-ONLY final numerical-output admission; no solver, no active-output writes.
Run only after owner freezes both indexes and all528 results. Writes own receipt.
"""
from pathlib import Path
import hashlib,json,math,sys
import numpy as np
P=Path(__file__).parent;S=Path('/workspace/hdmi-wholeboard-si');I=Path('/workspace/hdmi-wholeboard-inventory');N='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
indexes=[S/'expanded-case-index.json',S/'addon-case-index.json'];a,b=[json.load(open(f))for f in indexes];jobs=a['cases']+b['cases'];assert len(a['cases'])==504 and len(b['cases'])==24 and len(jobs)==528
ids=[j['id']for j in jobs];assert len(ids)==len(set(ids))==528
reject=set(a['rejectedInitialNominalCaseIds']);assert len(reject)==29 and not reject.intersection(ids)
popsha=sha(I/'population.json');assert json.load(open(I/'population.json'))['nativeSha256']==N
mi=json.load(open(S/'inputs4f/manifest.json'));assert mi['nativeSha256']==N and mi['namedPadNets']==206
for name,h in mi['filesSha256'].items():assert sha(S/'inputs4f'/name)==h
rows=[];sourcecache={};falseProxy=[]
for j in jobs:
 
 if j['group']in ['DDR3L-clock','DDR3L-address-control']:assert j['io'].get('rt')is None
 if j['group'].startswith('DDR3L'):assert j['io']['v']==1.35
 if j['group']=='DDR3L-DQS'and'-write-'in j['id']:
  ron={'typ':43.912,'strong_light':43.21204272,'weak_heavy':44.61722672}[j['corner']];assert abs(j['io']['ron']-ron)<1e-10
 folder=S/'cases'/j['id'];rp=folder/'result.json';r=json.load(open(rp));c=json.load(open(folder/'case.json'));assert c==j and r['id']==j['id']and r['group']==j['group']and r['ioScenario']==j['io']
 plan=S/('expanded-plans'if j in a['cases']else'addon-plans')/(j['id']+'.json');assert plan.is_file(),plan
 assert r['caseSha256']==sha(plan)==sha(folder/'case.json');assert r['nativeSha256']==N and r['populationSha256']==popsha and r['netlistSha256']==sha(folder/'netlist.txt');assert r['status']=='complete'
 src=r['modelSourceSha256'];assert {'channel-runner-v3.py','configure.py','inputs4f/manifest.json'}<=src.keys();lib=Path(r['workerModelLib']);assert lib.parent==S and lib.name in ['worker-lib-0','worker-lib-1']
 expected={'channel-runner-v3.py','configure.py','inputs4f/manifest.json'}|{str((lib/n).relative_to(S))for n in ['channel.py','engine.py','field2d.py','fdsolve.py']};assert set(src)==expected
 for name,h in src.items():
  if name not in sourcecache:sourcecache[name]=sha(S/name)
  assert sourcecache[name]==h,(j['id'],name)
 m=r['metrics'];assert m['noProtocolOrEyePass']is True and isinstance(m['stepSettlingProxySatisfied'],bool)
 for k in ['incrementalLateVoltageV','tailPeakToPeakLast2nsV','maximumStepV','minimumStepV','tailRelativeToLateFinal']:assert type(m[k])in[int,float]and math.isfinite(m[k])
 assert m['minimumStepV']<=m['maximumStepV']and m['tailPeakToPeakLast2nsV']>=0 and m['tailRelativeToLateFinal']>=0
 t0,t1=m['modeledTimeSupportPs'];assert t0==0 and t1 in [9999.,19999.,39999.]
 cross=m['firstHalfFinalCrossingPs'];assert cross is None or type(cross)in[int,float]and math.isfinite(cross)and t0<=cross<=t1
 with np.load(folder/'compact-step.npz',allow_pickle=False)as z:
  assert set(z.files)=={'tPs','voltageV'};t=z['tPs'];v=z['voltageV'];assert t.ndim==v.ndim==1 and t.shape==v.shape and len(t)==601;assert np.isfinite(t).all()and np.isfinite(v).all()and np.all(np.diff(t)>0);assert t[0]==t0 and t[-1]==t1
  assert v.min()>=m['minimumStepV']-1e-12 and v.max()<=m['maximumStepV']+1e-12
  # Full-window downsample preserves exact boundaries but cannot reproduce full-rate extrema/tails.
 if not m['stepSettlingProxySatisfied']:falseProxy.append(j['id'])
 rows.append({'id':j['id'],'resultSha256':sha(rp),'caseSha256':r['caseSha256'],'compactSha256':sha(folder/'compact-step.npz'),'supportPs':[t0,t1],'proxySatisfied':m['stepSettlingProxySatisfied']})
final=json.load(open(S/'finalcase-index.json'));assert final['count']==528 and len(final['cases'])==528;fm={q['id']:q for q in final['cases']};assert len(fm)==528 and set(fm)==set(ids)
for q in rows:
 z=fm[q['id']];assert z['sourceSha256']==q['resultSha256']and z['planSha256']==q['caseSha256']and z['compactSha256']==q['compactSha256']
summary=json.load(open(S/'wholeboard-summary.json'));assert summary['executedValidCorrectedCases']==528 and summary['mainCaseCount']==504 and summary['separateCarrierSegmentCases']==24 and summary['nativeSha256']==N and set(summary['rejectedInitialCaseIds'])==reject and summary['insufficientSettlingProxyCaseIds']==falseProxy
hc={str(t):sum(q['supportPs'][1]==t for q in rows)for t in [9999.,19999.,39999.]};assert summary['horizonCountsPs']==hc
out={'finalSummarySha256':sha(S/'wholeboard-summary.json'),'finalIndexSha256':sha(S/'finalcase-index.json'),'summaryAndFinalIndexAll528BindingsMatch':True,'horizonCountsPs':hc,'correctedDqsWriteClockFactorVerified':True,'scope':'Independent final output identity/finite/full-window compact-array admission only; not rerun channel solves, full-rate tail recomputation, protocol/eye/physical pass.','nativeSha256':N,'expectedCases':528,'admittedUniqueCases':len(rows),'expanded504':True,'carrier24':True,'excludedRejectedInitialModels':sorted(reject),'allInputCasePopulationModelHashesMatch':True,'all601SampleWindowsFiniteMonotonicWithExactBoundaries':True,'notSettledAtMaximumHorizonCases':falseProxy,'numericalExecutionCompleteNotElectricalPass':True,'allSourceHashes':sourcecache,'indexHashes':{f.name:sha(f)for f in indexes},'cases':rows}
(P/'si-final-admission.json').write_text(json.dumps(out,indent=2)+'\n');print(sha(P/'si-final-admission.json'),len(rows),len(falseProxy))
