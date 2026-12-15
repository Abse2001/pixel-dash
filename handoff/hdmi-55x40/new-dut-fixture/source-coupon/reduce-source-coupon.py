import pathlib,numpy as np,json,sys,hashlib
p=pathlib.Path(sys.argv[1]);m=json.load(open(p/'input.json'));r=json.load(open(p/'run.json'));out={'scope':'Actual isolated raised-source AIR100Ω coupon partial bounded run; not full-DUT/receiver deembedding or qualification. XMLload not yet independently native-operator verified. Source H versus V/R alone is NOT a source KCL test.','input':m,'run':r,'traces':{}}
for name,q in r['files'].items():assert hashlib.sha256((p/name).read_bytes()).hexdigest()==q['sha256']
for tag in ['source','load']:
 v=np.loadtxt(p/(tag+'_ut'),comments='%');h=np.loadtxt(p/(tag+'_it'),comments='%');lo=max(v[0,0],h[0,0]);hi=min(v[-1,0],h[-1,0]);sel=(v[:,0]>=lo)&(v[:,0]<=hi);t=v[sel,0];V=v[sel,1];H=np.interp(t,h[:,0],h[:,1]);ref=V/100
 out['traces'][tag]={'nativeTimeSpanSeconds':[float(t[0]),float(t[-1])],'peakAbsV':float(max(abs(V))),'endVOverPeak':float(abs(V[-1])/max(abs(V))),'positiveHVsVOver100RelativeRms':float(np.linalg.norm(H-ref)/np.linalg.norm(ref)),'negativeHVsVOver100RelativeRms':float(np.linalg.norm(-H-ref)/np.linalg.norm(ref)),'nativeHTimeOffsetSeconds':float(h[0,0]-v[0,0])}
print(json.dumps(out,indent=2))
