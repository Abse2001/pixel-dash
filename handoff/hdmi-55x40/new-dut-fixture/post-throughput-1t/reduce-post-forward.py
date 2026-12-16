"""Completed single-drive raw raised/post observations; no S-matrix/deembedding/compliance claim."""
import pathlib,json,hashlib,argparse,re,numpy as np
from measurement_deck import load_deck
p=argparse.ArgumentParser();p.add_argument('run',type=pathlib.Path);p.add_argument('model',type=pathlib.Path);a=p.parse_args();sha=lambda b:hashlib.sha256(b).hexdigest();r=json.loads((a.run/'run.json').read_bytes());modelReceiptBytes=(a.model/'receipt.json').read_bytes();assert sha(modelReceiptBytes)=='50437aa8c54c6c0d221523a56b9d5993f84981255f62c41bb43d06659b7e88f9','post observation metadata changed';assert sha((a.model/'measurement.recipe.json').read_bytes())=='e0b9bfdb2d86d6666ade7ef85e005981917c66370e59b86f097e3b2da03289c0','measurement recipe changed';m=json.loads(modelReceiptBytes);i=json.loads((a.run/'input.json').read_bytes());recipe=json.loads((a.run/'runtime.recipe.json').read_bytes());assert r.get('normalRawCapture') is True,'requires actual normal95934 fullcapture, notperformance/partial';assert r['exitCode']==0 and r['guardStop'] is None and r['actualNativeSteps']==r['stepsRequested']==95934;assert m['excitedPort']==i['drive']=='source_TX2';assert m['nativeSha256']==i['nativeSha256']==r['nativeSha256']=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';assert m['deckSha256']==i['modelDeckSha256']==r['modelDeckSha256']==recipe['modelDeckSha256']=='fdc59a67158a6f2033fdad139089816cd5e5a9b7efa13d6c6bbb81d5796f86aa';assert pathlib.Path(recipe['modelDirectory']).resolve()==a.model.resolve();assert recipe['steps']==95934
assert {'input.json','runtime.recipe.json','solver.log','et','ht'}<=set(r['filesSha256']),'mandatory provenance file not hash-bound'
for n,h in r['filesSha256'].items():assert sha((a.run/n).read_bytes())==h,'run hash mismatch:'+n
raw=load_deck(a.model);old=b'NumberOfTimesteps="1"';new=b'NumberOfTimesteps="95934"';assert raw.count(old)==1;assert sha(raw.replace(old,new,1))==r['runDeckSha256']==i['runDeckSha256']==recipe['runDeckSha256'];text=(a.run/'solver.log').read_text();assert re.search(r'Time for\s+95934\s+iterations',text) and re.search(r'Excitation signal length is:\s+22669\s+timesteps',text)
names=[p['name']+'_'+leg+'_'+typ for p in m['sourceAndReceiverPorts'] for leg in ['P','N'] for typ in ['ut','it']]+[q['name'] for q in m['measurementProbeContracts']];assert len(names)==len(set(names))==88 and set(names)<=set(r['filesSha256']);d={n:np.loadtxt(a.run/n,comments='%') for n in names};assert all(v.ndim==2 and v.shape[1]==2 and len(v)>=98 and np.isfinite(v).all() and np.all(np.diff(v[:,0])>0) for v in d.values());lo=max(v[0,0] for v in d.values());hi=min(v[-1,0] for v in d.values());assert hi-lo>=1.2e-9

def ft(v,f,end):
 t=np.r_[lo,v[(v[:,0]>lo)&(v[:,0]<end),0],end];return np.trapezoid(np.interp(t,v[:,0],v[:,1])*np.exp(-2j*np.pi*f*t),t)
def modes(port,values,frame):
 n=port['name'];prefix=n+'_' if frame=='raised' else n+'_post_';ref=0 if frame=='raised' else sum(values[q] for q in port['postPlaneObservation']['addedGroundReferenceSegments']);vp=values[prefix+'P_ut']+ref;vn=values[prefix+'N_ut']+ref;hp=values[prefix+'P_it'];hn=values[prefix+'N_it'];return {'d':(vp-vn,(-hp+hn)/2,100.),'c':((vp+vn)/2,-hp-hn,25.)}
def ri(v):return [float(v.real),float(v.imag)]
rows=[]
for f in [0.,74.25e6,371.25e6,742.5e6,1.485e9,2.97e9,4e9,5e9,8e9,10e9]:
 windows=[]
 for fraction in [.8,.9,1.]:
  end=lo+fraction*(hi-lo);values={n:ft(v,f,end) for n,v in d.items()};mm={frame:{p['name']:modes(p,values,frame) for p in m['sourceAndReceiverPorts']} for frame in ['raised','post']};incident={}
  for frame in mm:v,cur,z=mm[frame]['source_TX2']['d'];incident[frame]=(v+z*cur)/(2*np.sqrt(z))
  frames={}
  for frame,ports in mm.items():
   frames[frame]={}
   for n,modeset in ports.items():
    frames[frame][n]={}
    for mode,(v,cur,z) in modeset.items():
     aa=(v+z*cur)/(2*np.sqrt(z));bb=(v-z*cur)/(2*np.sqrt(z));frames[frame][n][mode]={'rawIncomingRealImag':ri(aa),'rawOutgoingRealImag':ri(bb),'incomingOverRaisedDrivenA':ri(aa/incident['raised']) if abs(incident['raised'])>1e-30 else None,'outgoingOverRaisedDrivenA':ri(bb/incident['raised']) if abs(incident['raised'])>1e-30 else None,'incomingOverOwnFrameDrivenA':ri(aa/incident[frame]) if abs(incident[frame])>1e-30 else None,'outgoingOverOwnFrameDrivenA':ri(bb/incident[frame]) if abs(incident[frame])>1e-30 else None}
  windows.append({'fraction':fraction,'endSeconds':end,'drivenIncomingByFrame':{k:ri(v) for k,v in incident.items()},'frames':frames,'groundPostNativeWeightedOutwardH_AmpsSeconds':{p['name']:ri(values[p['name']+'_post_ground_it']) for p in m['sourceAndReceiverPorts']}})
 changes=[]
 for left,right in [(0,1),(1,2),(0,2)]:
  for frame in ['raised','post']:
   for n in mm[frame]:
    for mode in ['d','c']:
     u=windows[left]['frames'][frame][n][mode]['outgoingOverRaisedDrivenA'];v=windows[right]['frames'][frame][n][mode]['outgoingOverRaisedDrivenA'];error=abs(complex(*v)-complex(*u)) if u is not None and v is not None else None;changes.append({'fractions':[windows[left]['fraction'],windows[right]['fraction']],'frame':frame,'port':n,'mode':mode,'absoluteComplexOutgoingOverRaisedAChange':error,'observedOnlyNotUnknownFutureTailBound':True})
 rows.append({'frequencyHz':f,'supportedModePriority':f in [0.,74.25e6,371.25e6,742.5e6],'windows':windows,'windowChanges':changes})
for frame in ['raised','post']:
 for wi in range(3):
  peak=max(abs(complex(*row['windows'][wi]['drivenIncomingByFrame'][frame])) for row in rows)
  for row in rows:row['windows'][wi].setdefault('sourceSpectrumRelativeReportedBandPeak',{})[frame]=abs(complex(*row['windows'][wi]['drivenIncomingByFrame'][frame]))/peak if peak else None
# Actual timestamp interpolation is used for time observations, not a second geometric sign.
ts=np.unique(np.r_[lo,hi,*[v[(v[:,0]>lo)&(v[:,0]<hi),0] for v in d.values()]]);values={n:np.interp(ts,v[:,0],v[:,1]) for n,v in d.items()};tails=[]
for frame in ['raised','post']:
 for port in m['sourceAndReceiverPorts']:
  for mode,(v,cur,z) in modes(port,values,frame).items():
   sq=v*v/z;total=np.trapezoid(sq,ts);start=lo+.8*(hi-lo);tt=np.r_[start,ts[(ts>start)&(ts<hi)],hi];peak=max(abs(v));tails.append({'frame':frame,'port':port['name'],'mode':mode,'peakTestVoltage':float(peak),'endAbsOverPeak':float(abs(v[-1])/peak) if peak else None,'last20percentV2OverRProxyFraction':float(np.trapezoid(np.interp(tt,ts,sq),tt)/total) if total else None,'signedWorkProxyJ':float(np.trapezoid(v*cur,ts))})
passive=[]
for port in m['sourceAndReceiverPorts']:
 n=port['name']
 if n=='source_TX2':continue
 for f in [0.,74.25e6,371.25e6,742.5e6,1.485e9,2.97e9,5e9,10e9]:
  Vd,Id,Z=modes(next(p for p in m['sourceAndReceiverPorts'] if p['name']=='source_TX2'),{n:ft(v,f,hi) for n,v in d.items()},'raised')['d'];ain=(Vd+Z*Id)/(2*np.sqrt(Z))
  for leg in ['P','N']:
   vv=ft(d[n+'_'+leg+'_ut'],f,hi);hh=ft(d[n+'_'+leg+'_it'],f,hi);delta=hh-vv/50;passive.append({'port':n,'leg':leg,'frequencyHz':f,'absoluteHminusVover50_AmpsSeconds':float(abs(delta)),'sqrt50MismatchOverRaisedDrivenA':float(np.sqrt(50)*abs(delta)/abs(ain)) if abs(ain)>1e-30 else None,'activeSourceExcluded':True})
for n,h in r['filesSha256'].items():assert sha((a.run/n).read_bytes())==h
result={'scope':'Completed SINGLEloadedTX2raw/reference-observation diagnostic. Notcomplete8physical-portmixed-modematrix, source/receiverpackage/cabledeembedding, characteristicZ100proof or HDMIqualification. No AIRerrorbox transferred.2x50legs define engineeringwave references, notactualchiploads. Allincidentterms retained.','nativeSha256':m['nativeSha256'],'modelDeckSha256':m['deckSha256'],'runDeckSha256':r['runDeckSha256'],'runReceiptSha256':sha((a.run/'run.json').read_bytes()),'drive':'source_TX2','all88HashVerified':True,'actualCommonSupportSeconds':[lo,hi],'voltageAssembly':'nativepostP/Nleg +sumalreadyweightedgroundreferencefiles; nosecondWeight','currentAssembly':'minusnativeweightedH intoDUT onbothfaces; useeachactualtimestamp','sourceFloor':'1e-30isdivisionguardonly, notnoise/accuracycriterion','rows':rows,'modalTimeTails':tails,'passiveRaisedLegChecks':passive,'DCExpectationDiagnostic':'Onlyifsettled: idealPEC8distinctconductors/commonGND/16R50 implydrivenDMforward~1/reflection~0/victimCM~0; doNOTfit/forcefiniteintegral.','sharedGroundHNotForcedLocalKCL':True,'historicalAcceptedEnergyResidualDb':-44.76,'noResidualHDMILossConversion':True,'qualified':False};(a.run/'post-forward-reduction.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'completedRawReduction':True,'actualCommonSupportSeconds':[lo,hi],'noPhysicalQualification':True}))
