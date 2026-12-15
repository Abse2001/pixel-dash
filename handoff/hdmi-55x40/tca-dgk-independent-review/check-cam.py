#!/usr/bin/env python3
"""Independent actual converter DGK copper/mask/paste nominal geometry roundtrip."""
import pathlib,json,hashlib,argparse
from gerbonara.rs274x import GerberFile
from gerbonara.utils import MM
p=argparse.ArgumentParser();p.add_argument('coupon',type=pathlib.Path);p.add_argument('cam',type=pathlib.Path);p.add_argument('report',type=pathlib.Path);a=p.parse_args();r=json.loads(a.coupon.read_bytes());pads=[q for q in r if q['type']=='pcb_smtpad'];past=[q for q in r if q['type']=='pcb_solder_paste'];errors=[];layers=[]
assert len(pads)==len(past)==8
for side,prefix in [('top','F'),('bottom','B')]:
 for kind in ['Cu','Mask','Paste']:
  f=a.cam/(prefix+'_'+kind+'.gbr');g=GerberFile.open(f);q=past if kind=='Paste' else pads;expected=[]
  for z in q:
   if z['layer']!=side:continue
   m=z['soldermask_margin'] if kind=='Mask' else 0
   expected.append((round(z['x'],6),round(z['y'],6),round(z['width']+2*m,6),round(z['height']+2*m,6)))
  try:actual=[(round(z.x,6),round(z.y,6),round(z.aperture.w,6),round(z.aperture.h,6)) for z in g.objects if z.polarity_dark]
  except AttributeError:actual=[];errors.append(f.name+' nonrectangular object')
  if sorted(actual)!=sorted(expected) or len(actual)!=len(g.objects) or g.unit!=MM:errors.append(f.name+' nominal source/CAM mismatch')
  layers.append(dict(file=f.name,objects=len(g.objects),sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
out=dict(scope=__doc__,couponSha256=hashlib.sha256(a.coupon.read_bytes()).hexdigest(),checkerSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),passed=not errors,errors=errors,layers=layers,CuR05CornerDeviationNotApproved=True,pasteNominalOnly=True,fullBoardCamPassed=False,factoryProcessApproved=False,manufacturingHold=True);a.report.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'passed':not errors,'errors':errors}));raise SystemExit(bool(errors))
