#!/usr/bin/env python3
"""Read-only all-layer native channel context. Emits geometry inputs, not an EM deck/approval."""
import argparse,json,pathlib,hashlib,gzip,sys,collections,math
from shapely.geometry import Point,Polygon,LineString,box,mapping
p=argparse.ArgumentParser();p.add_argument('native',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);p.add_argument('--expected-sha256',required=True);p.add_argument('--pad-helper',type=pathlib.Path,required=True);p.add_argument('--expected-helper-sha256',required=True);p.add_argument('--whole-board',action='store_true');p.add_argument('--collar-mm',type=float,default=2.);a=p.parse_args()
raw=a.native.read_bytes();raw=gzip.decompress(raw) if a.native.suffix=='.gz' else raw
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(raw)==a.expected_sha256 and not a.out.exists();assert a.collar_mm>=2
helper=a.pad_helper.read_bytes();assert sha(helper)==a.expected_helper_sha256
scope={'__file__':str(a.pad_helper)};exec(compile(helper,str(a.pad_helper),'exec'),scope);padpoly=scope['smtpad_polygon']
r=json.loads(raw);a.out.mkdir();sc={q['source_component_id']:q for q in r if q['type']=='source_component'};sp={q['source_port_id']:q for q in r if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in r if q['type']=='pcb_port'};keys=collections.defaultdict(set)
for q in r:
 if q.get('net_name') and q.get('subcircuit_connectivity_map_key'):keys[q['subcircuit_connectivity_map_key']].add(q['net_name'])
assert all(len(v)==1 for v in keys.values()),'ambiguous source net aliases'
netkey={k:next(iter(v)) for k,v in keys.items()};pads=[];primitives=[]
def add(q,ly,net,g,kind=None):
 assert g.is_valid and not g.is_empty and all(math.isfinite(v) for v in g.bounds)
 primitives.append({'record':q,'layer':ly,'net':net,'geometry':g,'kind':kind or q['type']})
for q in r:
 t=q['type']
 if t=='pcb_smtpad':
  port=pp.get(q.get('pcb_port_id'));s=sp[port['source_port_id']] if port else None;net=netkey.get(s.get('subcircuit_connectivity_map_key'),'UNRESOLVED:'+s['source_port_id']) if s else 'UNBOUND:'+q['pcb_smtpad_id']
  add(q,q['layer'],net,padpoly(q,quad_segs=32))
  if s:pads.append({'net':net,'ref':sc[s['source_component_id']]['name'],'sourcePort':s,'pcbPort':port,'smtpad':q})
 elif t=='pcb_trace':
  for u,v in zip(q['route'],q['route'][1:]):
   if u['route_type']==v['route_type']=='wire' and u['layer']==v['layer'] and (u['x'],u['y'])!=(v['x'],v['y']):add(q,u['layer'],q['net_name'],LineString([(u['x'],u['y']),(v['x'],v['y'])]).buffer(u['width']/2,quad_segs=32))
 elif t=='pcb_copper_pour':
  b=q['brep_shape'];g=Polygon([(v['x'],v['y']) for v in b['outer_ring']['vertices']], [[(v['x'],v['y']) for v in ring['vertices']] for ring in b['inner_rings']])
  if not g.is_empty and g.area>0:add(q,q['layer'],q['net_name'],g)
 elif t=='pcb_via':
  g=Point(q['x'],q['y']).buffer(q['outer_diameter']/2,quad_segs=32).difference(Point(q['x'],q['y']).buffer(q['hole_diameter']/2,quad_segs=32))
  for ly in q['layers']:add(q,ly,q['net_name'],g,'via_annular_land')
# Named nominal stack from source/pipeline/module/si/README.md; material loss/tolerances remain external inputs.
stack={'name':'JLC06101H-3313 nominal documented preset','outerCopperMm':.035,'innerCopperMm':.0152,'dielectricIntervalsMm':[.0994,.25,.2028,.25,.0994],'relativePermittivity':[4.1,4.23,4.4,4.23,4.1],'tanDelta':None,'copperConductivitySPerM':None,'manufacturingTolerancesNotQualified':True}
report={}
for lane in (['ALL'] if a.whole_board else ['TX0','TX1','TX2','CLK']):
 signalLanes=['TX0','TX1','TX2','CLK'] if lane=='ALL' else [lane];nets={f'HDMI0_{ln}_{leg}' for ln in signalLanes for leg in ['P','N']};signals=[v for v in primitives if v['net'] in nets];assert signals
 bounds=[v['geometry'].bounds for v in signals];roi=box(min(b[0] for b in bounds)-a.collar_mm,min(b[1] for b in bounds)-a.collar_mm,max(b[2] for b in bounds)+a.collar_mm,max(b[3] for b in bounds)+a.collar_mm)
 if a.whole_board:
  board=next(q for q in r if q['type']=='pcb_board');xy=board['outline'];roi=box(min(v['x'] for v in xy)-a.collar_mm,min(v['y'] for v in xy)-a.collar_mm,max(v['x'] for v in xy)+a.collar_mm,max(v['y'] for v in xy)+a.collar_mm)
  assert all(v['geometry'].difference(roi).area<1e-12 for v in primitives),'whole-board context would clip copper'
 selected=[]
 for v in primitives:
  g=v['geometry'].intersection(roi)
  if g.is_empty or g.area<=0:continue
  record=v['record'];idkey=record['type']+'_id';selected.append({'nativeRecordId':record[idkey],'nativeRecordSha256':sha(json.dumps(record,sort_keys=True,separators=(',',':')).encode()),'kind':v['kind'],'layer':v['layer'],'net':v['net'],'polygon':mapping(g),'clippedAreaMm2':g.area})
 terminal=[q for q in pads if q['net'] in nets];assert len(terminal)==4*len(signalLanes) and {q['ref'] for q in terminal}=={'U_HDMI','J2'}
 vias=[q for q in r if q['type']=='pcb_via' and Point(q['x'],q['y']).intersects(roi)]
 payload={'nativeSha256':sha(raw),'generatorSha256':sha(pathlib.Path(__file__).read_bytes()),'padGeometryHelperSha256':sha(helper),'lane':lane,'signalLanes':signalLanes,'wholeBoardAllCopper':a.whole_board,'roiMm':list(roi.bounds),'collarMm':a.collar_mm,'nominalStack':stack,'allLayerConductorContext':selected,'viasWithNativeLandAndHoleDimensions':vias,'viaBarrelPlatingThicknessMm':None,'note':'Native outer diameter is the annular LAND, not barrel outer diameter; no barrel plating thickness inferred.','terminals':terminal,'scope':'Read-only channel-context extraction, holes and source identities preserved. NOT old fixture or launched EM deck. Nominal stack only; no receiver/package/cable claims.'}
 data=json.dumps(payload,sort_keys=True,separators=(',',':')).encode();dest=a.out/(lane+'.json.gz');dest.write_bytes(gzip.compress(data,mtime=0))
 dx=roi.bounds[2]-roi.bounds[0];dy=roi.bounds[3]-roi.bounds[1]
 report[lane]={'geometryPayloadSha256':sha(data),'compressedSha256':sha(dest.read_bytes()),'compressedBytes':dest.stat().st_size,'roiMm':list(roi.bounds),'layerPrimitiveCount':len(selected),'viaCount':len(vias),'terminals':[{k:v for k,v in q.items() if k in ['net','ref']}|{'name':q['sourcePort']['name'],'xyMm':[q['smtpad']['x'],q['smtpad']['y']],'layer':q['smtpad']['layer']} for q in terminal],'uniformFineGridEstimateCells':math.ceil(dx/.025)*math.ceil(dy/.025)*180,'notes':'Uniform estimate only; needs mesh calibration, nonuniform refinement, material corners, solver-memory admission and crop controls before launch.'}
(a.out/'receipt.json').write_text(json.dumps({'nativeSha256':sha(raw),'generatorSha256':sha(pathlib.Path(__file__).read_bytes()),'padGeometryHelperSha256':sha(helper),'scope':'Geometry-only preparation; no original metal writes or EM simulation','lanes':report,'deckGenerated':False,'boardQualified':False},indent=2)+'\n')
print((a.out/'receipt.json').read_text())
