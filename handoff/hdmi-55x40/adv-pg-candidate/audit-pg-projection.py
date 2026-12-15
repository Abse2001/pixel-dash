#!/usr/bin/env python3
"""Read-only placement projection on pinned native, excluding only retired parts/pours."""
import argparse,gzip,json,hashlib,pathlib,sys,collections,math
from shapely.geometry import box,Point
from shapely.ops import unary_union
from shapely.affinity import rotate
from shapely import STRtree
p=argparse.ArgumentParser();p.add_argument('directory',type=pathlib.Path);p.add_argument('--expected-sha256',required=True);p.add_argument('--out',type=pathlib.Path,required=True);p.add_argument('--catalogue',type=pathlib.Path);p.add_argument('--expected-catalogue-sha256');p.add_argument('--new-body-facts',type=pathlib.Path);p.add_argument('--expected-new-body-facts-sha256');p.add_argument('--fragment',type=pathlib.Path);p.add_argument('--retire-names',type=pathlib.Path);a=p.parse_args();here=pathlib.Path(__file__).parent
native=gzip.decompress((a.directory/'native-floorplan.circuit.json.gz').read_bytes());sha=hashlib.sha256(native).hexdigest();assert sha==a.expected_sha256
saved=sys.argv;sys.argv=['extract',str(a.directory)];ns={'__name__':'extract'};exec(compile((here/'native-geometry-extractor.py').read_text(),'native-geometry-extractor','exec'),ns);sys.argv=saved
bodyfacts=json.loads((here.parent/'package-body-facts/reviewed-package-facts.json').read_text())
r=ns['r'];geoms=ns['geom'];meta=ns['meta'];tree=STRtree(geoms)
raw=(a.fragment or here/'pg-application.fragment.json').read_bytes();f=json.loads(raw);ports={q['source_port_id']:q for q in f if q['type']=='source_port'};pps={q['pcb_port_id']:q for q in f if q['type']=='pcb_port'};netnames={q['subcircuit_connectivity_map_key']:q['name'] for q in f if q['type']=='source_net'}
oldnames=set(json.loads(a.retire_names.read_text()) if a.retire_names else json.loads((here/'adv-ldo.fragment-contract.json').read_text())['retireOldOwnedNames']);oldids={q['pcb_component_id'] for q in r if q['type']=='pcb_component' and ns['pc'][q['pcb_component_id']] in oldnames};oldpads={q['pcb_smtpad_id'] for q in r if q['type']=='pcb_smtpad' and q.get('pcb_component_id') in oldids};ddr=unary_union([g for g,m in zip(geoms,meta) if (m['net'].startswith('DDR_') or 'VREF' in m['net'] or m['net']=='VDDS_DDR') and m['type']!='pcb_copper_pour']).buffer(.5)
mounts=[Point(q['x'],q['y']).buffer(q['hole_diameter']/2) for q in r if q['type']=='pcb_hole' and 'x' in q and 'hole_diameter' in q];vias={q['pcb_via_id']:q for q in r if q['type']=='pcb_via'}
findings=[];ddrhits=[];bodyhits=[];drillhits=[];edgehits=[];seen_drill=set();unknown_retained={};unknown_new={};axis_failures={}
cat=None;newfacts=None;catsha=None;newfactsha=None
if a.catalogue:
 cb=a.catalogue.read_bytes();catsha=hashlib.sha256(cb).hexdigest();assert catsha==a.expected_catalogue_sha256;cat=json.loads(cb)
if a.new_body_facts:
 fb=a.new_body_facts.read_bytes();newfactsha=hashlib.sha256(fb).hexdigest();assert newfactsha==a.expected_new_body_facts_sha256;newfacts=json.loads(fb)['exactSelectedPartFacts']
native_sc={q['source_component_id']:q for q in r if q['type']=='source_component'};native_sp={(q['source_component_id'],str(q.get('pin_number'))):q for q in r if q['type']=='source_port'};native_pp={q['source_port_id']:q for q in r if q['type']=='pcb_port' and q.get('source_port_id')}
new_sc={q['source_component_id']:q for q in f if q['type']=='source_component'}
canonical_sha=lambda q:hashlib.sha256(json.dumps(q,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def strict_retained(b):
 src=native_sc[b['source_component_id']];sid=src['source_component_id'];name=src['name'];sh,ch=canonical_sha(src),canonical_sha(b)
 anchor=cat.get('archivedMetadataAnchors',{}).get(sid)
 if anchor and anchor['sourceComponentSha256']==sh and anchor['pcbComponentSha256']==ch:return None
 if any(q['sourceComponentId']==sid and q['sourceComponentSha256']==sh and q['pcbComponentSha256']==ch for q in cat.get('reviewedUnpopulatedComponents',[])):return None
 entry=cat['byMpn'].get(src.get('manufacturer_part_number'));binding=cat.get('byBaselineSource',{}).get(sid)
 if entry is None and binding and binding['sourceComponentSha256']==sh:entry=binding
 if entry is None:unknown_retained[name]=dict(exactMpn=src.get('manufacturer_part_number'),sourceComponentId=sid);return None
 if entry.get('axisRule'):
  rule=entry['axisRule']
  try:
   for pin,expected in rule.get('sourcePinNames',{}).items():assert native_sp[(sid,str(pin))]['name']==expected
   aa,bb=[native_pp[native_sp[(sid,str(pin))]['source_port_id']] for pin in rule['pinNumbers']];dx,dy=aa['x']-bb['x'],aa['y']-bb['y'];t=math.radians(-b.get('rotation',0));xx,yy=dx*math.cos(t)-dy*math.sin(t),dx*math.sin(t)+dy*math.cos(t);norm=math.hypot(xx,yy);assert norm>0
   assert all(abs(abs(v)/norm-abs(w))<=rule['axisSineTolerance'] for v,w in zip([xx,yy],rule['canonicalAxisDirection']))
  except (KeyError,AssertionError,TypeError):axis_failures[name]='Actualsource/PCBportsdonotbindreviewedcanonicalbodyaxes';return None
 bw,bh=entry['bodyMaxMm'];bx,by=b['center']['x'],b['center']['y'];return rotate(box(bx-bw/2,by-bh/2,bx+bw/2,by+bh/2),b.get('rotation',0),origin=(bx,by))

for q in [q for q in f if q['type']=='pcb_smtpad']:
 g=box(q['x']-q['width']/2,q['y']-q['height']/2,q['x']+q['width']/2,q['y']+q['height']/2);po=ports[pps[q['pcb_port_id']]['source_port_id']];net=netnames.get(po.get('subcircuit_connectivity_map_key'),'NC:'+po['source_port_id'])
 if g.bounds[0]<-27.3-1e-9 or g.bounds[2]>27.3+1e-9 or g.bounds[1]<-19.8 or g.bounds[3]>19.8:edgehits.append(q['pcb_smtpad_id'])
 if g.intersects(ddr):ddrhits.append(q['pcb_smtpad_id'])
 for j in tree.query(g.buffer(.35)):
  m=meta[j]
  if m['ref'] in oldpads or m['type']=='pcb_copper_pour':continue
  if m['type']=='pcb_via':
   v=vias[m['ref']];gap=g.distance(Point(v['x'],v['y']).buffer(v['hole_diameter']/2))
   if gap<.2-1e-9 and (q['pcb_smtpad_id'],m['ref']) not in seen_drill:
    seen_drill.add((q['pcb_smtpad_id'],m['ref']));drillhits.append(dict(pad=q['pcb_smtpad_id'],via=m['ref'],gapMm=gap,x=v['x'],y=v['y'],net=v['net_name']))
  if m['layer']!=q['layer'] or m['net']==net:continue
  gap=g.distance(geoms[j]);limit=.15 if m['type']=='pcb_smtpad' else .1
  if gap<limit-1e-9:findings.append(dict(pad=q['pcb_smtpad_id'],net=net,foreign=m,gapMm=gap))
for q in [q for q in f if q['type']=='pcb_component']:
 x,y=q['center']['x'],q['center']['y'];g=None
 if newfacts is not None:
  src=new_sc[q['source_component_id']];entry=newfacts.get(src.get('manufacturer_part_number'))
  if entry is None:unknown_new[src['name']]=src.get('manufacturer_part_number');continue
  nw,nh=entry['canonicalMaxBodyXYmm'];g=rotate(box(x-nw/2,y-nh/2,x+nw/2,y+nh/2),q.get('rotation',0),origin=(x,y))
 else:g=box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2)
 for h in mounts:
  if g.distance(h)<.5:bodyhits.append(dict(component=q['pcb_component_id'],type='mountBore',gapMm=g.distance(h)))
 for b in r:
  if b['type']!='pcb_component' or b['layer']!=q['layer'] or b['pcb_component_id'] in oldids:continue
  if cat is not None:
   bg=strict_retained(b)
   if bg is None:continue
   gap=g.distance(bg)
   if gap<.15-1e-9:bodyhits.append(dict(component=q['pcb_component_id'],retained=ns['pc'][b['pcb_component_id']],gapMm=gap,retainedBodyContract='Exacthashboundcatalogue;nosizefallback'))
   continue
  bx,by=b['center']['x'],b['center']['y'];bw,bh=b['width'],b['height'];body_source='nativeFootprintEnvelopeConservative'
  bc=next(t for t in r if t['type']=='source_component' and t['source_component_id']==b['source_component_id']);mpn=bc.get('manufacturer_part_number')
  if mpn in bodyfacts['exactManufacturerPartMappings']:
   fam=bodyfacts['families'][bodyfacts['exactManufacturerPartMappings'][mpn]['family']];bw,bh=fam['conservativeBodyXYIncludingFlashMaxMm'];bw,bh=(bh,bw) if b.get('rotation',0)%180==90 else (bw,bh);body_source='ReviewedTIprimaryflashinclusivebodyfacts'
  if mpn=='AM3354BZCZD80':bw=bh=15.1;body_source='ParentprimaryZCZ32415.1mmmaxbody'
  if ns['pc'][b['pcb_component_id']]=='C_OSC0_OUT':bw,bh=.70,1.20;body_source='Conservative0402cap1.20x.70rot90; exactmanufacturerbodypending'
  if ns['pc'][b['pcb_component_id']]=='C_BULK_3V3':bw,bh=1.8,1.0;body_source='SamsungCL10A106K0603max1.8x1.0'
  if ns['pc'][b['pcb_component_id']]=='C_PMIC_LDOIN':
   source=next(t for t in r if t['type']=='source_component' and t['source_component_id']==b['source_component_id']);assert source['manufacturer_part_number']=='CL10A106KP8NNNC'
   bw,bh=(1.0,1.8) if b.get('rotation',0)%180==90 else (1.8,1.0);body_source='ExplicitCL10A106Kconservative1.8x1.0(upwardfrompreserved1.75x.95catalog),actualrotation'
  if ns['pc'][b['pcb_component_id']]=='R_PU_SD_PWR_ON':bw,bh=.60,1.10;body_source='Conservative0402res1.10x.60rot90; exactmanufacturerbodypending'
  bg=box(bx-bw/2,by-bh/2,bx+bw/2,by+bh/2);gap=g.distance(bg)
  if gap<.15-1e-9:bodyhits.append(dict(component=q['pcb_component_id'],retained=ns['pc'][b['pcb_component_id']],gapMm=gap,retainedBodyContract=body_source))
report=dict(nativeSha256=sha,fragmentSha256=hashlib.sha256(raw).hexdigest(),extractorSha256=hashlib.sha256((here/'native-geometry-extractor.py').read_bytes()).hexdigest(),scope='Projection only: excludes explicitly listed owned component pads/bodies and all pours(refillrequired); retainsALLtraces,via lands,drills and projectedDDR/VREF/VDDS_DDR. No allnativepass.',excludedComponentNames=sorted(oldnames),findings=findings,projectedDdrGuardPads=ddrhits,foreignDrillFindings=drillhits,bodyEnvelopeFindings=bodyhits,edgeFindings=edgehits,scopedProjectionPass=not any([findings,ddrhits,drillhits,bodyhits,edgehits,unknown_retained,unknown_new,axis_failures]),checkerSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),retainedCatalogueSha256=catsha,newBodyFactsSha256=newfactsha,unknownRetainedBodyContracts=unknown_retained,unknownNewBodyContracts=unknown_new,bodyAxisFailures=axis_failures,retainedBodyFactsComplete=cat is not None and not unknown_retained and not axis_failures,retainedFallbackNativeEnvelopesNotManufacturerQualified=cat is None,manufacturingReady=False)
a.out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:(len(v) if k in ['findings','projectedDdrGuardPads','foreignDrillFindings','bodyEnvelopeFindings','edgeFindings'] else v) for k,v in report.items() if k!='excludedComponentNames'},indent=2))
