"""Independent VTK decoded local coefficients; never launches solver."""
import vtk,numpy as np,json,hashlib
from pathlib import Path
from vtk.util.numpy_support import vtk_to_numpy
p=Path('/workspace/hdmi-ms-common4f-vip699');H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();r=vtk.vtkXMLRectilinearGridReader();r.SetFileName(str(p/'operator_dump.vtr'));r.Update();g=r.GetOutput();X,Y,Z=g.GetDimensions();coords=[vtk_to_numpy(f())*1000 for f in [g.GetXCoordinates,g.GetYCoordinates,g.GetZCoordinates]];vv=vtk_to_numpy(g.GetPointData().GetArray('vv')).reshape(Z,Y,X,3);vi=vtk_to_numpy(g.GetPointData().GetArray('vi')).reshape(Z,Y,X,3);pec=(vv==0)&(vi==0);plan=json.load(open('/workspace/hdmi-vip-independent/operator-probe-plan.json'));rows=[]
for v in plan['probes']:
 xy=np.array(v['XYmm']);rad=v['holeRadiusMm'];checks=[]
 for axis in [0,1]:
  xx=(coords[0][:-1]+coords[0][1:])/2 if axis==0 else coords[0];yy=(coords[1][:-1]+coords[1][1:])/2 if axis==1 else coords[1];iy,ix=np.where((xx[None,:]-xy[0])**2+(yy[:,None]-xy[1])**2<(rad*.99)**2)
  if v['expectedClass']=='both-face-cappedVIP':zs=[int(np.argmin(abs(coords[2]-z)))for z in [.4987,-.4987]];expected=True
  else:zs=np.flatnonzero(abs(coords[2])<=.5162+1e-12).tolist();expected=False
  assert len(ix)>0
  flags=pec[np.array(zs)[:,None],iy[None,:],ix[None,:],axis];assert bool(flags.all())if expected else not bool(flags.any())
  strict=[]
  for j,i in zip(iy,ix):
   a=np.array([coords[0][i],coords[1][j]]);b=a.copy();b[axis]=coords[axis][[i,j][axis]+1]
   if max(np.linalg.norm(a-xy),np.linalg.norm(b-xy))<rad*.99:strict.append((int(i),int(j)))
  checks.append({'axis':axis,'strictInteriorMidpointSamples':int(flags.size),'PECsamples':int(flags.sum()),'bothEndpointsStrictInteriorXYedgeCount':len(strict),'bothEndpointsSubsetStatus':'sampled'if strict else'UNSAMPLEABLE-not-a-pass','sampledZmm':[float(coords[2][z])for z in zs],'firstYeeIndexXY':[int(ix[0]),int(iy[0])],'firstMidpointMm':[float(xx[ix[0]]),float(yy[iy[0]])]})
 rows.append({'viaId':v['viaId'],'class':v['expectedClass'],'checks':checks})
pr=json.loads((p/'preprocess.json').read_text());bindings=[]
for n,h in pr['filesSha256'].items():assert H(p/n)==h;bindings.append(n)
assert pr['deckSha256']==plan['deckSha256']and pr['nativeSha256']==plan['nativeSha256']and H(p/'process.contract.json')==plan['contractSha256'];assert pr['guardStop']is None and not pr['marchingRan']and pr['dutPreprocessCompletedWithinBudget']and pr['exitCode']==1
rt=Path('/workspace/hdmi-ms-em-runtime/root/usr');paths={'solverSha256':rt/'bin/openEMS','originalCSXCADSha256':rt/'lib/x86_64-linux-gnu/libCSXCAD.so.0','aabbShimSha256':Path('/workspace/hdmi-ms-aabb-runtime/libcsxcad_aabb_cull.so'),'launcherSha256':Path('/workspace/hdmi-ms-dut-fixture/preprocess-vip-scenario.py'),'deckRecipeLoaderSha256':Path('/workspace/hdmi-ms-dut-fixture/deck_recipe.py')}
for n,f in paths.items():assert H(f)==pr[n],(n,H(f),pr[n])
report={'passed':True,'scope':'IndependentVTK coefficient/localcap-openreadback only; no marching or factory claim.','operatorSha256':H(p/'operator_dump.vtr'),'vtkVersion':vtk.vtkVersion.GetVTKVersion(),'runtimeInputsRehashed':{k:H(f)for k,f in paths.items()},'preprocessFilesRehashed':bindings,'criticalProbes':rows,'all14VIPBothFaceMidpointSamplesPEC':True,'bothOpenAllZCoreMidpointSamplesNonPEC':True,'strictEntireEdgeSubsetMayBeUnsampleable':True,'factoryAcceptance':False,'nativeOrSoftwareChanged':False};Path('/workspace/hdmi-vip-independent/operator-review.json').write_text(json.dumps(report,indent=2)+'\n');print('PASS independentVTK14VIP/2open, strictentireedgegapsretained')
