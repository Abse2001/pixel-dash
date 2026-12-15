#!/usr/bin/env python3
"""Independent Gerbonara parse of actual converter artwork, three power ICs only."""
import argparse,pathlib,json,hashlib,math
from gerbonara.rs274x import GerberFile
from gerbonara.utils import MM
from shapely.geometry import Polygon
p=argparse.ArgumentParser();p.add_argument('before',type=pathlib.Path);p.add_argument('after',type=pathlib.Path);p.add_argument('report',type=pathlib.Path);a=p.parse_args();errors=[];rows=[];objects={}
def key(o):return (type(o).__name__,round(o.x,7),round(o.y,7),str(o.aperture),o.polarity_dark)
for n in ['F_Cu.gbr','B_Cu.gbr','F_Mask.gbr','B_Mask.gbr','F_Paste.gbr','B_Paste.gbr']:
 old=GerberFile.open(a.before/n);new=GerberFile.open(a.after/n);objects[n]=new.objects
 if old.unit!=MM or new.unit!=MM:errors.append('Non-metric '+n)
 eq=sorted(map(key,old.objects))==sorted(map(key,new.objects)) if n.endswith('_Cu.gbr') else None
 if eq is False:errors.append('Changed copper '+n)
 rows.append(dict(layer=n,beforeCount=len(old.objects),afterCount=len(new.objects),copperIdentical=eq,beforeSha256=hashlib.sha256((a.before/n).read_bytes()).hexdigest(),afterSha256=hashlib.sha256((a.after/n).read_bytes()).hexdigest()))
# Independently transcribed world-coordinate apertures: x1,y1,x2,y2,area.
# Round-rect area is analytic. L area bounds allow <=20um2 polygonization
# error around the dimensioned 0.249375mm2 square-corner union with R0.05.
rr=lambda w,h:w*h-(4-math.pi)*.05**2
expected={'F_Paste.gbr':[],'B_Paste.gbr':[]}
for y in [11.1,11.6,12.1]:
 expected['F_Paste.gbr'] += [(-18.25,y-.125,-17.65,y+.125,rr(.6,.25)),(-17.35,y-.1,-16.35,y+.1,rr(1,.2))]
for x in [-15,-17.6]:
 for y in [7.35,8.3,9.25]:expected['B_Paste.gbr'].append((x-.55,y-.3,x+.55,y+.3,rr(1.1,.6)))
for x in [-22.5,-24.3]:
 for y in [-11.175,-11.625]:expected['B_Paste.gbr'].append((x-.3,y-.125,x+.3,y+.125,rr(.6,.25)))
for x1,x2 in [(-22.8,-22.2),(-24.6,-24.0)]:
 for y1,y2 in [(-10.85,-10.2),(-12.6,-11.95)]:expected['B_Paste.gbr'].append((x1,y1,x2,y2,.24668))
for x in [-23.15,-23.65]:
 for y in [-12.03,-10.77]:expected['B_Paste.gbr'].append((x-.14,y-.53,x+.14,y+.53,rr(.28,1.06)))
for n,targets in expected.items():
 regions=[o for o in objects[n] if type(o).__name__=='Region'];unmatched=list(targets)
 if len(regions)!=len(targets):errors.append(n+' reviewed polygon count')
 for o in regions:
  if any(x is not None for x in o.arc_centers):errors.append(n+' unsupported arc');continue
  (x1,y1),(x2,y2)=o.bounding_box();area=Polygon(o.outline).area
  matches=[t for t in unmatched if max(abs(x1-t[0]),abs(y1-t[1]),abs(x2-t[2]),abs(y2-t[3]))<1e-6 and abs(area-t[4])<2e-5]
  if len(matches)!=1:errors.append(n+' unexpected polygon geometry')
  else:unmatched.remove(matches[0])
 if unmatched:errors.append(n+' missing expected polygon positions')
# Copper masks are independently checked at every reviewed component pad center.
for n,centers in [('F_Mask.gbr',[(-17.95,y,.65,.3) for y in [11.1,11.6,12.1]]+[(-16.85,y,1.05,.25) for y in [11.1,11.6,12.1]]),('B_Mask.gbr',[(x,y,1.2,.7) for x in [-15,-17.6] for y in [7.35,8.3,9.25]])]:
 for x,y,w,h in centers:
  matches=[o for o in objects[n] if type(o).__name__=='Flash' and abs(o.x-x)<1e-6 and abs(o.y-y)<1e-6 and str(o.aperture)==f'<rect aperture {w}x{h} [mm]>']
  if len(matches)!=1:errors.append(n+' reviewed mask aperture mismatch')
# All 14 mirrored RPW copper rectangles must have a +25um mask opening.
cu=objects['B_Cu.gbr'];mask=objects['B_Mask.gbr']
for o in cu:
 if abs(o.x+23.4)>1.25 or abs(o.y+11.4)>1.25:continue
 expected_width=round(o.aperture.w+.05,7);expected_height=round(o.aperture.h+.05,7)
 found=[m for m in mask if type(m).__name__=='Flash' and abs(m.x-o.x)<1e-6 and abs(m.y-o.y)<1e-6 and abs(m.aperture.w-expected_width)<1e-6 and abs(m.aperture.h-expected_height)<1e-6]
 if len(found)!=1:errors.append('RPW mask expansion mismatch')
r=dict(checkerSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),scope=__doc__,passed=not errors,errors=errors,layers=rows,reviewedPolygonCount=24,roundedLNominalAreaMm2=.24668,splitPowerPasteGapMm=.2,stencilThicknessMm={'RPW':.1,'DMQ':.125,'DBV':.125},stepStencilOrSeparateProcessQualificationRequired=True,manufacturingApproval=False,fullBoardCamPassed=False)
a.report.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(dict(passed=not errors,errorCount=len(errors),examples=errors[:5])));raise SystemExit(bool(errors))
