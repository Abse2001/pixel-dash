#!/usr/bin/env python3
"""Parse actual Gerber rounded macros and paste regions independently of native helper."""
import pathlib,json,hashlib,argparse,math
from gerbonara.rs274x import GerberFile
from gerbonara.utils import MM
from gerber_geometry import polygon,IMPLEMENTATION_SHA256 as CAM_GEOMETRY_SHA256
from shapely.geometry import Point,Polygon,box
from shapely.affinity import rotate
from shapely.ops import unary_union
p=argparse.ArgumentParser();p.add_argument('input',type=pathlib.Path);p.add_argument('cam',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();c=json.loads(a.input.read_bytes());pads=[q for q in c if q['type']=='pcb_smtpad'];errors=[];layers=[];maxerr=0.;maxbounds=0.
for prefix,side in [('F','top'),('B','bottom')]:
 for name in ['Cu','Mask','Paste']:
  path=a.cam/(prefix+'_'+name+'.gbr');g=GerberFile.open(path);want=[q for q in pads if q['layer']==side];assert g.unit==MM
  if len(g.objects)!=len(want):errors.append(path.name+' count')
  seen=set()
  for o in g.objects:
   geom=polygon(o);bx=geom.bounds;cx,cy=(bx[0]+bx[2])/2,(bx[1]+bx[3])/2;nearest=min(want,key=lambda z:math.hypot(z['x']-cx,z['y']-cy));shift=math.hypot(nearest['x']-cx,nearest['y']-cy)
   ident=nearest['pcb_smtpad_id']
   if ident in seen:errors.append(path.name+' duplicate pad registration')
   seen.add(ident)
   margin=.025 if name=='Mask' else 0;w,h,r=1.4+2*margin,.45+2*margin,.05+margin;area=w*h-(4-math.pi)*r*r;err=abs(geom.area-area);bound=max(abs(bx[2]-bx[0]-w),abs(bx[3]-bx[1]-h),shift);maxerr=max(maxerr,err);maxbounds=max(maxbounds,bound)
   target=box(nearest['x']-w/2+r,nearest['y']-h/2+r,nearest['x']+w/2-r,nearest['y']+h/2-r).buffer(r,quad_segs=256)
   if geom.symmetric_difference(target).area>(2e-5 if name=='Paste' else 2e-7):errors.append(path.name+' rounded shape mismatch')
   if err>(2e-5 if name=='Paste' else 2e-7) or bound>2e-6:errors.append(path.name+' rounded bounds/area/registration')
   if name=='Cu' and (type(o.aperture).__name__!='ApertureMacroInstance' or not math.isclose(o.aperture.parameters[0],.05,abs_tol=1e-12)):errors.append('Cu must carry actual .05 rounded macro')
   if name=='Mask' and (type(o.aperture).__name__!='ApertureMacroInstance' or not math.isclose(o.aperture.parameters[0],.075,abs_tol=1e-12)):errors.append('Mask must carry actual .075 rounded macro')
   if name=='Paste' and type(o).__name__!='Region':errors.append('Paste must be rounded region')
  if seen!={q['pcb_smtpad_id'] for q in want}:errors.append(path.name+' incomplete pad registration')
  layers.append(dict(file=path.name,objects=len(g.objects),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
out=dict(scope=__doc__,inputSha256=hashlib.sha256(a.input.read_bytes()).hexdigest(),checkerSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),camGeometryHelperSha256=CAM_GEOMETRY_SHA256,passed=not errors,errors=errors,maxAreaErrorMm2=maxerr,maxBoundsOrRegistrationErrorMm=maxbounds,layers=layers,nominalRoundedGeometryOnly=True,fullBoardCamPassed=False,stencilSolderAndThermalQualified=False,manufacturingHold=True);a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'passed':not errors,'maxAreaErrorMm2':maxerr,'errors':errors[:4]}));raise SystemExit(bool(errors))
