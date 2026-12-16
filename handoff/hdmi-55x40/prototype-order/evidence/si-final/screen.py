import gzip,json,pathlib,hashlib,math,collections
from shapely.geometry import LineString,Point,Polygon
from shapely.ops import unary_union
raw=gzip.decompress(pathlib.Path('/workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz').read_bytes());assert hashlib.sha256(raw).hexdigest()=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';d=json.loads(raw)
lanes={};segs={};planes={}
for layer in ['top','inner1','inner2','inner3','inner4','bottom']:
 pp=[]
 for r in d:
  if r['type']=='pcb_copper_pour' and r.get('layer')==layer and (r.get('net_name')=='GND' or r.get('source_net_id')=='source_net_0'):
   b=r['brep_shape'];pts=b['outer_ring']['vertices']
   if pts:
    try:pp.append(Polygon([(p['x'],p['y']) for p in pts], [[(p['x'],p['y']) for p in ring['vertices']] for ring in b['inner_rings']]).buffer(0))
    except Exception:pass
 planes[layer]=unary_union(pp)
for ln in ['TX0','TX1','TX2','CLK']:
 row={}
 for leg in ['P','N']:
  net=f'HDMI0_{ln}_{leg}';length=collections.defaultdict(float);ss=[];widths=collections.defaultdict(float)
  for r in d:
   if r['type']=='pcb_trace' and r.get('net_name')==net:
    for a,b in zip(r['route'],r['route'][1:]):
     if a.get('route_type')==b.get('route_type')=='wire' and a.get('layer')==b.get('layer'):
      v=LineString([(a['x'],a['y']),(b['x'],b['y'])]);L=v.length
      if L>1e-10:ss.append((v,a['layer'],a['width'],r['pcb_trace_id']));length[a['layer']]+=L;widths[(a['layer'],a['width'])]+=L
  vias=[r for r in d if r['type']=='pcb_via' and r.get('net_name')==net];segs[net]=ss
  signalLayer=max(length,key=length.get);route=unary_union([s[0] for s in ss if s[1]==signalLayer]);coverage={l:{'projectedCenterlineCoveredMm':route.intersection(p).length,'totalInner3Mm':route.length,'coverageFraction':route.intersection(p).length/route.length if route.length else None} for l,p in planes.items()}
  row[leg]={'net':net,'traceCenterlineLengthMm':sum(length.values()),'byLayerMm':dict(length),'widthLengthMm':[{'layer':k[0],'widthMm':k[1],'lengthMm':v} for k,v in widths.items()],'vias':[{'id':v['pcb_via_id'],'x':v['x'],'y':v['y'],'holeMm':v['hole_diameter'],'landMm':v['outer_diameter']} for v in vias],'mainSignalLayer':signalLayer,'referenceGroundProjection':coverage}
 row['absoluteTraceLengthMismatchMm']=abs(row['P']['traceCenterlineLengthMm']-row['N']['traceCenterlineLengthMm']);lanes[ln]=row
out={'nativeSha256':hashlib.sha256(raw).hexdigest(),'lanes':lanes,'note':'Exact native centerline geometry only; plane parsing provisional, no electrical/compliance pass.'};pathlib.Path('/workspace/hdmi-order-readiness/si-final/geometry-initial.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({ln:{'mismatchMm':v['absoluteTraceLengthMismatchMm'],'Pmm':v['P']['traceCenterlineLengthMm'],'Nmm':v['N']['traceCenterlineLengthMm'],'layer':v['P']['mainSignalLayer'],'referenceP':v['P']['referenceGroundProjection']} for ln,v in lanes.items()},indent=2))
