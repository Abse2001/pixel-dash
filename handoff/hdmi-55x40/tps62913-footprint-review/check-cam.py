#!/usr/bin/env python3
"""Independent Gerbonara check against manufacturer p39 dimensions, not native pad boxes."""
import argparse,json,hashlib,math
from pathlib import Path
from gerbonara.rs274x import GerberFile
from gerbonara.utils import MM
from shapely.geometry import box
from gerber_geometry import polygon,IMPLEMENTATION_SHA256
p=argparse.ArgumentParser();p.add_argument('cam',type=Path);p.add_argument('output',type=Path);a=p.parse_args();errors=[];layers=[];maximum=0.
# P39 frame. R180 gives Figure5-1 TOP; BOTTOM mirrors TOP X before rotation.
frame={1:(-.875,.25,.65,.2),2:(-.7,-.25,1.,.2),3:(-.875,-.75,.65,.2),4:(.7,-.75,1.,.2),5:(.875,-.25,.65,.2),6:(.7,.25,1.,.2),7:(.75,.925,.25,.55),8:(.25,.925,.25,.55),9:(-.25,.925,.25,.55),10:(-.75,.925,.25,.55)}
for prefix,side,cx in [('F','top',-4.),('B','bottom',4.)]:
 for suffix in ['Cu','Mask','Paste']:
  path=a.cam/(prefix+'_'+suffix+'.gbr');g=GerberFile.open(path);assert g.unit==MM;seen=set();witnesses=[]
  if len(g.objects)!=10:errors.append(path.name+' must have exactly ten lands/apertures; no extra EP')
  for o in g.objects:
   geom=polygon(o);bounds=geom.bounds;ox,oy=(bounds[0]+bounds[2])/2,(bounds[1]+bounds[3])/2;distance=[]
   for pin,(fx,fy,w,h) in frame.items():
    x,y=-fx,-fy;x=cx+(-x if side=='bottom'else x);distance.append((math.hypot(ox-x,oy-y),pin,x,y,w,h))
   shift,pin,x,y,w,h=min(distance);margin=.025 if suffix=='Mask'else 0;w+=2*margin;h+=2*margin;radius=.05+margin;target=box(x-w/2+radius,y-h/2+radius,x+w/2-radius,y+h/2-radius).buffer(radius,quad_segs=256);error=geom.symmetric_difference(target).area;maximum=max(maximum,error);seen.add(pin);tol=2e-5 if suffix=='Paste'else 2e-7
   if shift>2e-6 or error>tol:errors.append(path.name+' primary pin'+str(pin)+' geometry/registration')
   if suffix in ['Cu','Mask'] and (type(o.aperture).__name__!='ApertureMacroInstance' or not math.isclose(o.aperture.parameters[0],radius,abs_tol=1e-12)):errors.append(path.name+' pin'+str(pin)+' radius macro')
   if suffix=='Paste' and type(o).__name__!='Region':errors.append(path.name+' pin'+str(pin)+' requires explicit rounded polygon paste')
   witnesses.append(dict(pin=pin,boundsMm=bounds,areaMm2=geom.area,expectedAnalyticAreaMm2=w*h-(4-math.pi)*radius**2,symmetricDifferenceMm2=error,registrationErrorMm=shift))
  if seen!=set(range(1,11)):errors.append(path.name+' incomplete/duplicated pin registration')
  layers.append(dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),objects=len(g.objects),pins=witnesses))
out=dict(scope=__doc__,checkerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),camGeometryHelperSha256=IMPLEMENTATION_SHA256,primaryPdfSha256='6b27cbc00d3de5f5b838cbab15a37c5b136b835e43fdaf98bac290015b862bc5',passed=not errors,errors=errors,maximumSymmetricDifferenceMm2=maximum,layers=layers,nominalFootprintCouponOnly=True,fullBoardCamPassed=False,stencilThicknessOrAssemblyProcessQualified=False,manufacturingApproval=False);a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(passed=not errors,maximumSymmetricDifferenceMm2=maximum,errors=errors[:4])));raise SystemExit(bool(errors))
