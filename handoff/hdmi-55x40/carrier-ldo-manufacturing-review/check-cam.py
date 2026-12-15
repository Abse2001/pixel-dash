#!/usr/bin/env python3
"""Independent fragment artwork/record conservation audit; no full-board manufacturing approval."""
import argparse,json,hashlib,math
from pathlib import Path
from gerbonara.rs274x import GerberFile
from gerbonara.utils import MM
from shapely.geometry import Polygon
p=argparse.ArgumentParser(description=__doc__);p.add_argument('before',type=Path);p.add_argument('after',type=Path);p.add_argument('before_gerbers',type=Path);p.add_argument('after_gerbers',type=Path);p.add_argument('report',type=Path);a=p.parse_args();before=json.loads(a.before.read_bytes());after=json.loads(a.after.read_bytes());here=Path(__file__).resolve().parent;errors=[];layers=[]
def need(ok,msg):
 if not ok:errors.append(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def identity(o):return(type(o).__name__,round(o.x,7),round(o.y,7),str(o.aperture),o.polarity_dark)
def compmap(r):
 src={q['source_component_id']:q for q in r if q['type']=='source_component'}
 return {src[q['source_component_id']]['name']:q for q in r if q['type']=='pcb_component'}
reference_hashes={'lt3041-footprint-review/after.circuit.json':'1b77c0849274e86023e3038bf47686dfe8284e36bcfee7dc1745ec9571d1da29','aux-footprint-review/aux-manufacturing-fragment.json':'83888a663f35cbe4d3df7fe7e149d6092011cb044e59b32330ca684f13fdb876'}
for name,h in reference_hashes.items():need(sha(here.parent/name)==h,'Reviewed reference hash changed: '+name)
pcs=compmap(before);byid={v['pcb_component_id']:k for k,v in pcs.items()};pads=[q for q in before if q['type']=='pcb_smtpad'];newbase=[q for q in after if q['type']!='pcb_solder_paste'];strip=lambda q:{k:v for k,v in q.items() if k!='soldermask_margin'};need(len(pads)==83,'Expected83 input copper lands');need(list(map(strip,before))==list(map(strip,newbase)),'Non-manufacturing records changed')
# Reviewed IC paste geometries are transformed independently from immutable coupons.
references=[('U_CARRIER_LDO','lt3041-footprint-review/after.circuit.json','U_LT_TOP'),('U_AUX_EFUSE','aux-footprint-review/aux-manufacturing-fragment.json','U_AUX_EFUSE'),('U_CARRIER_LIMIT','aux-footprint-review/aux-manufacturing-fragment.json','U_CARRIER_LIMIT')];expected=[]
for name,f,gname in references:
 rows=json.loads((here.parent/f).read_bytes());g=compmap(rows)[gname];c=pcs[name];delta=math.radians(c['rotation']-g.get('rotation',0));need(c['layer']==g['layer'],name+' reference side changed')
 def point(x,y):
  x-=g['center']['x'];y-=g['center']['y'];return (c['center']['x']+x*math.cos(delta)-y*math.sin(delta),c['center']['y']+x*math.sin(delta)+y*math.cos(delta))
 for q in rows:
  if q['type']!='pcb_solder_paste' or q['pcb_component_id']!=g['pcb_component_id']:continue
  if q['shape']=='rect':expected.append((c['layer'],'rect',*point(q['x'],q['y']),q['width'],q['height']))
  else:expected.append((c['layer'],'polygon',Polygon([point(v['x'],v['y']) for v in q['points']])))
for q in pads:
 if byid[q['pcb_component_id']] in [v[0] for v in references] or byid[q['pcb_component_id']]=='J_AUX_WIRE':continue
 expected.append((q['layer'],'rect',q['x'],q['y'],q['width'],q['height']))
need(len(expected)==82,'Expected82 candidate paste apertures')
for side,label in [('top','F'),('bottom','B')]:
 objs={}
 for layer in ['Cu','Mask','Paste']:
  n=label+'_'+layer+'.gbr';b=GerberFile.open(a.before_gerbers/n);r=GerberFile.open(a.after_gerbers/n);need(b.unit==MM and r.unit==MM,n+' units');objs[layer]=r.objects
  if layer=='Cu':need(sorted(map(identity,b.objects))==sorted(map(identity,r.objects)),n+' copper changed')
  layers.append({'layer':n,'beforeCount':len(b.objects),'afterCount':len(r.objects),'beforeSha256':sha(a.before_gerbers/n),'afterSha256':sha(a.after_gerbers/n)})
 sp=[q for q in pads if q['layer']==side];need(len(objs['Cu'])==len(sp),label+' copper count');need(len(objs['Mask'])==len(sp),label+' mask count')
 for q in sp:
  margin=0 if byid[q['pcb_component_id']]=='J_AUX_WIRE' else .05 if byid[q['pcb_component_id']]=='U_CARRIER_LIMIT' else .025
  found=[o for o in objs['Mask'] if type(o).__name__=='Flash' and abs(o.x-q['x'])<1e-7 and abs(o.y-q['y'])<1e-7 and abs(o.aperture.w-q['width']-2*margin)<1e-7 and abs(o.aperture.h-q['height']-2*margin)<1e-7];need(len(found)==1,label+' mask registration/size '+q['pcb_smtpad_id'])
 wants=[t for t in expected if t[0]==side];need(len(objs['Paste'])==len(wants),label+' paste count');unmatched=list(objs['Paste'])
 for t in wants:
  matches=[]
  for o in unmatched:
   if t[1]=='rect':
    if type(o).__name__=='Flash' and abs(o.x-t[2])<1e-7 and abs(o.y-t[3])<1e-7 and abs(o.aperture.w-t[4])<1e-7 and abs(o.aperture.h-t[5])<1e-7:matches.append(o)
   elif type(o).__name__=='Region' and all(v is None for v in o.arc_centers):
    g=Polygon(o.outline)
    if g.hausdorff_distance(t[2])<2e-6 and abs(g.area-t[2].area)<2e-5:matches.append(o)
  need(len(matches)==1,label+' missing/ambiguous reviewed '+t[1]+' paste geometry')
  if len(matches)==1:unmatched.remove(matches[0])
 need(not unmatched,label+' unexpected paste geometries')
r={'checkerSha256':sha(Path(__file__)),'referencesSha256':reference_hashes,'beforeFragmentSha256':sha(a.before),'afterFragmentSha256':sha(a.after),'passed':not errors,'errors':errors,'layers':layers,'inputCopperPads':83,'expectedPasteApertures':82,'allOriginalNonManufacturingRecordsPreserved':list(map(strip,before))==list(map(strip,newbase)),'customWirePasteOmitted':True,'passivePasteIsCandidateOneToOne':True,'stepStencilOrSeparateProcessQualificationRequired':True,'fullBoardCamPassed':False,'manufacturingApproval':False};a.report.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'passed':not errors,'errors':errors[:6]}));raise SystemExit(bool(errors))
