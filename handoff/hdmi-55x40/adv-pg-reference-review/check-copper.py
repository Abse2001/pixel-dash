#!/usr/bin/env python3
"""Parse actual reference-coupon CAM and compare every copper flash to source rectangles."""
import argparse,json,pathlib,hashlib
from gerbonara.rs274x import GerberFile
from gerbonara.utils import MM
p=argparse.ArgumentParser();p.add_argument('input',type=pathlib.Path);p.add_argument('cam',type=pathlib.Path);p.add_argument('report',type=pathlib.Path);a=p.parse_args();r=json.loads(a.input.read_bytes());errors=[];layers=[]
for side,prefix in [('top','F'),('bottom','B')]:
 pads=[q for q in r if q['type']=='pcb_smtpad' and q['layer']==side];g=GerberFile.open(a.cam/(prefix+'_Cu.gbr'))
 expected=sorted((round(q['x'],6),round(q['y'],6),round(q['width'],6),round(q['height'],6)) for q in pads)
 try:actual=sorted((round(q.x,6),round(q.y,6),round(q.aperture.w,6),round(q.aperture.h,6)) for q in g.objects if q.polarity_dark)
 except AttributeError:actual=[];errors.append(prefix+' unexpected nonrectangular copper')
 if expected!=actual or len(g.objects)!=len(pads) or g.unit!=MM:errors.append(prefix+' source-to-CAM copper mismatch')
 for suffix in ['Cu','Mask','Paste']:
  f=a.cam/(prefix+'_'+suffix+'.gbr');z=GerberFile.open(f);layers.append(dict(file=f.name,objects=len(z.objects),sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
out=dict(scope=__doc__,inputSha256=hashlib.sha256(a.input.read_bytes()).hexdigest(),checkerSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),passed=not errors,errors=errors,layers=layers,
 onlyCopperRoundtripPassed=not errors,maskUsesUnqualifiedConverterDefaults=True,explicitPasteProvided=False,manufacturingCamPassed=False,manufacturingApproval=False)
a.report.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'passed':not errors,'errors':errors}));raise SystemExit(bool(errors))
