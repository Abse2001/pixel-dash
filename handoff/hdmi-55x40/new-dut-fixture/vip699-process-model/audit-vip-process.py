"""Geometry/process-intent audit only. No native/model writes or factory acceptance."""
import pathlib,gzip,json,hashlib,collections
from shapely.geometry import shape,Point,Polygon
from shapely.strtree import STRtree
from shapely.ops import unary_union
p=pathlib.Path('/workspace/hdmi-ms-common4f-context/ALL.json.gz');raw=gzip.decompress(p.read_bytes());ctx=json.loads(raw);rows=[v for v in ctx['allLayerConductorContext'] if v['kind']=='pcb_smtpad' and v['layer'] in ['top','bottom']];geoms=[shape(v['polygon']) for v in rows];tree=STRtree(geoms);critical={v['pcb_via_id'] for v in ctx['viasWithNativeLandAndHoleDimensions'] if v['net_name'].startswith(('HDMI0_TX','HDMI0_CLK'))};nets={v['net_name'] for v in ctx['viasWithNativeLandAndHoleDimensions'] if v['pcb_via_id'] in critical};cu=collections.defaultdict(list)
for v in ctx['allLayerConductorContext']:
 if v['net'] in nets and v['layer'] in ['top','bottom']:cu[(v['layer'],v['net'])].append(shape(v['polygon']))
cu={k:unary_union(v) for k,v in cu.items()};results=[]
for v in ctx['viasWithNativeLandAndHoleDimensions']:
 center=Point(v['x'],v['y']);bore=center.buffer(v['hole_diameter']/2,quad_segs=32);near=tree.query(bore,predicate='intersects');contacts=[]
 for ix in near:
  row=rows[int(ix)];g=geoms[int(ix)];area=g.intersection(bore).area
  if area>0:contacts.append({'padId':row['nativeRecordId'],'padNativeRecordSha256':row['nativeRecordSha256'],'layer':row['layer'],'net':row['net'],'sameNet':row['net']==v['net_name'],'centerCovered':g.covers(center),'boreAreaFraction':area/bore.area})
 own=[q for q in contacts if q['sameNet']];covered=any(q['centerCovered'] for q in own);classification='center-covered-own-SMT-VIP-intent' if covered else 'outside-center-pad-overlap-needs-explicit-disposition' if own else 'no-own-SMT-pad-overlap-open-PTH-intent';r={'viaId':v['pcb_via_id'],'nativeViaSha256':hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'net':v['net_name'],'xyMm':[v['x'],v['y']],'holeDiameterMm':v['hole_diameter'],'landOuterDiameterMm':v['outer_diameter'],'classification':classification,'padContacts':contacts,'criticalTMDS':v['pcb_via_id'] in critical}
 if r['criticalTMDS']:
  r['rawFaceBoreCoverage']={ly:{'rawCuCoveredFraction':bore.intersection(cu.get((ly,v['net_name']),Polygon())).area/bore.area,'uncoveredBoreAreaMm2':bore.difference(cu.get((ly,v['net_name']),Polygon())).area} for ly in ['top','bottom']}
 results.append(r)
authority=pathlib.Path('/workspace/hdmi-baseline/handoff/hdmi-55x40/ms-final-assembly-review/README.md');text=authority.read_text();excerpt=next(l for l in text.splitlines() if 'Preserve the original filled-and-capped' in l);out={'scope':'Current process-intent+exactnativegeometry audit; no capmeasurement/factory acceptance. Center-coveredownSMT is strongVIPsupport; outside-center intersections are NOTautomaticallyVIP.','nativeSha256':ctx['nativeSha256'],'contextSha256':hashlib.sha256(raw).hexdigest(),'authorityPath':str(authority),'authoritySha256':hashlib.sha256(authority.read_bytes()).hexdigest(),'authorityExcerpt':excerpt,'staleNonHDMI0p10SourceNotAdopted':True,'factoryAcceptance':False,'classificationCounts':dict(collections.Counter(v['classification'] for v in results)),'criticalClassificationCounts':dict(collections.Counter(v['classification'] for v in results if v['criticalTMDS'])),'vias':results};path=pathlib.Path('/workspace/hdmi-ms-vip-process-audit');path.mkdir();(path/'process-audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'all':out['classificationCounts'],'critical':out['criticalClassificationCounts'],'outsideCenter':[{k:v[k] for k in ['viaId','net','xyMm','classification','padContacts']} for v in results if v['classification'].startswith('outside-center')]},indent=2))
