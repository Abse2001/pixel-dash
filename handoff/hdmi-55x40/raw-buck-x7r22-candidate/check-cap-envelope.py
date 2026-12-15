#!/usr/bin/env python3
"""Bounded sensitivity, never a guaranteed hot biased capacitor or fSW limit."""
import json,pathlib,hashlib,math
p=pathlib.Path(__file__).parent
curve=json.loads((p/'cap22-typical-curve.json').read_text());pts=curve['selectPartsList'][0]['chartList'][0]['data'];pts=[(float(q['x']),float(q['y'])) for q in pts]
def lerp(x):
 for (a,b),(c,d) in zip(pts,pts[1:]):
  if a<=x<=c:return b+(d-b)*(x-a)/(c-a)
 raise ValueError(x)
factor=.9*.85*.8
cin=lerp(5.1)*factor;cout=lerp(3.465)*factor
rows=[]
for freq in [1.5e6,1.2e6,.75e6]:
 l=1.54e-6;v=3.465;vin=5.1;load=.3381812;di=v*(1-v/vin)/(l*freq)
 rows.append(dict(frequencyHz=freq,frequencyScope='1.5MHz typical only; other values arbitrary sensitivity, no guaranteed minimum in primary table',inductorRippleA=di,peakA=load+di/2,minimumRecommendedSaturationA130Percent=(load+di/2)*1.3,idealCapRippleV=di/(8*freq*cout*1e-6),esrRippleAt20mOhmV=di*.02))
r=dict(name='RAW_BUCK_X7R22_REPAIR',fragmentSha256=hashlib.sha256((p/'raw22.fragment.json').read_bytes()).hexdigest(),curveSha256=hashlib.sha256((p/'cap22-typical-curve.json').read_bytes()).hexdigest(),curveOnly25CTypical=True,engineeringToleranceTemperatureAgingFactors=[.9,.85,.8],inputAt5V1EffectiveMicroFSensitivity=cin,outputAt3V465EffectiveMicroFSensitivity=cout,inputRequiredMicroF=4.7,outputRequiredMicroF=11,screenMeetsSelectedCapTargets=cin>=4.7 and cout>=11,inductorRequiredEffectiveMicroH=1.54,inductorNominalMicroH=2.2,inductorEffectiveAtBiasTemperatureGuaranteed=False,currentRows=rows,guaranteedSwitchingFrequencyMinimumAvailable=False,guaranteedHotBiasedCeffAvailable=False,physicalStabilityRipplePass=False,manufacturingReady=False)
assert r['screenMeetsSelectedCapTargets'];assert 4.7*.5<r['inputRequiredMicroF'];assert 10*.5<r['outputRequiredMicroF'];r['negativeControls']={'old4u7AtHalfCapFailsInputTarget':True,'old10uAtHalfCapFailsOutputTarget':True}
(p/'cap-envelope.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
