"""Declared rate sensitivity from the same corrected DDR LTI kernels.

No new channel solves, hardware settings, mask verdict or physical speed limit.
"""
from pathlib import Path
import argparse,collections,hashlib,json,math
import numpy as np
from eye_math import reduce
p=argparse.ArgumentParser();p.add_argument('--si',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();si=a.si;out=a.out;out.mkdir(exist_ok=True,parents=True)
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
J=lambda p:json.loads(p.read_bytes())
SHA='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
planPaths={x['id']:Path(x['casePath']) for x in json.loads((si/'repair-circuit-diff.json').read_text())['rows']}
index=J(si/'repaired-finalcase-index.json');bridge=J(si/'repaired-wholeboard-site-bridge.json');assert bridge['nativeSha256']==SHA and index['count']==528
byid={c['id']:c for c in index['cases']};kernels={c['id']:c for c in J(si/'repaired-visual-kernel-index.json')['selected']}
rates=[400,600,800,1000,1200,1400,1600];rtvalues=[60,120];corners=['strong_light','typ','weak_heavy'];candidate=collections.defaultdict(list);rows=[];comparisons=[]
for c in bridge['cases']:
 if c['coverageId'] not in ['DDR3L-DQ','DDR3L-DM','DDR3L-DQS']:continue
 source=byid[c['id']];d=Path(source['source']).resolve().parent;assert d.is_relative_to(si.resolve());assert H(planPaths[c['id']])==source['planSha256'];plan=J(planPaths[c['id']]);raw=J(d/'result.json');rt=plan['io'].get('rt');assert rt in [None,*rtvalues]
 assert H(d/'result.json')==source['sourceSha256'] and H(d/'compact-step.npz')==source['compactSha256'] and raw['metrics']['stepSettlingProxySatisfied']
 with np.load(d/'compact-step.npz',allow_pickle=False) as z:t=z['tPs'];v=z['voltageV']
 for rate in rates:
  m=reduce(t,v,1e6/rate,raw['metrics']['incrementalLateVoltageV']);row={'id':c['id'],'rateMTs':rate,'rtOhm':rt,'corner':c['corner'],'coverageId':c['coverageId'],'metrics':m,'sourceResultSha256':source['sourceSha256'],'sourceCompactSha256':source['compactSha256']};rows.append(row)
  for setting in rtvalues if rt is None else [rt]:candidate[rate,setting,c['corner']].append((m['height_mV'],c,d,t,v,raw))
  if c['id'] in kernels:
   k=kernels[c['id']];assert H(Path(k['source']))==k['sha256'] and k['resultSha256']==source['sourceSha256'] and k['netlistSha256']==raw['netlistSha256']
   with np.load(k['source'],allow_pickle=False) as z:fm=reduce(z['tPs'],z['differentialOrSingleV'],1e6/rate,raw['metrics']['incrementalLateVoltageV'])
   comparisons.append({'id':c['id'],'rateMTs':rate,'heightErrorPercentFinal':abs(m['height_mV']-fm['height_mV'])/(m['sourceKernelFinalV']*10),'widthDifferenceUI':m['width_UI']-fm['width_UI'],'fullKernelSha256':k['sha256']})
points=[]
for rate in rates:
 for rt in rtvalues:
  for corner in corners:
   values=candidate[rate,rt,corner];assert values
   _,c,d,t,v,raw=min(values,key=lambda x:x[0]);m,eye=reduce(t,v,1e6/rate,raw['metrics']['incrementalLateVoltageV'],True,'DQS' in c['coverageId']);eye['sourceCompactSha256']=byid[c['id']]['compactSha256']
   points.append({'rateMTs':rate,'rtOhm':rt,'corner':corner,'worstCaseId':c['id'],'metrics':m,'eye':eye,'lineScenarioCount':len(values),'method':'Worst estimated LTI opening among saved DQ/DM/DQS read/write cases with this write RTT and sensitivity corner; shared read cases retain RTT off. Same saved kernel reused; no fresh electrical solve or device speed qualification.'})
assert len(points)==42 and len(rows)==174*7
receipt={'nativeSha256':SHA,'scope':'Derived DDR rate sensitivity, not hardware overclocking, memory speed limit, receiver/protocol margin or extra channel solves.','configuredRateMTs':800,'ratesMTs':rates,'staticWriteRTTvaluesOhm':rtvalues,'readRTT':'off in both comparisons','newChannelSolves':0,'derivedCaseRatePoints':len(rows),'plottedWorstPoints':len(points),'sourceFinalIndexSha256':H(si/'repaired-finalcase-index.json'),'sourceScriptSha256':H(Path(__file__)),'sourceEyeMathSha256':H(Path(__file__).with_name('eye_math.py')),'comparisons':comparisons,'maximumObservedHeightErrorPercentFinal':max(x['heightErrorPercentFinal'] for x in comparisons),'maximumObservedWidthDifferenceUI':max(abs(x['widthDifferenceUI']) for x in comparisons),'limits':['Rate changes only the mathematical symbol spacing in a fixed LTI superposition.','I/O drive, static write termination (read RTT off), nominal geometry and fitted passives stay fixed; real rate-dependent calibration/training and ODT transitions are excluded.','601-sample finite step and constant-tail assumptions remain; full1ps selected-kernel comparisons test sampling sensitivity only.','No voltage/time mask or data-sheet setup/hold verdict is computed. A positive opening does not establish operation.'],'rows':rows,'points':points}
(out/'ddr-rate-reduction.json').write_text(json.dumps(receipt,separators=(',',':'),allow_nan=False)+'\n')
study={'nativeSha256':SHA,'source':{'url':'downloads/ddr-rate-reduction.json','sha256':H(out/'ddr-rate-reduction.json')},'rates':rates,'settings':rtvalues,'corners':corners,'configuredRateMTs':800,'points':points,'newChannelSolves':0,'scope':receipt['scope'],'limits':receipt['limits']}
(out/'ddr-rate-study.json').write_text(json.dumps(study,separators=(',',':'),allow_nan=False)+'\n')
print(json.dumps({k:receipt[k] for k in ['derivedCaseRatePoints','plottedWorstPoints','newChannelSolves','maximumObservedHeightErrorPercentFinal','maximumObservedWidthDifferenceUI']}))
