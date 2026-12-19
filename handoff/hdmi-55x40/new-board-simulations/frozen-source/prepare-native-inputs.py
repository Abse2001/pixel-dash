"""Geometry preparation only; no engine imports/solves or canonical writes."""
import argparse,pathlib,json,gzip,hashlib,collections
from shapely.geometry import mapping
scope={"__file__":"/workspace/hdmi-baseline/source/pipeline/module/native_pad_geometry.py"};exec(compile(pathlib.Path(scope["__file__"]).read_bytes(),scope["__file__"],"exec"),scope);nativepoly=scope["smtpad_polygon"]
p=argparse.ArgumentParser();p.add_argument('--native',required=True,type=pathlib.Path);p.add_argument('--out',required=True,type=pathlib.Path);a=p.parse_args();raw=a.native.read_bytes();raw=gzip.decompress(raw) if a.native.suffix=='.gz' else raw;sha=hashlib.sha256(raw).hexdigest();assert sha=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';assert not a.out.exists();d=json.loads(raw)
sc={r['source_component_id']:r for r in d if r['type']=='source_component'};sp={r['source_port_id']:r for r in d if r['type']=='source_port'};pp={r['pcb_port_id']:r for r in d if r['type']=='pcb_port'};keys=collections.defaultdict(set)
for r in d:
 if r.get('net_name') and r.get('subcircuit_connectivity_map_key'):keys[r['subcircuit_connectivity_map_key']].add(r['net_name'])
assert all(len(v)==1 for v in keys.values());net={k:next(iter(v)) for k,v in keys.items()};traces=[];vias=[];pads=[]
for r in d:
 if r['type']=='pcb_trace':
  for u,v in zip(r['route'],r['route'][1:]):
   if u['route_type']==v['route_type']=='wire' and u['layer']==v['layer'] and (u['x'],u['y'])!=(v['x'],v['y']):traces.append({'net':r['net_name'],'layer':u['layer'],'w':u['width'],'pts':[{'x':u['x'],'y':u['y']},{'x':v['x'],'y':v['y']}],'nativeId':r['pcb_trace_id']})
 elif r['type']=='pcb_via':vias.append({'net':r['net_name'],'x':r['x'],'y':r['y'],'d':r['outer_diameter'],'hole_diameter':r['hole_diameter'],'nativeId':r['pcb_via_id'],'nativeLayers':r['layers']})
 elif r['type']=='pcb_smtpad' and r.get('pcb_port_id') in pp:
  port=sp[pp[r['pcb_port_id']]['source_port_id']];name=net.get(port.get('subcircuit_connectivity_map_key'));component=sc[port['source_component_id']]
  if name:pads.append({'net':name,'ref':component['name'],'names':[port['name']],'x':r['x'],'y':r['y'],'layer':r['layer'],'shape':r['shape'],'w':r.get('width',2*r.get('radius',0)),'h':r.get('height',2*r.get('radius',0)),'nativePolygon':mapping(nativepoly(r,quad_segs=32)),'nativeRecord':r,'requiresNativePolygonPadShapeAdapter':True})
a.out.mkdir();(a.out/'copper.json').write_text(json.dumps({'z':dict(zip(['top','inner1','inner2','inner3','inner4','bottom'],[0,.1245,.3897,.6077,.8729,.9974])),'traces':traces,'vias':vias},separators=(',',':')));(a.out/'pads.json').write_text(json.dumps({'pads':pads},separators=(',',':')))
(pins:=a.out/'manifest.json').write_text(json.dumps({'nativeSha256':sha,'geometryOnly':True,'solvesExecuted':False,'stockChannelPadShapeMustNotBeUsedBlindly':True,'unsupportedStockModel':'RK1.2mmstack/RKsources/LPDDR4X/CM4IOcarrier must not be reused','filesSha256':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in a.out.iterdir()}},indent=2)+'\n');print(pins)
