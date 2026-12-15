#!/usr/bin/env python3
"""Independent83-ball primary grid and plotted circle/mask/rounded-square shapes."""
import argparse,json,hashlib,math
from pathlib import Path
from gerbonara.rs274x import GerberFile
from gerbonara.utils import MM
from shapely.geometry import Point,box
from gerber_geometry import polygon,IMPLEMENTATION_SHA256
p=argparse.ArgumentParser();p.add_argument('version',choices=['v49','v46']);p.add_argument('cam',type=Path);p.add_argument('output',type=Path);a=p.parse_args();rows='ABCDEFGHJKLMNP';balls=[r+str(c)for r in rows for c in range(1,7)if r+str(c)!='G3'];side='bottom'if a.version=='v49'else'top';cx,cy=(-17.6,-13.5)if side=='bottom'else(-16.,-15.5);rotation=0 if side=='bottom'else 90;expected={}
for ball in balls:
 r,c=ball[0],int(ball[1:]);x=(c-3.5)*.65;y=(6.5-rows.index(r))*.65
 if side=='bottom':x=-x
 t=math.radians(rotation);expected[ball]=(cx+x*math.cos(t)-y*math.sin(t),cy+x*math.sin(t)+y*math.cos(t))
errors=[];layers=[];maxerr=0.;observed={}
for prefix,layer in [('F','top'),('B','bottom')]:
 for kind in ['Cu','Mask','Paste']:
  f=a.cam/(prefix+'_'+kind+'.gbr');g=GerberFile.open(f);assert g.unit==MM;want=83 if layer==side else 0;seen=set();items=[]
  if len(g.objects)!=want:errors.append(f.name+' expected'+str(want)+'objects')
  for o in g.objects:
   shape=polygon(o);b=shape.bounds;ox,oy=(b[0]+b[2])/2,(b[1]+b[3])/2;ball=min(expected,key=lambda k:math.dist((ox,oy),expected[k]));x,y=expected[ball];shift=math.dist((ox,oy),(x,y));diameter=None
   if layer!=side or ball in seen or shift>1e-6:errors.append(f.name+' ball'+ball+' layer/handedness/grid/duplicate')
   seen.add(ball)
   if kind in ['Cu','Mask']:
    diameter=.25 if kind=='Cu'else .35;target=Point(x,y).buffer(diameter/2,quad_segs=256)
    if type(o.aperture).__name__!='CircleAperture' or not math.isclose(o.aperture.diameter,diameter,abs_tol=1e-12):errors.append(f.name+' ball'+ball+' explicit circle diameter')
    observed.setdefault(kind,set()).add(getattr(o.aperture,'diameter',None))
   else:
    target=box(x-.075,y-.075,x+.075,y+.075).buffer(.05,quad_segs=256)
    if type(o).__name__!='Region':errors.append(f.name+' ball'+ball+' requires rounded-square paste polygon')
   error=shape.symmetric_difference(target).area;maxerr=max(maxerr,error)
   if error>(2e-5 if kind=='Paste'else 1e-6):errors.append(f.name+' ball'+ball+' primary geometry')
   items.append(dict(ball=ball,centerMm=[ox,oy],registrationErrorMm=shift,boundsMm=b,areaMm2=shape.area,symmetricDifferenceMm2=error))
  if want and seen!=set(balls):errors.append(f.name+' incomplete83balls/missingG3contract')
  layers.append(dict(file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),objects=len(g.objects),balls=items))
out=dict(version=a.version,checkerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),camGeometryHelperSha256=IMPLEMENTATION_SHA256,primaryPdfSha256='97ac881263988b55295fa708f4d9a1ceb983c73c972dc4459cd1cf21d797cf57',passed=not errors,errors=errors,observedCircleDiametersMm={k:sorted(v)for k,v in observed.items()},maximumSymmetricDifferenceMm2=maxerr,layers=layers,nsmdReferenceMaximumMarginMm=.05,referenceMismatchDoesNotMeanEverySmallerMaskViolatesTi=True,fullBoardCamPassed=False,manufacturingApproval=False);a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(version=a.version,passed=not errors,diameters=out['observedCircleDiametersMm'],errors=errors[:4])));raise SystemExit(bool(errors))
