import resource,os,pathlib,json,numpy as np,time
resource.setrlimit(resource.RLIMIT_AS,(3*2**30,3*2**30))
from configure import *
rt=BASE/'ngspice-runtime/root/usr';os.environ['PATH']=str(rt/'bin')+':'+os.environ['PATH'];os.environ['SPICE_SCRIPTS']=str(rt/'share/ngspice/scripts');os.environ['TMPDIR']=str(BASE/'spice-tmp');pathlib.Path(os.environ['TMPDIR']).mkdir(exist_ok=True);import tempfile;tempfile.tempdir=os.environ['TMPDIR']
start=time.monotonic();t,v=engine.ngspice(['Itest 0 n PWL(0 0 50p 0 150p .001)','Rload n 0 100'],['n'],2000);err=float(np.max(abs(v[-50:,0]-.1)));assert err<1e-5
cu=json.loads((BASE/'inputs4f/copper.json').read_text());pads=json.loads((BASE/'inputs4f/pads.json').read_text())['pads'];rows=[];engine.SOLVER='spice';orig=engine.ngspice
for lane in ['TX0','TX1','TX2','CLK']:
 io=json.loads((BASE/'results'/(lane+'-weak_heavy')/'input.json').read_text())['IO_SCENARIO_NOT_MS7210_GUARANTEE'];folder=BASE/'spice-results'/lane;folder.mkdir(parents=True,exist_ok=False)
 def cap(lines,probes,stop):
  (folder/'netlist.txt').write_text('\n'.join(lines)+'\n');tt,vv=orig(lines,probes,stop);np.savez_compressed(folder/'waveforms.npz',t_ps=tt,leg_V=vv);return tt,vv
 engine.ngspice=cap;rate=148.5 if lane=='CLK' else 742.5;r=engine.run_link(cu,pads,[(f'HDMI0_{lane}_P','U_HDMI','J2'),(f'HDMI0_{lane}_N','U_HDMI','J2')],io,rate,dict(h=.4,w_ui=.7,jitter_ui=.1,shape='diamond'));r['stockReferenceComparisonNotCompliance']=r.pop('pass_');rows.append({'lane':lane,'corner':'weak_heavy','metrics':r});(folder/'result.json').write_text(json.dumps(rows[-1],indent=2)+'\n')
(BASE/'spice-crosscheck.json').write_text(json.dumps({'standard100OhmLateErrorV':err,'rows':rows,'wallSeconds':time.monotonic()-start,'scope':'Independentngspice3D-nodalcircuitengine,RLC2psladderlossatNyquist; sharedgeometry/2Dline model. Comparewaveforms/phasecorrectedPDA separately; notindependentphysicalmodelorHDMIcompliance.'},indent=2)+'\n');print('SPICEcontrols and4worst-loadcasescomplete')
