#!/usr/bin/env python3
"""Independently parse footprint coupon before/after, including actual paste geometry."""
from pathlib import Path
import argparse,json,hashlib,math
from gerbonara.rs274x import GerberFile
from gerbonara.utils import MM
from shapely.geometry import Polygon
p=argparse.ArgumentParser();p.add_argument('before',type=Path);p.add_argument('after',type=Path);p.add_argument('report',type=Path);a=p.parse_args();rows=[];objects={};errors=[]
def key(o):return(type(o).__name__,o.x,o.y,str(o.aperture),o.polarity_dark)
for name in ['F_Cu.gbr','B_Cu.gbr','F_Mask.gbr','B_Mask.gbr','F_Paste.gbr','B_Paste.gbr']:
 before=GerberFile.open(a.before/name);after=GerberFile.open(a.after/name);objects[name]=after.objects
 if before.unit!=MM or after.unit!=MM:errors.append('Non-metric coupon units: '+name)
 equal=sorted(map(key,before.objects))==sorted(map(key,after.objects)) if name.endswith('_Cu.gbr') else None
 rows.append({'layer':name,'beforeObjects':len(before.objects),'afterObjects':len(after.objects),'copperGeometryEqual':equal,'afterObjectKinds':sorted({type(x).__name__ for x in after.objects}),'afterApertures':sorted({str(getattr(x,'aperture',None)) for x in after.objects}),'beforeFileSha256':hashlib.sha256((a.before/name).read_bytes()).hexdigest(),'afterFileSha256':hashlib.sha256((a.after/name).read_bytes()).hexdigest()})
 if equal is False:errors.append('Copper changed: '+name)
expected={'F_Cu.gbr':65,'B_Cu.gbr':83,'F_Mask.gbr':65,'B_Mask.gbr':83,'F_Paste.gbr':68,'B_Paste.gbr':83}
for name,count in expected.items():
 if len(objects[name])!=count:errors.append('Object count mismatch: '+name)
if any(str(x.aperture)!='<circle aperture d=0.35 [mm]>' for x in objects['B_Mask.gbr']):errors.append('AVC NSMD mask opening diameter mismatch')
fmask={'<rect aperture 1.55x0.35 [mm]>','<rect aperture 0.35x1.55 [mm]>','<rect aperture 5.3x5.3 [mm]>'}
if {str(x.aperture) for x in objects['F_Mask.gbr']}!=fmask:errors.append('ADV mask dimensions mismatch')
ep=next(x for x in objects['F_Cu.gbr'] if str(x.aperture)=='<rect aperture 5.2x5.2 [mm]>')
windows=[x for x in objects['F_Paste.gbr'] if str(x.aperture)=='<rect aperture 2.0x2.0 [mm]>']
if {(round(x.x,6),round(x.y,6)) for x in windows}!={(round(ep.x+dx,6),round(ep.y+dy,6)) for dx,dy in [(-1.2,-1.2),(-1.2,1.2),(1.2,-1.2),(1.2,1.2)]}:errors.append('ADV EP window positions mismatch')
if sorted(key(x) for x in objects['F_Paste.gbr'] if x not in windows)!=sorted(key(x) for x in objects['F_Cu.gbr'] if x is not ep):errors.append('ADV lead paste differs from reviewed lead copper')
centers=[]
areas=[];target=.25**2-(4-math.pi)*.05**2
for o in objects['B_Paste.gbr']:
 if type(o).__name__!='Region':errors.append('AVC paste must be rounded-square region, not circle');continue
 if any(x is not None for x in o.arc_centers):errors.append('Unsupported paste arc geometry')
 (x1,y1),(x2,y2)=o.bounding_box();centers.append((round((x1+x2)/2,6),round((y1+y2)/2,6)));area=Polygon(o.outline).area;areas.append(area)
 if abs(x2-x1-.25)>1e-6 or abs(y2-y1-.25)>1e-6 or abs(area-target)>2e-5:errors.append('AVC paste bounds/area mismatch')
if sorted(centers)!=sorted((round(x.x,6),round(x.y,6)) for x in objects['B_Cu.gbr']):errors.append('AVC paste-to-pad registration mismatch')
report={'scope':__doc__,'checkerSha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'passedCouponChecks':not errors,'errors':errors,'layers':rows,'avcRoundedSquareNominalAreaMm2':target,'minimumPlottedRoundedSquareAreaMm2':min(areas) if areas else None,'maximumArcApproximationInwardErrorMm':.05*(1-math.cos(math.pi/64)),'epPasteCoverageFraction':16/(5.2**2),'manufacturingApproval':False,'fullBoardCamPassed':False};a.report.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':not errors,'errorCount':len(errors),'exampleErrors':errors[:3],'roundedRegions':len(areas)}));raise SystemExit(bool(errors))
