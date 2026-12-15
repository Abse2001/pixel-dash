#!/usr/bin/env python3
"""Read-only placement projection on pinned native, excluding only retired parts/pours."""
import argparse,gzip,json,hashlib,pathlib,sys,collections
from shapely.geometry import box,Point
from shapely.ops import unary_union
from shapely import STRtree
p=argparse.ArgumentParser();p.add_argument('directory',type=pathlib.Path);p.add_argument('--expected-sha256',required=True);p.add_argument('--out',type=pathlib.Path,required=True);p.add_argument('--fragment',type=pathlib.Path);p.add_argument('--retire-names',type=pathlib.Path);a=p.parse_args();here=pathlib.Path(__file__).parent
native=gzip.decompress((a.directory/'native-floorplan.circuit.json.gz').read_bytes());sha=hashlib.sha256(native).hexdigest();assert sha==a.expected_sha256
saved=sys.argv;sys.argv=['extract',str(a.directory)];ns={'__name__':'extract'};exec(compile((here/'native-geometry-extractor.py').read_text(),'native-geometry-extractor','exec'),ns);sys.argv=saved
bodyfacts=json.loads((here.parent/'package-body-facts/reviewed-package-facts.json').read_text())
r=ns['r'];geoms=ns['geom'];meta=ns['meta'];tree=STRtree(geoms)
raw=(a.fragment or here/'pg-application.fragment.json').read_bytes();f=json.loads(raw);ports={q['source_port_id']:q for q in f if q['type']=='source_port'};pps={q['pcb_port_id']:q for q in f if q['type']=='pcb_port'};netnames={q['subcircuit_connectivity_map_key']:q['name'] for q in f if q['type']=='source_net'}
oldnames=set(json.loads(a.retire_names.read_text()) if a.retire_names else json.loads((here/'adv-ldo.fragment-contract.json').read_text())['retireOldOwnedNames']);oldids={q['pcb_component_id'] for q in r if q['type']=='pcb_component' and ns['pc'][q['pcb_component_id']] in oldnames};oldpads={q['pcb_smtpad_id'] for q in r if q['type']=='pcb_smtpad' and q.get('pcb_component_id') in oldids};ddr=unary_union([g for g,m in zip(geoms,meta) if (m['net'].startswith('DDR_') or 'VREF' in m['net'] or m['net']=='VDDS_DDR') and m['type']!='pcb_copper_pour']).buffer(.5)
mounts=[Point(q['x'],q['y']).buffer(q['hole_diameter']/2) for q in r if q['type']=='pcb_hole' and 'x' in q and 'hole_diameter' in q];vias={q['pcb_via_id']:q for q in r if q['type']=='pcb_via'}
findings=[];ddrhits=[];bodyhits=[];drillhits=[];edgehits=[];seen_drill=set()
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
 x,y=q['center']['x'],q['center']['y'];g=box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2)
 for h in mounts:
  if g.distance(h)<.5:bodyhits.append(dict(component=q['pcb_component_id'],type='mountBore',gapMm=g.distance(h)))
 for b in r:
  if b['type']!='pcb_component' or b['layer']!=q['layer'] or b['pcb_component_id'] in oldids:continue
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
report=dict(nativeSha256=sha,fragmentSha256=hashlib.sha256(raw).hexdigest(),extractorSha256=hashlib.sha256((here/'native-geometry-extractor.py').read_bytes()).hexdigest(),scope='Projection only: excludes explicitly listed owned component pads/bodies and all pours(refillrequired); retainsALLtraces,via lands,drills and projectedDDR/VREF/VDDS_DDR. No allnativepass.',excludedComponentNames=sorted(oldnames),findings=findings,projectedDdrGuardPads=ddrhits,foreignDrillFindings=drillhits,bodyEnvelopeFindings=bodyhits,edgeFindings=edgehits,scopedProjectionPass=not any([findings,ddrhits,drillhits,bodyhits,edgehits]),manufacturingReady=False)
a.out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:(len(v) if k in ['findings','projectedDdrGuardPads','foreignDrillFindings','bodyEnvelopeFindings','edgeFindings'] else v) for k,v in report.items() if k!='excludedComponentNames'},indent=2))
