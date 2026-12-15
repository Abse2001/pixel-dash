#!/usr/bin/env python3
"""Independently parse actual converter IC coupon copper/mask/paste artwork."""
import json,pathlib,argparse,hashlib
from gerbonara.rs274x import GerberFile
from gerbonara.utils import MM
p=argparse.ArgumentParser();p.add_argument('before',type=pathlib.Path);p.add_argument('after',type=pathlib.Path);p.add_argument('report',type=pathlib.Path);a=p.parse_args();errors=[];layers=[];objects={}
def key(o):return(type(o).__name__,round(o.x,7),round(o.y,7),str(o.aperture),o.polarity_dark)
for side in ['F','B']:
 for layer,count in [('Cu',15),('Mask',15),('Paste',18)]:
  n=side+'_'+layer+'.gbr';before=GerberFile.open(a.before/n);after=GerberFile.open(a.after/n);objects[n]=after.objects
  equal=sorted(map(key,before.objects))==sorted(map(key,after.objects)) if layer=='Cu' else None
  if equal is False:errors.append(n+' copper changed')
  if before.unit!=MM or after.unit!=MM:errors.append(n+' units')
  if len(after.objects)!=count:errors.append(n+' object count')
  layers.append(dict(layer=n,beforeCount=len(before.objects),afterCount=len(after.objects),copperIdentical=equal,beforeSha256=hashlib.sha256((a.before/n).read_bytes()).hexdigest(),afterSha256=hashlib.sha256((a.after/n).read_bytes()).hexdigest()))
 for o in objects[side+'_Mask.gbr']:
  if str(o.aperture) not in ['<rect aperture 0.3x0.75 [mm]>','<rect aperture 3.35x1.75 [mm]>']:errors.append(side+' unexpected mask aperture')
  copper=[q for q in objects[side+'_Cu.gbr'] if abs(q.x-o.x)<1e-7 and abs(q.y-o.y)<1e-7]
  if len(copper)!=1:errors.append(side+' mask/copper registration')
 copper=objects[side+'_Cu.gbr'];paste=objects[side+'_Paste.gbr'];ep=[q for q in copper if str(q.aperture)=='<rect aperture 3.3x1.7 [mm]>'];lead=[q for q in copper if str(q.aperture)=='<rect aperture 0.25x0.7 [mm]>'];window=[q for q in paste if str(q.aperture)=='<rect aperture 1.35x0.65 [mm]>'];leadpaste=[q for q in paste if str(q.aperture)=='<rect aperture 0.25x0.7 [mm]>']
 if len(ep)!=1 or len(lead)!=14 or len(window)!=4 or len(leadpaste)!=14:errors.append(side+' EP/lead/paste aperture pattern')
 if sorted(map(key,lead))!=sorted(map(key,leadpaste)):errors.append(side+' leadpaste registration/shape')
 if ep and {(round(q.x-ep[0].x,6),round(q.y-ep[0].y,6)) for q in window}!={(-.8,-.45),(-.8,.45),(.8,-.45),(.8,.45)}:errors.append(side+' EP window registration')
r=dict(checkerSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),scope=__doc__,passed=not errors,errors=errors,layers=layers,epPasteCoverage=4*1.35*.65/(3.3*1.7),nominalStencilThicknessMm=.125,epPasteIsEngineeringChoiceNotManufacturerStencilPattern=True,manufacturingApproval=False,fullBoardCamPassed=False);a.report.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(dict(passed=not errors,errorCount=len(errors),examples=errors[:4])));raise SystemExit(bool(errors))
