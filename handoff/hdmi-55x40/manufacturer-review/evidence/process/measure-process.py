#!/usr/bin/env python3
"""Read-only, exact-native process inventory. No export or geometry mutation.

Usage: python measure-process.py NATIVE_GZ PAD_GEOMETRY_PY OUTPUT_DIR
The supplied native_pad_geometry module must be the retained converter-bound
helper; its hash is recorded. Overlaps select review locations, not factory VIP.
"""
import collections,csv,gzip,hashlib,importlib.util,json,math,sys
from pathlib import Path
from shapely.geometry import Point,box
from shapely.strtree import STRtree

native,helper,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
raw=native.read_bytes();raw=gzip.decompress(raw)if raw[:2]==b'\x1f\x8b'else raw
digest=lambda x:hashlib.sha256(x).hexdigest()
assert digest(raw)=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
b=json.loads(raw);spec=importlib.util.spec_from_file_location('native_pad_geometry',helper);geo=importlib.util.module_from_spec(spec);spec.loader.exec_module(geo)
names={x['source_component_id']:x['name']for x in b if x['type']=='source_component'}
refs={x['pcb_component_id']:names[x['source_component_id']]for x in b if x['type']=='pcb_component'}
ports={x['pcb_port_id']:x for x in b if x['type']=='pcb_port'}
sources={x['source_port_id']:x for x in b if x['type']=='source_port'}
pads=[x for x in b if x['type']=='pcb_smtpad'];polys=[geo.smtpad_polygon(x,quad_segs=128)for x in pads];tree=STRtree(polys)
cores=[geo.smtpad_core_radius(x)for x in pads]
via_rows=[];overlaps=[]
for v in [x for x in b if x['type']=='pcb_via']:
 p=Point(v['x'],v['y']);r=v['hole_diameter']/2;land=v['outer_diameter']/2;hits=[]
 for idx in tree.query(box(p.x-land,p.y-land,p.x+land,p.y+land)):
  idx=int(idx);pad=pads[idx];core,roundr=cores[idx];distance=core.distance(p)-roundr
  if distance>land+1e-9:continue
  sp=sources[ports[pad['pcb_port_id']]['source_port_id']]
  row={'viaId':v['pcb_via_id'],'layer':pad['layer'],'padId':pad['pcb_smtpad_id'],'reference':refs[pad['pcb_component_id']],'pin':sp.get('name'),'ownConnectivityKey':sp.get('subcircuit_connectivity_map_key')==v.get('subcircuit_connectivity_map_key'),'boreIntersectsPad':distance<r-1e-9,'boreCenterInPad':distance<=1e-9,'landIntersectsPad':distance<land-1e-9,'centerToPadSignedDistanceMm':distance}
  hits.append(row);overlaps.append(row)
 via_rows.append({'viaId':v['pcb_via_id'],'xMm':v['x'],'yMm':v['y'],'holeMm':2*r,'landMm':2*land,'net':v.get('net_name'),'proposedProcess':'epoxy-filled-and-copper-capped-both-faces','boreOverlapFaces':','.join(sorted({h['layer']for h in hits if h['boreIntersectsPad']})),'landOnlyReviewFaces':','.join(sorted({h['layer']for h in hits if h['landIntersectsPad']and not h['boreIntersectsPad']}))})
with(out/'via-process-locations.csv').open('w')as f:
 w=csv.DictWriter(f,fieldnames=via_rows[0].keys());w.writeheader();w.writerows(via_rows)
(out/'via-pad-overlap-locations.json').write_text(json.dumps({'scope':'Analytic nominal bore/land intersection with native SMT copper, not soldermask openings, factory acceptance or a 699/328 process assignment. Every through via proposed filled/capped on both faces; location map highlights actual pad overlap only.','nativeSha256':digest(raw),'helperSha256':digest(helper.read_bytes()),'rows':overlaps},indent=2)+'\n')
paste=[]
for a in[x for x in b if x['type']=='pcb_solder_paste']:
 shape=a['shape']
 if shape=='circle':d=2*a['radius'];area=math.pi*d*d/4;perim=math.pi*d;w=h=d
 else:
  w,h=a['width'],a['height'];d=min(w,h)
  if shape=='rotated_pill':length=max(w,h)-d;area=d*length+math.pi*d*d/4;perim=2*length+math.pi*d
  elif shape in('rect','rotated_rect'):area=w*h;perim=2*(w+h)
  else:raise ValueError(shape)
 row={'id':a['pcb_solder_paste_id'],'ref':refs[a['pcb_component_id']],'layer':a['layer'],'shape':shape,'widthMm':w,'heightMm':h,'areaMm2':area,'minimumDimensionMm':d,'maxThicknessForAR066Mm':area/perim/.66}
 for t in(80,100,120):row[f'AR{t}']=area/perim/(t/1000);row[f'aspect{t}']=d/(t/1000);row[f'nominalVolume{t}Mm3']=area*t/1000
 paste.append(row)
with(out/'aperture-process-inventory.csv').open('w')as f:
 w=csv.DictWriter(f,fieldnames=paste[0].keys());w.writeheader();w.writerows(paste)
summary={'nativeSha256':digest(raw),'helperSha256':digest(helper.read_bytes()),'apertureCountIncludingDNP':len(paste),'shapeCounts':dict(collections.Counter(x['shape']for x in paste)),'minimumAreaRatioAperture':min(paste,key=lambda x:x['AR80']),'minimumWidthAperture':min(paste,key=lambda x:x['minimumDimensionMm']),'belowAR066':{str(t):sum(x[f'AR{t}']<.66 for x in paste)for t in(80,100,120)},'minimumAspectRatio':{str(t):min(x[f'aspect{t}']for x in paste)for t in(80,100,120)},'viaCount':len(via_rows),'proposedFilledCappedCountBothFaces':len(via_rows),'viaBoreIntersectsAnyNativeSmtPad':len({x['viaId']for x in overlaps if x['boreIntersectsPad']}),'viaLandIntersectsAnyNativeSmtPad':len({x['viaId']for x in overlaps if x['landIntersectsPad']}),'boreIntersectionsWithForeignConnectivityKey':[x for x in overlaps if x['boreIntersectsPad']and not x['ownConnectivityKey']],'connectorAperture':next(x for x in paste if x['ref']=='J1'and abs(x['widthMm']-.224)<1e-8),'scope':'Ideal nominal aperture geometry. AR .66 and aspect 1.5 are process screens, not yield/acceptance. All 1332 apertures include DNP; no artwork or native changes. Universal via process is proposed manufacturing instruction, not factory accepted or equal to prior simulation scenario.'}
(out/'measurements.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
