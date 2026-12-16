#!/usr/bin/env python3
"""Read completed native excitation arrays independently; never invokes an FDTD solver."""
from pathlib import Path
import math,struct,array,json,hashlib
p=Path('/workspace/hdmi-ms-waveform-review');out=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(p/'excitation.cpp')=='d118a0d909f44a5228447011983d16a164417eaf6828befa503aea0f9685e60c'
assert sha(p/'excitation.h')=='50d48ca9e544e845c8c6607c558128553ae2691dfd0f33acc135521ff40fe05a'
cpp=(p/'excitation.cpp').read_text();assert 'm_f_max = f0+fc;'in cpp and 't += 0.5*dT;'in cpp
report=json.loads((p/'native-waveform-audit.json').read_text());freqs=[0.,74.25e6,371.25e6,742.5e6,1.485e9,2.97e9,4e9,5e9,8e9,10e9];rows=[]
def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]
for name in ['old','baseband']:
 m=json.loads((p/(name+'.json')).read_text());dt=m['dtSeconds'];n=m['length'];fc=m['fcHz'];f0=m['f0Hz'];center=9/(2*math.pi*fc)
 assert n==math.ceil(2*center/dt) and m['fmaxHz']==fc+f0==1e10 and m['nyquistSteps']==3956
 v=list(struct.unpack('<'+str(n)+'f',(p/(name+'-V.f32')).read_bytes()));curr=list(struct.unpack('<'+str(n)+'f',(p/(name+'-I.f32')).read_bytes()));assert max(range(n),key=lambda k:abs(v[k]))==m['peakStep']
 check=[]
 for label,values,offset in [('V',v,0),('I',curr,.5)]:
  err=0.;wrongerr=0.
  for k,value in enumerate(values):
   t=(k+offset)*dt;exact=math.cos(2*math.pi*f0*(t-center))*math.exp(-((2*math.pi*fc*t/3)-3)**2)
   err=max(err,abs(value-f32(exact)))
   if label=='I':
    wrong=math.cos(2*math.pi*f0*(k*dt-center))*math.exp(-((2*math.pi*fc*k*dt/3)-3)**2);wrongerr=max(wrongerr,abs(value-f32(wrong)))
  assert err<1e-6
  check.append(dict(array=label,sha256=sha(p/(name+'-'+label+'.f32')),maximumFloat32LawError=err,wrongZeroHalfstepError=wrongerr if label=='I'else None))
 spectral=[]
 for f in freqs:
  # Explicit weighted sums; no import/call of root audit or numpy quadrature.
  real=math.fsum(value*math.cos(2*math.pi*f*k*dt)*(.5 if k in(0,n-1)else 1)for k,value in enumerate(v))*dt
  imag=-math.fsum(value*math.sin(2*math.pi*f*k*dt)*(.5 if k in(0,n-1)else 1)for k,value in enumerate(v))*dt
  spectral.append(dict(frequencyHz=f,integralRealImagSeconds=[real,imag],integralAbsSeconds=math.hypot(real,imag)))
 maximum=max(x['integralAbsSeconds']for x in spectral)
 for x in spectral:x['amplitudeRelativeToReportedPeak']=x['integralAbsSeconds']/maximum
 published=next(r for r in report['rows']if r['name']==name);delta=max(abs(x['integralAbsSeconds']-y['absoluteVoltageWaveformIntegralSeconds'])for x,y in zip(spectral,published['spectralRows']))
 rows.append(dict(name=name,actualMetadata=m,pulseCenterSeconds=center,lastStoredVoltageSampleSeconds=(n-1)*dt,lastStoredCurrentSampleSeconds=(n-.5)*dt,float32ArrayLawChecks=check,spectral=spectral,minReportedBandRelativeSpectrum=min(x['amplitudeRelativeToReportedPeak']for x in spectral),maximumIntegralMagnitudeDifferenceFromRootAuditSeconds=delta))
advance=rows[0]['pulseCenterSeconds']-rows[1]['pulseCenterSeconds'];ratios=[dict(frequencyHz=f,basebandOverOldIntegralAmplitude=rows[1]['spectral'][k]['integralAbsSeconds']/rows[0]['spectral'][k]['integralAbsSeconds'])for k,f in enumerate(freqs)]
result=dict(scope='Independent source-law/nativearray/nativemetadata/quadrature review only. No nativehelper execution, FDTD field solve, PCB/model adoption, port V/I claim, settling or physical qualification.',inputsSha256={x:sha(p/x)for x in ['excitation.cpp','excitation.h','native-waveform.cpp','native-waveform','native-waveform-audit.json','old.json','baseband.json']},nativeLibrarySha256=sha(Path('/workspace/hdmi-ms-em-runtime/root/usr/lib/x86_64-linux-gnu/libopenEMS.so.0.0.35')),cases=rows,centerAdvanceSeconds=advance,centerAdvanceSteps=advance/rows[0]['actualMetadata']['dtSeconds'],hypotheticalCenterHistorySavingsMinutesAtPoint0665SecondsPerStep=advance/rows[0]['actualMetadata']['dtSeconds']*.0665/60,amplitudeRatios=ratios,unchangedFmaxAndNyquist=True,sourceSpectrumIsNotMeasuredDrivenPortSpectrum=True,requiredResponseHorizonNotEstablished=True,boardQualified=False)
(out/'peer.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(centerAdvancePs=advance*1e12,nativeArrayLawMaxError=max(c['maximumFloat32LawError']for r in rows for c in r['float32ArrayLawChecks']),spectrumIntegralMaxDifference=max(r['maximumIntegralMagnitudeDifferenceFromRootAuditSeconds']for r in rows),minimumSpectralRatios=[r['minReportedBandRelativeSpectrum']for r in rows])))
