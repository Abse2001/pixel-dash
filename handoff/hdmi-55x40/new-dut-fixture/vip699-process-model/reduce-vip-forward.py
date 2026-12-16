"""Modal raw-port response reduction, with finite-window errors; never asserts HDMI pass."""
import argparse,pathlib,json,hashlib,gzip,numpy as np
from runtime_deck import load_deck as run_load
p=argparse.ArgumentParser();p.add_argument('run',type=pathlib.Path);p.add_argument('model',type=pathlib.Path);p.add_argument('--drive',required=True);a=p.parse_args();meta=json.loads((a.model/'receipt.json').read_text());run=json.loads((a.run/'run.json').read_text());assert run['exitCode']==0 and run['guardStop'] is None and run['steps']==95934,'capture incomplete or aborted';assert 'Time for 95934 iterations' in (a.run/'solver.log').read_text();
for name,h in run['filesSha256'].items():assert hashlib.sha256((a.run/name).read_bytes()).hexdigest()==h,'run file hash mismatch'
assert meta['nativeSha256']=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';assert a.drive==meta['excitedPort'],'CLI drive differs from actual model drive';input_meta=json.loads((a.run/'input.json').read_bytes());recipe=json.loads((a.run/'runtime.recipe.json').read_bytes());assert pathlib.Path(recipe['modelDirectory']).resolve()==a.model.resolve();assert run['nativeSha256']==input_meta['nativeSha256']==meta['nativeSha256'];assert run['modelDeckSha256']==input_meta['modelDeckSha256']==recipe['modelDeckSha256']==meta['deckSha256'];assert run['runDeckSha256']==input_meta['runDeckSha256']==recipe['deckSha256']==hashlib.sha256(run_load(a.run)).hexdigest();assert a.drive in [v['name'] for v in meta['sourceAndReceiverPorts']];sha=lambda b:hashlib.sha256(b).hexdigest();data={}
for port in meta['sourceAndReceiverPorts']:
 name=port['name'];data[name]={}
 for leg in ['P','N']:
  for typ in ['ut','it']:
   path=a.run/(name+'_'+leg+'_'+typ);v=np.loadtxt(path,comments='%');assert np.isfinite(v).all() and np.all(np.diff(v[:,0])>0);data[name][leg+'_'+typ]=v
lo=max(v[0,0] for d in data.values() for v in d.values());hi=min(v[-1,0] for d in data.values() for v in d.values());assert hi>lo

def ft(v,f,end):
 ts=np.r_[lo,v[(v[:,0]>lo)&(v[:,0]<end),0],end];val=np.interp(ts,v[:,0],v[:,1]);return np.trapezoid(val*np.exp(-2j*np.pi*f*ts),ts)
def modal(d,f,end):
 pV,nV,pI,nI=[ft(d[k],f,end) for k in ['P_ut','N_ut','P_it','N_it']];return {'d':(pV-nV,(-pI+nI)/2,100.),'c':((pV+nV)/2,-pI-nI,25.)}
rows=[]
for f in [0.,74.25e6,371.25e6,.7425e9,1.485e9,2.97e9,4e9,5e9,8e9,10e9]:
 windows=[]
 for frac in [.8,.9,1.]:
  end=lo+frac*(hi-lo);m={n:modal(v,f,end) for n,v in data.items()};vd,idd,z=m[a.drive]['d'];ain=(vd+z*idd)/(2*np.sqrt(z));assert abs(ain)>1e-30;ports={};incidentPower=0.;outgoingPower=0.
  for n,v in m.items():
   ports[n]={}
   for mode,(V,I,Z) in v.items():
    ai=(V+Z*I)/(2*np.sqrt(Z))/ain;bo=(V-Z*I)/(2*np.sqrt(Z))/ain;incidentPower+=abs(ai)**2;outgoingPower+=abs(bo)**2;ports[n][mode]={'incomingOverDrivenA_realImag':[float(ai.real),float(ai.imag)],'outgoingOverDrivenA_realImag':[float(bo.real),float(bo.imag)]}
  windows.append({'fraction':frac,'endSeconds':end,'drivenAAbsolute':float(abs(ain)),'allModeIncidentPowerOverDrivenIncidentPower':float(incidentPower),'allModeOutgoingPowerOverDrivenIncidentPower':float(outgoingPower),'ports':ports})
 changes=[]
 for name in data:
  for mode in ['d','c']:
   x=complex(*windows[-1]['ports'][name][mode]['outgoingOverDrivenA_realImag']);y=complex(*windows[-2]['ports'][name][mode]['outgoingOverDrivenA_realImag']);changes.append({'port':name,'mode':mode,'absoluteComplex90to100WindowDifference':float(abs(x-y)),'relativeDifferenceIfResponseAbove1eMinus6':float(abs(x-y)/abs(x)) if abs(x)>1e-6 else None})
 rows.append({'frequencyHz':f,'windows':windows,'windowDifferences':changes})
for wi in range(3):
 peak=max(row['windows'][wi]['drivenAAbsolute'] for row in rows);dc=rows[0]['windows'][wi]['drivenAAbsolute']
 for row in rows:row['windows'][wi]['drivenASpectrum']={'amplitudeRelativeToMaximumReportedFrequency':row['windows'][wi]['drivenAAbsolute']/peak,'amplitudeRelativeToFiniteWindowDCIntegral':row['windows'][wi]['drivenAAbsolute']/dc,'absolute1eMinus30CheckIsDivisionGuardOnly':True,'calibratedNoiseFloorKnown':False}
result={'scope':'Raw raised-fixture-plane responses only; no AIRerrorbox transferred, no PCB/device/cable/compliance claim. Actual common8port model nativeR/ground/mesh proof must be assessed separately. All powers normalized to driven differential incoming wave; all16modes retained. Finitecapture DCintegral estimate is not a static/settled measurement.','nativeSha256':meta['nativeSha256'],'modelDeckSha256':meta['deckSha256'],'actualRunDeckSha256':sha(run_load(a.run)),'drive':a.drive,'commonCapturedWindowSeconds':[lo,hi],'modalConvention':'Vd=Vp-Vn; Id=(-Hp+Hn)/2 intoDUT; Vc=(Vp+Vn)/2; Ic=-Hp-Hn. Zdiff100/Zcm25; each raw trace uses native timestamps.','rows':rows,'noPhysicalComplianceThresholdApplied':True,'boardQualified':False};(a.run/'common-forward-reduction.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'maxAbsoluteComplex90to100WindowDifference':max(v['absoluteComplex90to100WindowDifference'] for row in rows for v in row['windowDifferences']),'windowSeconds':[lo,hi]},indent=2))
