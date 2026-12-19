import resource,pathlib,json,time,numpy as np
resource.setrlimit(resource.RLIMIT_AS,(3*2**30,3*2**30))
from configure import *
t=time.monotonic();rows=[]
for R in [25,100,200]:
 tt,v=fdsolve.solve(['Itest 0 n PWL(0 0 50p 0 150p .001)',f'Rload n 0 {R}'],['n'],2000,dt=1,fmax=100e9);expected=.001*R;err=float(np.max(abs(v[-50:,0]-expected)));assert err<expected*1e-3;rows.append({'Rohm':R,'expectedV':expected,'lateErrorV':err,'pass':True})
(BASE/'calibration.json').write_text(json.dumps({'standards':rows,'wallSeconds':time.monotonic()-t,'scope':'Analytical resistor and current-ramp normalization control only, not native-board or field-model calibration.'},indent=2)+'\n');print(rows)
