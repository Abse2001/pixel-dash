from pathlib import Path
import json,gzip,math,re,hashlib,collections
import numpy as np
P=Path(__file__).parent;S=Path('/workspace/hdmi-wholeboard-si');folder=S/'repaired-selected-spice-crosschecks';results=json.load(open(folder/'results.json'));selected=json.load(open(S/'repaired-visual-kernel-index.json'))['selected'];sel={q['id']:q for q in selected};idx={q['id']:q for q in json.load(open(S/'repaired-finalcase-index.json'))['cases']};sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();rows=[]
for r in results:
 id=r['caseId'];f=folder/id;sr=sel[id];assert r['sourceCaseSha256']==sr['resultSha256']==idx[id]['sourceSha256'];raw=gzip.decompress((S/'repair-models'/(id+'.netlist.gz')).read_bytes());assert hashlib.sha256(raw).hexdigest()==idx[id]['netlistSha256'];orig=raw.decode().splitlines();converted=(f/'netlist.txt').read_text().splitlines();c=json.load(open(next(x for x in [S/'expanded-plans'/(id+'.json'),S/'addon-plans'/(id+'.json')]if x.exists())));rate=c['io']['rate']*1e6/2;expected=[];nlines=0;stages=0
 for i,line in enumerate(orig):
  fields=line.split()
  if fields[0]!='XLINE':expected.append(line);continue
  nlines+=1;_,a,b,Lp,Cp,lm,layer,w,carrier=fields;L,C,l,w=map(float,[Lp,Cp,lm,w]);assert carrier=='0';td=l*math.sqrt(L*C);N=max(2,math.ceil(td/2e-12));stages+=N;t=.035e-3 if layer in['top','bottom']else .0152e-3;W=w*1e-3;h={'top':.0994,'bottom':.0994,'inner1':.25,'inner2':.2028,'inner3':.25,'inner4':.0994}[layer]*1e-3;rho=1.72e-8;mu=4e-7*math.pi;rs=math.sqrt(math.pi*rate*mu*rho);skin=math.sqrt(rho/(math.pi*rate*mu));K=1+2/math.pi*math.atan(1.4*(1e-6/skin)**2);R=math.hypot(rho/(W*t),K*rs*((1/W if layer in['top','bottom']else 1/(2*W))+1/(W+6*h)));G=2*math.pi*rate*C*.02;prev=a
  for j in range(N):
   nxt=b if j==N-1 else f'xl{i}_{j}';mid=f'xlr{i}_{j}';expected.extend([f'Rx{i}_{j} {prev} {mid} {R*l/N}',f'Lx{i}_{j} {mid} {nxt} {L*l/N*1e9}n',f'Cx{i}_{j} {nxt} 0 {C*l/N*1e12}p'])
   if G:expected.append(f'Gx{i}_{j} {nxt} 0 {nxt} 0 {G*l/N}')
   prev=nxt
 assert len(expected)==len(converted)
 maxerr=0
 for a,b in zip(expected,converted):
  x,y=a.split(),b.split();assert x[:-1]==y[:-1]
  if x==y:continue
  def num(v):return float(v[:-1])if v[-1]in'np'else float(v)
  e=abs(num(x[-1])-num(y[-1]))/max(abs(num(x[-1])),1e-30);maxerr=max(maxerr,e);assert e<1e-12
 with np.load(f/'comparison.npz',allow_pickle=False)as z,np.load(sr['source'],allow_pickle=False)as k:
  assert set(z.files)=={'tPs','frequencyDomainV','ngspiceV'};t=z['tPs'];v=z['frequencyDomainV'];sp=z['ngspiceV'];assert np.array_equal(t,k['tPs'])and np.array_equal(v,k['differentialOrSingleV']);assert len(t)==int(sr['horizonPs'])and t[0]==0 and t[-1]==sr['horizonPs']-1 and np.isfinite(sp).all();d=sp-v
  actual={'maxAbsoluteStepDifferenceV':float(np.max(abs(d))),'rmsStepDifferenceV':float(np.sqrt(np.mean(d*d))),'lateMeanDifferenceV':float(np.mean(d[-1000:]))}
  for key,val in actual.items():assert abs(val-r[key])<1e-14
 rows.append({'id':id,'nativeConvertedLineSections':nlines,'rlgcLadderStages':stages,'allNonLineComponentsSourcesProbesPreserved':True,'maxIndependentCoefficientRelativeDifference':maxerr,'comparisonArrayMatchesCorrectedFullKernelExactly':True,'savedDifferenceMetricsIndependentlyReproduced':actual,'nativeSpiceNormalCompletionIndependentlyEstablished':False,'filesSha256':{str(q):sha(q)for q in [f/'netlist.txt',f/'comparison.npz',Path(sr['source'])]}})
out={'scope':'Independent4repaired-SPICE conversion/matrixsettings/sourcekernelbinding and savedarray metrics replay ONLY. Nativeexit/log/rawsupportmissing inoldhelper, so nativecompletionnotadmitted; strictownerreplaypending.','cases':rows,'all4ConversionAndSavedMetricsPassed':True,'oldNativeCompletionAdmitted':False,'modelsShareGeometryAndIOAssumptions':True,'differentEngineAlsoDifferentLossApproximation':'RLC2psladder andconstantR/GatdeclaredactivityNyquist comparedwithfrequency-dependenttelegrapher model; notindependent physical validation.','physicalPass':False};(P/'spice-conversion-peer.json').write_text(json.dumps(out,indent=2)+'\n');print(sha(P/'spice-conversion-peer.json'),len(rows))
