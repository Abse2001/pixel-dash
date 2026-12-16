"""Extract actual reducer functions; no main execution, solver or full capture claim."""
import ast,argparse,pathlib,hashlib,json,numpy as np
p=argparse.ArgumentParser();p.add_argument('reducer',type=pathlib.Path);p.add_argument('air',type=pathlib.Path);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();raw=a.reducer.read_bytes();tree=ast.parse(raw);funcs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['ft','modes']];assert len(funcs)==2
space={'np':np};exec(compile(ast.Module(body=funcs,type_ignores=[]),str(a.reducer),'exec'),space);ft=space['ft'];modes=space['modes'];D={n:np.loadtxt(a.air/n,comments='%') for n in ['source_P_ut','source_N_ut','source_P_it','source_N_it','post_P_ut','post_N_ut','post_P_top_it','post_N_top_it','post_P_bottom_it','post_N_bottom_it']};lo=max(v[0,0] for v in D.values());hi=min(v[-1,0] for v in D.values());space['lo']=lo
# Independent explicitly summed trapezoids, with each trace's own native time axis.
def manual(v,f,end):
 t=np.r_[lo,v[(v[:,0]>lo)&(v[:,0]<end),0],end];y=np.interp(t,v[:,0],v[:,1])*(np.cos(2*np.pi*f*t)-1j*np.sin(2*np.pi*f*t));return sum((t[k+1]-t[k])*(y[k+1]+y[k])/2 for k in range(len(t)-1))
errs=[];offset=[];path=[]
port={'name':'source','postPlaneObservation':{'addedGroundReferenceSegments':['g0','g1']}}
for f in [0.,74.25e6,371.25e6,742.5e6,5e9,10e9]:
 for fraction in [.8,.9,1.]:
  end=lo+fraction*(hi-lo)
  for n,v in D.items():
   z=ft(v,f,end);q=manual(v,f,end);errs.append(abs(z-q))
  vp,vn,hp,hn=[ft(D[n],f,end) for n in ['post_P_ut','post_N_ut','post_P_top_it','post_N_top_it']]
  # Deliberate signed path decomposition of actual AIR voltages. This tests
  # algebra only; these two constructed references are NOT physical AIR probes.
  g0=.2*vp;g1=-.1*vn
  values={'source_post_P_ut':vp-g0-g1,'source_post_N_ut':vn-g0-g1,'source_post_P_it':hp,'source_post_N_it':hn,'g0':g0,'g1':g1}
  actual=modes(port,values,'post');expected={'d':(vp-vn,(-hp+hn)/2,100.),'c':((vp+vn)/2,-hp-hn,25.)}
  for mode in ['d','c']:
   assert np.allclose(actual[mode][:2],expected[mode][:2],rtol=1e-13,atol=1e-28) and actual[mode][2]==expected[mode][2]
  bad={**values,'g0':0,'g1':0};badcm=modes(port,bad,'post')['c'][0];path.append(abs(badcm-expected['c'][0]))
  # Preserve sample amplitudes but incorrectly align H times to V times.
  h=D['source_P_it'];v=D['source_P_ut'];assert len(h)==len(v);wrong=h.copy();wrong[:,0]=v[:,0];offset.append(abs(ft(wrong,f,end)-ft(h,f,end)))
# Native AIR opposite Weight records already include their sign.
assert all(np.array_equal(D['post_'+leg+'_top_it'][:,0],D['post_'+leg+'_bottom_it'][:,0]) and np.array_equal(D['post_'+leg+'_top_it'][:,1],-D['post_'+leg+'_bottom_it'][:,1]) for leg in ['P','N'])
assert max(path)>1e-15 and max(offset)>1e-20
assert max(errs)<1e-23
out={'scope':'Static functions plus completed native AIR trace arithmetic. Constructed signed path decomposition is algebraic sensitivity, not real ground voltage or DUT qualification. No EM/main reduction/fullcapture execution.','reducerSha256':hashlib.sha256(raw).hexdigest(),'extractedFunctions':[n.name for n in funcs],'airTraceSha256':{n:hashlib.sha256((a.air/n).read_bytes()).hexdigest() for n in D},'commonSupportSeconds':[lo,hi],'nativeTimestampManualQuadratureMaxAbsoluteError':max(errs),'missingSignedReferenceNegativeMaxComplexError':max(path),'wrongHtimestampNegativeMaxComplexIntegralError':max(offset),'actualNativeOppositeWeightPairExact':True,'cases':18,'allAlgebraAndNativeTimeControlsPass':True,'qualified':False};a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
