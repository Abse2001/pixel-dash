#!/usr/bin/env python3
"""Independent completed throughput-only readback, no solver or XML/VTR loading."""
from pathlib import Path
import argparse,json,hashlib,re,numpy as np
p=argparse.ArgumentParser();p.add_argument('run',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();folder=a.run;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();r=json.loads((folder/'run.json').read_text());i=json.loads((folder/'input.json').read_text());recipe=json.loads((folder/'runtime.recipe.json').read_text());m=json.loads(Path('/workspace/hdmi-ms-common4f-post-plane-memfd-v3/receipt.json').read_text())
assert r['threads']==i['threads'] and r['threads'] in [1,3]
assert r['launcherSha256']=={3:'c3001bcac783b34a45d2cd2cd9753919a147474d8a81608d37a65bef144977e7',1:'55c16dffd15556a0394fae038bdac98906d683b6c4ced2255b3aa6c5c3e90ed4'}[r['threads']]
assert r['normalPerformanceRun']and r['exitCode']==0 and r['guardStop']is None and r['actualNativeSteps']==r['stepsRequested']==i['stepsRequested']==recipe['steps']==1000
assert r['nativeSha256']==i['nativeSha256']=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';assert r['modelDeckSha256']==i['modelDeckSha256']==recipe['modelDeckSha256']=='fdc59a67158a6f2033fdad139089816cd5e5a9b7efa13d6c6bbb81d5796f86aa';assert r['runDeckSha256']==i['runDeckSha256']==recipe['runDeckSha256']
expected=[v['name']+'_'+leg+'_'+typ for v in m['sourceAndReceiverPorts']for leg in['P','N']for typ in['ut','it']]+[v['name']for v in m['measurementProbeContracts']];assert len(set(expected))==88 and set(i['expectedProbeFiles'])==set(expected)and len(i['expectedProbeFiles'])==88
assert set(expected)|{'solver.log','input.json','runtime.recipe.json','et','ht'}<=set(r['filesSha256']);assert 'supervisor.stdout'not in r['filesSha256']and 'run.json'not in r['filesSha256']
for n,dig in r['filesSha256'].items():assert sha(folder/n)==dig
text=(folder/'solver.log').read_text();matches=re.findall(r'Time for\s+(\d+)\s+iterations with\s+([0-9.eE+]+)\s+cells\s*:\s*([0-9.eE+]+)\s*sec',text);assert len(matches)==1;steps,grid,seconds=matches[0];assert int(steps)==1000 and float(grid)==m['mesh']['cells']==6487728 and float(seconds)==r['actualMarchSeconds'];lengths=re.findall(r'Excitation signal length is:\s+(\d+)\s+timesteps',text);assert lengths and int(lengths[-1])==1000
traces=[]
for n in expected:
 v=np.loadtxt(folder/n,comments='%');assert v.ndim==2 and v.shape[1]==2 and len(v)>=2 and np.isfinite(v).all()and np.all(np.diff(v[:,0])>0);traces.append(dict(file=n,sha256=sha(folder/n),rows=len(v),firstSeconds=float(v[0,0]),lastSeconds=float(v[-1,0]),peakAbs=float(max(abs(v[:,1])))))
assert r['probeCount']==len(r['probes'])==88
for t in traces:assert next(v for v in r['probes']if v['file']==t['file'])=={k:t[k]for k in ['file','rows','firstSeconds','lastSeconds']}
source=[]
for n in ['et','ht']:
 v=np.loadtxt(folder/n,comments='%');assert v.shape==(1000,2)and np.isfinite(v).all()and np.all(np.diff(v[:,0])>0);source.append(dict(file=n,sha256=sha(folder/n),rows=len(v),firstSeconds=float(v[0,0]),lastSeconds=float(v[-1,0]),firstAmplitude=float(v[0,1]),lastAmplitude=float(v[-1,1])))
assert i['performanceOnly']and i['fullGaussianDeliberatelyTruncated']and not i['electricalQualification'];assert r['peakRssBytes']<=4*2**30 and r['peakCgroupMemoryBytes']<=13*2**30 and r['minimumWorkspaceFreeBytes']>=2**31
march=float(seconds);nonmarch=r['wallSeconds']-march;scaled=march*95934/1000
out=dict(scope='Independent completed1000step performance/IObudget readback. FullGaussian truncated; nottemporalsettling/channel/HDMIqualification.',runReceiptSha256=sha(folder/'run.json'),launcherSha256=r['launcherSha256'],nativeSha256=r['nativeSha256'],modelDeckSha256=r['modelDeckSha256'],actualNativeIterations=int(steps),nativeReportedGridPoints=float(grid),intervalCells=m['mesh']['intervalCells'],threads=r['threads'],actualMarchSeconds=march,nativePipelineWallSeconds=r['wallSeconds'],nonMarchAndSupervisionRemainderSeconds=nonmarch,secondsPerStepEarlyPilot=march/1000,arithmetic95934MarchAtSameEarlyRateSeconds=scaled,twiceScaledMarchPlusRemainderBudgetSeconds=nonmarch+2*scaled,lateRateOrETAguaranteed=False,all88FiniteMonotonicAndHashesVerified=True,allInternalHashesVerified=True,sourceSignals=source,actualCommonProbeSupportSeconds=[max(t['firstSeconds']for t in traces),min(t['lastSeconds']for t in traces)],traces=traces,guardsWithinReportedLimits=True,boardQualified=False)
a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:out[k]for k in ['actualNativeIterations','nativeReportedGridPoints','threads','actualMarchSeconds','all88FiniteMonotonicAndHashesVerified','twiceScaledMarchPlusRemainderBudgetSeconds']}))
