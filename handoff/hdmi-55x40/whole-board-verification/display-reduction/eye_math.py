"""Shared finite-window LTI presentation reducer; no channel solver or receiver verdict."""
import math
import numpy as np

def interp_setup(t,s,final=None):
 t=np.asarray(t,dtype=float);s=np.asarray(s,dtype=float);assert np.isfinite(t).all() and np.isfinite(s).all() and np.all(np.diff(t)>0)
 baseline=float(s[0]);ss=s-baseline;fin=float(final-baseline) if final is not None else float(np.mean(ss[-max(3,len(ss)//10):]));assert fin>0
 cross=np.flatnonzero(ss>=.5*fin);assert len(cross)
 # Interpolate the actual half crossing; do not sample it at the coarse index.
 j=int(cross[0]);tc=float(t[j]) if j==0 else float(t[j-1]+(.5*fin-ss[j-1])/(ss[j]-ss[j-1])*(t[j]-t[j-1]))
 def S(q):return np.interp(q,t,ss,left=0.,right=fin)
 return S,fin,tc
def reduce(t,s,ui,final=None,display=False,clock=False):
 S,fin,cross=interp_setup(t,s,final);nph=1001;x=np.linspace(-.5,.5,nph,endpoint=False);phase=cross+(.5+x)*ui;K=np.arange(-3,max(3,int(math.ceil((t[-1]-cross)/ui))+3));q=phase[:,None]+K[None,:]*ui;vals=S(q)-S(q-ui);iz=list(K).index(0);main=vals[:,iz];others=vals.copy();others[:,iz]=0
 high=main+np.minimum(others,0).sum(1)-fin/2;low=np.maximum(others,0).sum(1)-fin/2;op=high-low;w=max(1,int(math.ceil(.05*nph)));height=max(np.min(op[i:i+w]) for i in range(nph-w+1));width=float(np.count_nonzero(op>0)/nph)
 metrics={'height_mV':float(height*1000),'width_UI':width,'estimatedFromInterpolatedFiniteKernel':True,'receiverMaskPassComputed':False,'tailExtensionAssumed':True,'sourceKernelFinalV':fin}
 if not display:return metrics
 state=127;bits=[0]*24
 for _ in range(127):
  bits.append(state&1);state=((state<<1)&127)|(((state>>6)^(state>>5))&1)
 if clock:bits=[0]*24+[k%2 for k in range(127)]
 delta=np.diff(np.r_[0,bits]);positions=np.flatnonzero(delta);changes=delta[positions];xx=np.linspace(-1,1,201);traffic=[]
 for k in range(40,72,4):
  sample=cross+(k+.5+xx)*ui;v=(S(sample[:,None]-positions[None,:]*ui)*changes).sum(1)-fin/2;assert np.isfinite(v).all();traffic.append(np.round(v*1000,3).tolist())
 ex=np.linspace(-.5,.5,201);envH=np.interp(ex,x,high);envL=np.interp(ex,x,low)
 eye={'xUI':np.round(xx,4).tolist(),'prbs_mV':traffic,'envelopeXUI':np.round(ex,4).tolist(),'high_mV':np.round(envH*1000,3).tolist(),'low_mV':np.round(envL*1000,3).tolist(),'pattern':'Alternating clock stress' if clock else 'PRBS-7 stress (LTI estimate)','method':'Linear interpolation of601storedfull-windowstep samples; constanttailbeyondadmittedhorizon; no newchannelrun/no vendorreceiver mask. Numericopening isestimated,notphysicalmargin.','derivation':'Full-window approximate LTI superposition/PDA; baselinefirstsample removed, halfcrossinginterpolated,1001phasecells, best5%opening window.','windowPs':[float(t[0]),float(t[-1])],'sampleSpacingRangePs':[float(np.min(np.diff(t))),float(np.max(np.diff(t)))],'limits':['Observedlate-ripple proxy isnot a proof that allremainingtails arezero.','No nonlinear driver/clamp, externalreceiver/cable, SSO, jitterdistribution, dynamicODT or setup/holdqualification.','No crosstalkpenalty added for thesenewchannelplots; retainedHDMIhasitsownseparatescope.','Bluepatterns aredisplay/reductionderivativesofstoredsteps, notmeasuredtraffic.'],'sourceBasis':'601-sample admitted linear step kernel'}
 return metrics,eye

