#!/usr/bin/env python3
"""Explicit interrupted-capture diagnostic, never a normal-run completion substitute."""
from pathlib import Path
import argparse,json,hashlib,importlib.util
import numpy as np
p=argparse.ArgumentParser();p.add_argument('run',type=Path);p.add_argument('model',type=Path);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--manifest-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
here=Path(__file__).resolve().parent;spec=importlib.util.spec_from_file_location('independent_math',here/'read-independent.py');q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
assert q.digest(a.manifest)==a.manifest_sha256,'Interruption manifest changed'
frozen=json.loads(a.manifest.read_text());meta=json.loads((a.model/'receipt.json').read_text());assert not(a.run/'run.json').exists(),'Use normal guarded reader for normally completed data'
assert frozen['state']=='INTERRUPTED_BY_ENVIRONMENT_LOSS_COMPLETION_UNVERIFIED_NOT_NORMAL_EXIT'
assert frozen['runJsonAbsent'] and frozen['normalCompletionLogMarkerAbsent'] and frozen['actualCompletedStepsUnknown']
assert frozen['requestedSteps']==95934 and frozen['rawProbeCount']==32
input_meta=json.loads((a.run/'input.json').read_text());recipe=json.loads((a.run/'runtime.recipe.json').read_text())
assert input_meta['nativeSha256']==meta['nativeSha256']=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
assert input_meta['modelDeckSha256']==recipe['modelDeckSha256']==meta['deckSha256']=='28a4d36e98362e7ab5bacf34033a7fd869188814992860e30410d420707bfef8'
names=[v['name']for v in meta['sourceAndReceiverPorts']];assert len(names)==8 and len(set(names))==8
files={n+'_'+k for n in names for k in ['P_ut','N_ut','P_it','N_it']};assert files<=set(frozen['filesSha256'])
for name,dig in frozen['filesSha256'].items():assert q.digest(a.run/name)==dig,'Frozen file changed:'+name
assert recipe['steps']==input_meta['steps']==95934 and recipe['deckSha256']==input_meta['runDeckSha256']
assert Path(recipe['modelDirectory']).resolve()==a.model.resolve()
assert q.digest(a.model/'pec-topology.json')==input_meta['modelTopologyProofSha256']
data={n:{k:q.load(a.run/(n+'_'+k))for k in ['P_ut','N_ut','P_it','N_it']}for n in names}
lo=max(v[0,0]for d in data.values()for v in d.values());hi=min(v[-1,0]for d in data.values()for v in d.values());drive=meta['excitedPort'];rows=[]
for f in q.FREQS:
 windows=[]
 for frac in [.8,.9,1.]:
  end=lo+frac*(hi-lo);m={n:q.modes(d,lo,end,f)for n,d in data.items()};aa=q.wave(*m[drive]['d'])[0];assert abs(aa)>1e-30
  ports={}
  for n,d in m.items():
   ports[n]={}
   for mode,values in d.items():
    incoming,outgoing=q.wave(*values);x=incoming/aa;y=outgoing/aa;ports[n][mode]={'incoming':[x.real,x.imag],'outgoing':[y.real,y.imag]}
  windows.append(dict(fraction=frac,endSeconds=end,drivenA=[aa.real,aa.imag],drivenAAbs=abs(aa),ports=ports))
 differences=[]
 for i,j in [(0,1),(1,2),(0,2)]:
  for n in names:
   for mode in ['d','c']:
    x=complex(*windows[j]['ports'][n][mode]['outgoing']);y=complex(*windows[i]['ports'][n][mode]['outgoing']);differences.append(dict(port=n,mode=mode,fractions=[windows[i]['fraction'],windows[j]['fraction']],absoluteComplexDifference=abs(x-y),fullerWindowResponseMagnitude=abs(x),relativeDifference=abs(x-y)/abs(x)if abs(x)else None))
 afull=complex(*windows[2]['drivenA']);af90=complex(*windows[1]['drivenA']);rows.append(dict(frequencyHz=f,windows=windows,windowDifferences=differences,drivenIncident90to100RelativeComplexChange=abs(af90-afull)/abs(afull)))
for j in range(3):
 peak=max(r['windows'][j]['drivenAAbs']for r in rows)
 for r in rows:r['windows'][j]['drivenARelativeReportedFrequencyMaximum']=r['windows'][j]['drivenAAbs']/peak
traces={}
for n,d in data.items():
 for key,v in d.items():
  sq=v.copy();sq[:,1]**=2;total=q.integrate(sq,lo,hi).real;tail=q.integrate(sq,lo+.8*(hi-lo),hi).real;peak=max(abs(v[:,1]));traces[n+'_'+key]=dict(rows=len(v),firstSeconds=float(v[0,0]),lastSeconds=float(v[-1,0]),maxTimeStepSeconds=float(max(np.diff(v[:,0]))),peakAbs=float(peak),finalAbsOverPeak=float(abs(v[-1,1])/peak)if peak else None,last20PercentSquaredTraceFraction=tail/total if total else None)
# Voltage-only modal tails use native U timestamps and exact partial-window clipping.
modal_tails={}
for n,d in data.items():
 assert np.array_equal(d['P_ut'][:,0],d['N_ut'][:,0])
 modal_tails[n]={}
 for mode,voltage,z in [('d',d['P_ut'][:,1]-d['N_ut'][:,1],100.),('c',(d['P_ut'][:,1]+d['N_ut'][:,1])/2,25.)]:
  v=np.column_stack([d['P_ut'][:,0],voltage]);sq=v.copy();sq[:,1]=voltage*voltage/z;total=q.integrate(sq,lo,hi).real;tail=q.integrate(sq,lo+.8*(hi-lo),hi).real;peak=float(max(abs(voltage)))
  modal_tails[n][mode]=dict(finalAbsVoltageOverPeak=float(abs(np.interp(hi,v[:,0],v[:,1]))/peak)if peak else None,last20PercentV2OverZProxyFraction=tail/total if total else None,scope='Native U timestamps; exact intersection/endpoints andtailstart interpolation, not a Poynting-energy calibration.')
passive=[]
for n,d in data.items():
 if n==drive:continue
 for leg in ['P','N']:
  for f in q.FREQS:
   v=q.integrate(d[leg+'_ut'],lo,hi,f);current=q.integrate(d[leg+'_it'],lo,hi,f);expected=v/50
   source_abs=next(row['windows'][-1]['drivenAAbs']for row in rows if row['frequencyHz']==f)
   passive.append(dict(port=n,leg=leg,frequencyHz=f,absoluteComplexCurrentIntegralError=abs(current-expected),expectedCurrentIntegralMagnitude=abs(expected),relativeError=abs(current-expected)/abs(expected)if abs(expected)else None,sourceNormalizedLegIncomingResidualAmplitude=(50**.5/2)*abs(current-expected)/source_abs,relativeErrorNotPhysicalPassCriterion=True))
# Recheck every input after arithmetic, preventing a stale/final file mixture.
for name,dig in frozen['filesSha256'].items():assert q.digest(a.run/name)==dig
result=dict(captureStatus='INTERRUPTED',normalCompletionVerified=False,requestedSteps=95934,partialIterationEvidence={'lastLogReportedStep':frozen['lastLogReportedStep'],'actualCompletedStepsUnknown':True},manifestSha256=q.digest(a.manifest),mathReaderSha256=q.digest(here/'read-independent.py'),nativeSha256=meta['nativeSha256'],modelDeckSha256=meta['deckSha256'],drive=drive,commonPartialSupportSeconds=[lo,hi],all32FrozenProbeHashesVerified=True,rows=rows,rawTraceTails=traces,modalVoltageTails=modal_tails,passiveLoadChecks=passive,scope='Interrupted partial-window engineering diagnostic only. 100percent denotes100percent of surviving common support, NOT requestedrun completion. No source/noise floor calibrated; complex-window changes do not bound missingfuturetail. No AIRdeembedding/nativechange/solver/HDMIqualification.',qualified=False)
a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(status=result['captureStatus'],partialSupportSeconds=[lo,hi],maxAbsoluteComplexWindowChange=max(d['absoluteComplexDifference']for r in rows for d in r['windowDifferences']),qualified=False)))
