#!/usr/bin/env python3
"""Independent exact-native selection/mask/cap semantic peer; no EM or model writes."""
import argparse,pathlib,json,gzip,hashlib,collections,math,re,sys,importlib.util
from shapely.geometry import Point,Polygon,shape
from shapely.strtree import STRtree
p=argparse.ArgumentParser();p.add_argument('model',type=pathlib.Path);p.add_argument('native',type=pathlib.Path);p.add_argument('context',type=pathlib.Path);p.add_argument('helper',type=pathlib.Path);p.add_argument('manufacturing_helper',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();H=lambda b:hashlib.sha256(b).hexdigest();canon=lambda q:json.dumps(q,sort_keys=True,separators=(',',':')).encode();nr=gzip.decompress(a.native.read_bytes());cr=gzip.decompress(a.context.read_bytes());assert H(nr)=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6' and H(cr)=='3ef6c35a97954a011dcdc3f4c10eeee4eecfba746458b4d6007050f857cd3559';n=json.loads(nr);ctx=json.loads(cr);craw=(a.model/'process.contract.json').read_bytes();c=json.loads(craw);assert c['nativeSha256']==H(nr) and c['contextSha256']==H(cr);assert H(a.helper.read_bytes())==ctx['padGeometryHelperSha256'];scope={'__file__':str(a.helper)};exec(compile(a.helper.read_bytes(),str(a.helper),'exec'),scope);padpoly=scope['smtpad_polygon'];ports={q['pcb_port_id']:q for q in n if q['type']=='pcb_port'};sourceports={q['source_port_id']:q for q in n if q['type']=='source_port'};netkeys=collections.defaultdict(set)
for q in n:
 if q.get('net_name') and q.get('subcircuit_connectivity_map_key'):netkeys[q['subcircuit_connectivity_map_key']].add(q['net_name'])
assert all(len(v)==1 for v in netkeys.values());netkeys={k:next(iter(v)) for k,v in netkeys.items()};pads=[];geoms=[]
for q in n:
 if q['type']!='pcb_smtpad' or q['layer'] not in ['top','bottom']:continue
 pp=ports.get(q.get('pcb_port_id'));s=sourceports[pp['source_port_id']] if pp else None;net=netkeys.get(s.get('subcircuit_connectivity_map_key'),'UNRESOLVED:'+s['source_port_id']) if s else 'UNBOUND:'+q['pcb_smtpad_id'];pads.append({'row':q,'net':net});geoms.append(padpoly(q,quad_segs=32))
tree=STRtree(geoms);vias={q['pcb_via_id']:q for q in n if q['type']=='pcb_via'};assert len(vias)==1027;centerIds=set();outside={};none=set();allrows=[]
for ident,v in vias.items():
 center=Point(v['x'],v['y']);bore=center.buffer(v['hole_diameter']/2,quad_segs=128);contacts=[]
 for ix in tree.query(bore,predicate='intersects'):
  ix=int(ix);pad=pads[ix];g=geoms[ix]
  if pad['net']!=v['net_name']:continue
  area=bore.intersection(g).area
  if area<=0:continue
  contacts.append({'padId':pad['row']['pcb_smtpad_id'],'layer':pad['row']['layer'],'centerCovered':g.covers(center),'boreAreaFraction512gon':area/bore.area,'signedRadialBorePenetrationMm':v['hole_diameter']/2-g.distance(center)})
 if any(q['centerCovered'] for q in contacts):centerIds.add(ident);classification='center-covered'
 elif contacts:outside[ident]=contacts;classification='outside-center-overlap'
 else:none.add(ident);classification='no-own-pad-overlap'
 allrows.append({'viaId':ident,'nativeViaSha256':H(canon(v)),'net':v['net_name'],'classification':classification,'contacts':contacts})
# Explicit reviewed ID dispositions, not an inferred global epsilon threshold.
partial={f'm_via_{i}' for i in [439,811,819,823,824,825,829,884,934,938,939]};near={f'm_via_{i}' for i in [776,777,793,872,932]};assert len(centerIds)==688 and set(outside)==partial|near and len(none)==323;assert not partial&centerIds and not near&centerIds
partialMin=min(max(q['boreAreaFraction512gon'] for q in outside[v]) for v in partial);nearMax=max(max(q['boreAreaFraction512gon'] for q in outside[v]) for v in near);assert partialMin>nearMax*1000
vip=centerIds|partial;opened=set(vias)-vip;assert len(vip)==699 and len(opened)==328 and vip==set(c['vipViaIds']) and opened==set(c['openViaIds']);assert partial==set(c['explicitPartialVipIds']) and near==set(c['explicitNearTangentOpenIds']);assert len(c['vipViaIds'])==len(vip) and len(c['openViaIds'])==len(opened);cv={v['viaId']:v for v in c['vipVias']};assert len(cv)==len(c['vipVias'])==699 and set(cv)==vip
# Independently bind every requested cap footprint to actual via coordinates, diameter and exact native land polygon.
outerRows=[q for q in ctx['allLayerConductorContext'] if q['layer'] in ['top','bottom']];outerGeoms=[shape(q['polygon']) for q in outerRows];outerTree=STRtree(outerGeoms);foreign=[];capProof=[]
for ident,v in cv.items():
 actual=vias[ident];assert H(canon(actual))==v['nativeViaSha256']==v['landContourNativeRecordSha256'];assert v['xyMm']==[actual['x'],actual['y']] and v['holeDiameterMm']==actual['hole_diameter'] and v['landOuterDiameterMm']==actual['outer_diameter'] and v['net']==actual['net_name'];foot=Polygon(v['landOuterContour']);want=Point(actual['x'],actual['y']).buffer(actual['outer_diameter']/2,quad_segs=32);assert foot.symmetric_difference(want).area<1e-10;assert foot.covers(Point(actual['x'],actual['y']).buffer(actual['hole_diameter']/2/math.cos(math.pi/128),quad_segs=32));assert actual['hole_diameter']/2+.025<actual['outer_diameter']/2
 for ix in outerTree.query(foot,predicate='intersects'):
  ix=int(ix);row=outerRows[ix]
  if row['net']!=actual['net_name']:
   area=foot.intersection(outerGeoms[ix]).area
   if area>1e-10:foreign.append({'viaId':ident,'foreignId':row['nativeRecordId'],'area':area})
 capProof.append({'viaId':ident,'net':actual['net_name'],'nativeViaSha256':H(canon(actual)),'capOuterFootprintMatchesActualLand':True,'nominalCaps':2,'selection':'explicit-reviewed-partial' if ident in partial else 'center-covered'})
assert not foreign
# Read the actual pure producer with no writes, then independently undo only the declared priority edits + caps.
sys.path.insert(0,str(a.manufacturing_helper.parent));spec=importlib.util.spec_from_file_location('peer_manufacturing_read',a.manufacturing_helper);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);raw=module.load_deck(a.model);r=json.loads((a.model/'receipt.json').read_bytes());assert H(raw)==r['deckSha256']=='28a4d36e98362e7ab5bacf34033a7fd869188814992860e30410d420707bfef8';mr=json.loads((a.model/'manufacturing.recipe.json').read_bytes());assert H(craw)==mr['processContractSha256'];base=module.mesh_load(pathlib.Path(mr['baseMeshModelDirectory']));assert H(base)==mr['baseMeshDeckSha256']=='29fffef77cfb88b528867672fd4e048ede7ae90f89d10e94987370f32cc17666'
from xml.etree import ElementTree as E
capPattern=rb'<Metal\b(?=[^>]*\bName="nominal_vip_outer_caps_[^"]+")[^>]*>.*?</Metal>';capXml=list(re.finditer(capPattern,raw,re.S));assert len(capXml)==144;count=0;seenFaces=collections.Counter();nextIds=[]
for match in capXml:
 prop=E.fromstring(match[0]);nextIds.append(int(prop.get('ID')));net=prop.get('Name').removeprefix('nominal_vip_outer_caps_')
 for primitive in prop.find('Primitives'):
  assert primitive.tag=='LinPoly' and primitive.get('NormDir')=='2' and primitive.get('Priority')=='40';z=float(primitive.get('Elevation'));th=float(primitive.get('Length'));assert abs(th-.035)<1e-12 and z in [.4812,-.5162];face='top' if z==.4812 else 'bottom';pg=Polygon([(float(v.get('X1')),float(v.get('X2')))for v in primitive.findall('Vertex')]);cent=pg.centroid;candidates=[v for v in cv.values() if v['net']==net and math.hypot(cent.x-v['xyMm'][0],cent.y-v['xyMm'][1])<1e-8];assert len(candidates)==1;ident=candidates[0]['viaId'];assert pg.symmetric_difference(Polygon(cv[ident]['landOuterContour'])).area<1e-12;seenFaces[(ident,face)]+=1;count+=1
assert count==1398 and set(nextIds)==set(range(c['nextPropertyId'],c['nextPropertyId']+144));assert len(seenFaces)==1398 and all(v==1 for v in seenFaces.values());undo=re.sub(capPattern,b'',raw,flags=re.S)
for tag,name,child,prio,old,quantity in [('Material','via_air_bores','Cylinder',20,5,1027),('Metal','via_barrels_engineering_wall','LinPoly',30,10,2054)]:
 pat=('<'+tag+r'\b(?=[^>]*\bName="'+name+r'")[^>]*>.*?</'+tag+'>').encode();match=re.search(pat,undo,re.S);assert match;current=match[0];assert current.count(('<'+child+' Priority="'+str(prio)+'"').encode())==quantity;restore=current.replace(('<'+child+' Priority="'+str(prio)+'"').encode(),('<'+child+' Priority="'+str(old)+'"').encode());undo=undo[:match.start()]+restore+undo[match.end():]
assert undo==base
critical={i for i,v in vias.items() if v['net_name'] in {f'HDMI0_{lane}_{leg}' for lane in ['TX0','TX1','TX2','CLK'] for leg in ['P','N']}};assert len(critical)==16 and critical&opened=={'m_via_776','m_via_777'}
authority=pathlib.Path('/workspace/hdmi-baseline/handoff/hdmi-55x40/ms-final-assembly-review/README.md');assert H(authority.read_bytes())==c['processAuthoritySha256'] and c['processAuthorityExcerpt'] in authority.read_text();assert not c['factoryAcceptance'] and not c['nativeCamEco']
report={'reviewerSha256':H(pathlib.Path(__file__).read_bytes()),'nativeSha256':H(nr),'contextSha256':H(cr),'contractSha256':H(craw),'deckSha256':H(raw),'parentDeckSha256':H(base),'manufacturingHelperSha256':H(a.manufacturing_helper.read_bytes()),'allNative1027ViaIdsAccountedFor':True,'classification':{'centerCovered':len(centerIds),'explicitSubstantialPartial':len(partial),'noOwnPadOverlap':len(none),'explicitNumericalNearTangentOpen':len(near)},'VIP699FullIds':sorted(vip),'open328FullIds':sorted(opened),'partialFullIds':sorted(partial),'nearTangentFullIds':sorted(near),'minimumMaxPadOverlapForPartial512gon':partialMin,'maximumMaxPadOverlapForNearTangent512gon':nearMax,'partialNearFractionSeparationRatio':partialMin/nearMax,'dispositionIsExplicitIdsNotGenericThreshold':True,'viaSelectionEvidence':allrows,'all699CapFootprintsMatchActualNativeLands':True,'all1398SerializedCapFacesAndZVerified':True,'actualForeignCapOverlapFindings':foreign,'allParentBytesRestoredAfterOnlyDeclaredPrioritiesAndCapsUndo':True,'priority':'cap40 > barrel30 > drill-air20 > rawCu10','centreBoreSemantics':'At both outer slab middles VIP cap40 dominates; open328 have no cap and drill-air20 dominates rawCu10. Interior bore remains air; barrel shell30 preserves its declared annulus. Geometry semantics only, native Yee realization still requires actual operator audits.','criticalVipCount':len(critical&vip),'criticalOpenIds':sorted(critical&opened),'factoryAcceptance':False,'nativeCamSoftwareOr42KitChanges':False,'nativeOperatorOrFieldQualifiedByThisReview':False,'processScenarioOnly':True};a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ['viaSelectionEvidence','VIP699FullIds','open328FullIds']},indent=2))
