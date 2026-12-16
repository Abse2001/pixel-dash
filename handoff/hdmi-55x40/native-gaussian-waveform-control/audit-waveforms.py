"""Read actual unmodified native excitation arrays; waveform evidence, not channel qualification."""
from pathlib import Path
import argparse,hashlib,json,math,numpy as np
p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--native-library',type=Path,required=True);a=p.parse_args();P=a.directory;sha=lambda b:hashlib.sha256(b).hexdigest();rows=[]
frequencies=[0.,74.25e6,371.25e6,742.5e6,1.485e9,2.97e9,4e9,5e9,8e9,10e9]
for name in ['old','baseband']:
 m=json.loads((P/(name+'.json')).read_bytes());v=np.fromfile(P/(name+'-V.f32'),dtype='<f4');i=np.fromfile(P/(name+'-I.f32'),dtype='<f4');dt=m['dtSeconds'];t=np.arange(len(v),dtype=np.float64)*dt;center=9/(2*math.pi*m['fcHz'])
 assert len(v)==len(i)==m['length'] and np.isfinite(v).all() and np.isfinite(i).all()
 checks=[]
 for label,actual,tt in [('voltageExcitation',v,t),('currentExcitation',i,t+.5*dt)]:
  expected=(np.cos(2*math.pi*m['f0Hz']*(tt-center))*np.exp(-(2*math.pi*m['fcHz']*tt/3-3)**2)).astype(np.float32)
  maximum=float(np.max(abs(actual-expected)));assert np.array_equal(actual,expected)
  checks.append({'array':label,'maxAbsoluteNativeVsPinnedFormulaError':maximum,'sha256':sha(actual.tobytes())})
 amps=[abs(np.trapezoid(v*np.exp(-2j*np.pi*f*t),t))for f in frequencies];peak=max(amps)
 spectral=[{'frequencyHz':f,'absoluteVoltageWaveformIntegralSeconds':float(a),'amplitudeOverMaximumReportedBand':float(a/peak)}for f,a in zip(frequencies,amps)]
 rows.append({'name':name,'nativeMetadata':m,'pulseCenterSeconds':center,'fullNativeSignalDurationSeconds':len(v)*dt,'arrayChecks':checks,'spectralRows':spectral,'minimumAmplitudeOverMaximumReportedBand':float(min(amps)/peak),'waveformV2IntegralSeconds':float(np.trapezoid(v.astype(float)**2,t)),'lastNativeSampleAbsolute':float(abs(v[-1]))})
assert [r['nativeMetadata']['length']for r in rows]==[45337,22669]
assert rows[0]['nativeMetadata']['fmaxHz']==rows[1]['nativeMetadata']['fmaxHz']==1e10
assert rows[0]['nativeMetadata']['nyquistSteps']==rows[1]['nativeMetadata']['nyquistSteps']==3956
advance=rows[0]['pulseCenterSeconds']-rows[1]['pulseCenterSeconds']
out={'scope':'Actual installed native Excitation class only, no FDTD field solve, PCB/fixture change, calibration transfer, port-voltage/current claim or settling/compliance result. Native voltage/current excitation arrays are not measured port V/I.','sourceTarSha256':'72dced308943e121c4a9e111656f28871049d98260ceddc6ffd1bebecd8ec885','exactSourceCppSha256':'d118a0d909f44a5228447011983d16a164417eaf6828befa503aea0f9685e60c','exactSourceHeaderSha256':'50d48ca9e544e845c8c6607c558128553ae2691dfd0f33acc135521ff40fe05a','nativeLibrarySha256':sha(a.native_library.read_bytes()),'helperSha256':sha((P/'native-waveform.cpp').read_bytes()),'nativeHelperBinarySha256':sha((P/'native-waveform').read_bytes()),'rows':rows,'candidatePulseCenterAdvanceSeconds':advance,'candidateCenterAdvanceSteps':advance/rows[0]['nativeMetadata']['dtSeconds'],'equivalentCenterHistoryOnlyWallSavingsAtPoint0665SecondsPerStep':advance/rows[0]['nativeMetadata']['dtSeconds']*.0665,'interpretation':'Both builtin Gaussian cases retain solver fmax10GHz and Nyquist3956; baseband halves pulse length and advances center by143ps. This modest center advance does not establish shorter required response horizon or settled victim/common modes. Source spectra need native AIR checks before any board interpretation. No loss tuning or geometry change.','physicalTested':False,'boardQualified':False,'passed':True}
(P/'native-waveform-audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'passed':True,'lengths':[r['nativeMetadata']['length']for r in rows],'nyquist':3956,'centerAdvancePs':advance*1e12,'roughCenterHistoryOnlySavingsMinutes':out['equivalentCenterHistoryOnlyWallSavingsAtPoint0665SecondsPerStep']/60,'spectralMinimumOverBandPeak':[r['minimumAmplitudeOverMaximumReportedBand']for r in rows]},indent=2))
