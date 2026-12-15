#!/usr/bin/env python3
"""Small-signal linear PDN scenarios; assumed loads/components, not silicon evidence."""
import math,json,pathlib,hashlib
p=pathlib.Path(__file__).parent
profiles=[dict(name='LC10uH_C5uF',L=12e-6,C=5e-6,R=.05,ESR=.02),dict(name='LC10uH_RC47uF_damper',L=12e-6,C=5e-6,R=.05,ESR=.02,Rd=1.0,Cd=47e-6),dict(name='LC10uH_RC220uF_damper',L=12e-6,C=5e-6,R=.05,ESR=.02,Rd=.33,Cd=220e-6),dict(name='LOW_L100nH_C20uF_scenario',L=100e-9,C=20e-6,R=.05,ESR=.02),dict(name='QUIET_LDO_STAR20nH_C20uF_scenario',L=20e-9,C=20e-6,R=.02,ESR=.02)]
def run(q,initial,final,ramp,refine=1):
 L,C,R,E=q['L'],q['C'],q['R'],q['ESR'];rd=q.get('Rd');cd=q.get('Cd');tau=math.sqrt(L*C);baseDt=tau/80/refine;stop=max(15*math.sqrt(L*(C+(cd or 0))),4*ramp,8*L/R if R else 15*tau);n=0;t=0
 state=(initial,-initial*R,-initial*R);minimum=maximum=-initial*R;peakI=initial
 def load(t):return initial+(final-initial)*min(1,max(0,t/ramp))
 def vv(s,t):
  il,vc,vd=s;ii=load(t)
  return (vc+E*(il-ii+(vd/rd if rd else 0)))/(1+(E/rd if rd else 0))
 def fn(s,t):
  il,vc,vd=s;v=vv(s,t);idamp=(v-vd)/rd if rd else 0
  return ((-R*il-v)/L,(il-load(t)-idamp)/C,idamp/cd if cd else 0)
 while t<stop:
  dt=min(baseDt,ramp/20/refine if t<ramp else baseDt,stop-t);n+=1;a=fn(state,t);b=fn(tuple(x+dt*y/2 for x,y in zip(state,a)),t+dt/2);c=fn(tuple(x+dt*y/2 for x,y in zip(state,b)),t+dt/2);d=fn(tuple(x+dt*y for x,y in zip(state,c)),t+dt);state=tuple(x+dt*(aa+2*bb+2*cc+dd)/6 for x,aa,bb,cc,dd in zip(state,a,b,c,d));v=vv(state,t+dt);minimum=min(minimum,v);maximum=max(maximum,v);peakI=max(peakI,abs(state[0]));t+=dt
 return dict(minRelativeToIdealSourceV=minimum,maxRelativeToIdealSourceV=maximum,peakInductorA=peakI,steps=n,maximumDtS=baseDt,stopS=stop,initialA=initial,finalA=final,rampS=ramp)
rows=[]
for q in profiles:
 for ramp in [10e-9,1e-6,100e-6,1e-3]:
  for start,end in [(.23,0),(0,.23)]:
   x=run(q,start,end,ramp);x.update(profile=q['name'],additionalLowCornerAllocatedDistributionDropV=max(0,.019-.23*q['R']),receiverLowCornerV=1.793549-max(0,.019-.23*q['R'])+x['minRelativeToIdealSourceV'],receiverHighCornerV=1.876556+x['maxRelativeToIdealSourceV'],meetsPreserved1V71to1V89Scenario=1.793549-max(0,.019-.23*q['R'])+x['minRelativeToIdealSourceV']>=1.71 and 1.876556+x['maxRelativeToIdealSourceV']<=1.89);rows.append(x)
extra=[]
for q in profiles:
 x=run(q,.270,0,1e-6);x.update(profile=q['name'],scope='DVDDall270mAreleaseconservativeincludes40mAAVCVCCB;notadditivetoother230mAbranches');extra.append(x)
three=run(profiles[0],.005,0,1e-6)
# Numerical refinement and textbook lossless negative-control sanity, not physical validation.
a=run(profiles[0],.23,0,1e-6);b=run(profiles[0],.23,0,1e-6,2);assert abs(a['maxRelativeToIdealSourceV']-b['maxRelativeToIdealSourceV'])<1e-5
lossless=dict(name='lossless',L=12e-6,C=5e-6,R=0,ESR=0);s=run(lossless,.23,0,1e-8);closed=.23*math.sqrt(12e-6/5e-6);assert abs(s['maxRelativeToIdealSourceV']-closed)<.001*closed
# Small-signal release is linear, derive max step allowed by high-side headroom only.
limits=[]
for q in profiles:
 x=run(q,.23,0,1e-6);gain=x['maxRelativeToIdealSourceV']/.23;limits.append(dict(profile=q['name'],assumed1usReleaseMaximumAFor13m444HighMargin=.013444/gain if gain>0 else None,onlyOneConstraintNotLoadQualification=True))
r=dict(kind='LINEAR_ASSUMED_PDN_TRANSIENT_SCREEN_NOT_NATIVE_OR_PHYSICAL_PASS',scriptSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),profiles=profiles,rows=rows,supplementalDvdd270mARelease=extra,threeV3FiveMilliAmpRelease=three,loadStepLimits=limits,losslessClosedFormV=closed,losslessNumericV=s['maxRelativeToIdealSourceV'],refinementDifferenceV=abs(a['maxRelativeToIdealSourceV']-b['maxRelativeToIdealSourceV']),negativeControls={'losslessFullStepExceeds13m444Margin':closed>.013444,'10uHFull1usReleaseFailsHighScreen':not next(x for x in rows if x['profile']=='LC10uH_C5uF' and x['rampS']==1e-6 and x['initialA']==.23)['meetsPreserved1V71to1V89Scenario']},actualRailCurrentWaveformsAvailable=False,guaranteedRegulatorTransientIncluded=False,noiseSpectrumCompliance=False,nativeGeometryBound=False,manufacturingReady=False)
(p/'results.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'rows':len(rows),'losslessV':closed,'releaseLimits':limits,'refinementDifferenceV':r['refinementDifferenceV']},indent=2))
