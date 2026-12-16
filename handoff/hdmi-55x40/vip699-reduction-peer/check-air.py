#!/usr/bin/env python3
from pathlib import Path
import json,hashlib,math
from importlib.util import spec_from_file_location,module_from_spec
h=Path(__file__).resolve().parent;s=spec_from_file_location('peer',h/'read-independent.py');q=module_from_spec(s);s.loader.exec_module(q)
rows=[]
for resistance in [25,100,400,200]:
 b=Path('/workspace/hdmi-ms-grounded-air'+str(resistance)+'-diff');r=json.loads((b/'march-run.json').read_text());assert r['exit']==0 and r['guardStop']is None
 for n,d in r['files'].items():assert q.digest(b/n)==d
 d={side:{k:q.load(b/(side+'_'+k))for k in ['P_ut','N_ut','P_it','N_it']}for side in ['source','load']}
 lo=max(v[0,0]for x in d.values()for v in x.values());hi=min(v[-1,0]for x in d.values()for v in x.values());out=[]
 for f in q.FREQS:
  wave={n:q.modes(x,lo,hi,f)for n,x in d.items()};v,i,z=wave['source']['d'];a,bb=q.wave(v,i,z);lv,li,_=wave['load']['d'];gamma=bb/a
  # Passive load contour H positiveOUT; li=-H, hence li+lv/R≈0.
  err=abs(li+lv/resistance)/abs(lv/resistance)if abs(lv)>0 else None
  out.append(dict(frequencyHz=f,sourceRawGamma=[gamma.real,gamma.imag],knownResistorGamma=(resistance-100)/(resistance+100),rawGammaDeviationNotDeembedded=abs(gamma-(resistance-100)/(resistance+100)),passiveLoadRelativeComplexCurrentError=err,sourceIncidentIntegralAbs=abs(a)))
 rows.append(dict(loadOhm=resistance,runSha256=q.digest(b/'march-run.json'),supportSeconds=[lo,hi],nativeHminusUFirstTimestampSeconds=float(d['load']['P_it'][0,0]-d['load']['P_ut'][0,0]),rows=out))
# Independent closed-form three-standard inversion; 200ohm stays a holdout.
holdout=[]
for k,f in enumerate(q.FREQS):
 mm={x['loadOhm']:complex(*x['rows'][k]['sourceRawGamma'])for x in rows};a=mm[100];g=.6
 c=(mm[400]+mm[25]-2*a)/(g*(mm[25]-mm[400]));b=(mm[400]-a)/g+c*mm[400]
 held=(a-mm[200])/(mm[200]*c-b);holdout.append(dict(frequencyHz=f,holdout200Gamma=[held.real,held.imag],absoluteComplexGammaError=abs(held-1/3)))
# Same actual2x50legs in commonmode must normalize to25ohm, not100ohm.
b=Path('/workspace/hdmi-ms-grounded-air100-common');rr=json.loads((b/'march-run.json').read_text());assert rr['exit']==0 and rr['guardStop']is None
for n,dig in rr['files'].items():assert q.digest(b/n)==dig
x={k:q.load(b/('load_'+k))for k in ['P_ut','N_ut','P_it','N_it']};lo=max(v[0,0]for v in x.values());hi=min(v[-1,0]for v in x.values());vv,ii,zz=q.modes(x,lo,hi,74.25e6)['c'];aa,bb=q.wave(vv,ii,zz)
# Atload outgoingintoDUT wave=negative expectedpassive; incoming≈0.
cmLoadIncomingOverOutgoing=abs(aa/bb);wrongZIncomingOverOutgoing=abs(q.wave(vv,ii,100.)[0]/q.wave(vv,ii,100.)[1]);assert wrongZIncomingOverOutgoing>.5 and cmLoadIncomingOverOutgoing<.01
wrongCurrentRelativeError=abs(-ii+vv/25)/abs(vv/25);assert wrongCurrentRelativeError>1.9
# Exact algebra controls of modal powers and standard wave normalization, independent of solver.
controls=[]
for vp,vn,ip,inn in [(3+2j,1-4j,.01+.02j,-.03j),(1.,-1.,.02,-.02)]:
 d=(vp-vn,(ip-inn)/2,100.);c=((vp+vn)/2,ip+inn,25.)
 pd=abs(q.wave(*d)[0])**2-abs(q.wave(*d)[1])**2;pc=abs(q.wave(*c)[0])**2-abs(q.wave(*c)[1])**2
 manual=(vp*complex(ip).conjugate()+vn*complex(inn).conjugate()).real
 assert abs(pd+pc-manual)<1e-14;controls.append(dict(modalPower=pd+pc,sumLegPower=manual))
result=dict(scope='Completed grounded AIR raw data independent native-time quadrature and modal-sign controls. Known physical R applies atload, not ideal same-plane source reflection atallfrequencies. No AIRerrorbox transferred toDUT; no hardware/compliancepass.',cases=rows,closedForm200Holdout=holdout,commonMode25OhmLoadIncomingOverOutgoing=cmLoadIncomingOverOutgoing,wrong100OhmCommonModeNegative=wrongZIncomingOverOutgoing,wrongCurrentSignNegativeRelativeError=wrongCurrentRelativeError,modalPowerIdentityControls=controls,independentReaderSha256=q.digest(h/'read-independent.py'),boardQualified=False)
(h/'air-independent.json').write_text(json.dumps(result,indent=2)+'\n');print([(x['loadOhm'],x['rows'][1]['sourceRawGamma'],x['rows'][1]['passiveLoadRelativeComplexCurrentError'])for x in rows])
