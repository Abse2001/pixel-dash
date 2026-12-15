#!/usr/bin/env python3
"""Carve foreign surface pours at new pads, guarded against all projected DDR copper."""
import argparse,copy,gzip,hashlib,importlib.util,json,pathlib
from shapely.geometry import Point,LineString,Polygon,box
from shapely.affinity import rotate
from shapely.ops import unary_union
p=argparse.ArgumentParser();p.add_argument('native',type=pathlib.Path);p.add_argument('pads',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--only-refs',nargs='+');p.add_argument('--base-native',type=pathlib.Path,default=pathlib.Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json'));a=p.parse_args();here=pathlib.Path(__file__).resolve().parent;raw=gzip.decompress(a.native.read_bytes());r=json.loads(raw);pads=json.loads(a.pads.read_bytes());sha=lambda b:hashlib.sha256(b).hexdigest();ddr=[]
for q in r:
 if not q.get('net_name','').startswith('DDR_'):continue
 if q['type']=='pcb_trace':
  for u,v in zip(q['route'],q['route'][1:]):
   if u['route_type']==v['route_type']=='wire' and u['layer']==v['layer'] and (u['x'],u['y'])!=(v['x'],v['y']):ddr.append(LineString([(u['x'],u['y']),(v['x'],v['y'])]).buffer(u['width']/2))
 elif q['type']=='pcb_via':ddr.append(Point(q['x'],q['y']).buffer(q['outer_diameter']/2))
protected=unary_union(ddr);masks=[];skipped=[]
for q in pads:
 if a.only_refs and q['ref'] not in a.only_refs:continue
 g=Point(q['x'],q['y']).buffer(q['width']/2,quad_segs=32) if q['shape']=='circle' else box(q['x']-q['width']/2,q['y']-q['height']/2,q['x']+q['width']/2,q['y']+q['height']/2)
 g=g.buffer(.101,quad_segs=32)
 if g.distance(protected)<.5:skipped.append(q['ref']+'.'+q['pin']);continue
 masks.append((q['layer'],q['net'],g,q['ref']+'.'+q['pin']))
out=[];changed=[]
for q in r:
 if q['type']!='pcb_copper_pour' or q['layer'] not in ['top','bottom']:out.append(q);continue
 b=q['brep_shape'];g=Polygon([(p['x'],p['y']) for p in b['outer_ring']['vertices']], [[(p['x'],p['y']) for p in h['vertices']] for h in b['inner_rings']]);assert g.is_valid
 cutters=[h for layer,net,h,_ in masks if layer==q['layer'] and net!=q['net_name'] and g.intersects(h)]
 if not cutters:out.append(q);continue
 after=g.difference(unary_union(cutters));removed=g.difference(after);assert removed.distance(protected)>=.5-1e-9
 parts=[after] if after.geom_type=='Polygon' else list(after.geoms) if after.geom_type=='MultiPolygon' else []
 parts=sorted((x for x in parts if not x.is_empty and x.area>0),key=lambda x:(-x.area,x.bounds));changed.append(dict(id=q['pcb_copper_pour_id'],net=q['net_name'],layer=q['layer'],removedMm2=removed.area,resultPieces=len(parts),distanceToProjectedDdrMm=removed.distance(protected)))
 for i,part in enumerate(parts):
  z=copy.deepcopy(q);z['pcb_copper_pour_id']=q['pcb_copper_pour_id'] if i==0 else q['pcb_copper_pour_id']+'_adv_piece'+str(i);z['brep_shape']=dict(outer_ring=dict(vertices=[dict(x=x,y=y) for x,y in list(part.exterior.coords)[:-1]]),inner_rings=[dict(vertices=[dict(x=x,y=y) for x,y in list(h.coords)[:-1]]) for h in part.interiors]);out.append(z)
# Existing reviewed DDR delta checker remains immutable and must still accept the actual candidate.
spec=importlib.util.spec_from_file_location('ddrcheck',here.parents[2]/'source/pipeline/module/ddr/check-reference-revision.py');check=importlib.util.module_from_spec(spec);spec.loader.exec_module(check);check.check(out)
base=a.base_native.read_bytes();orig=json.loads(base);lookup={(q['type'],q.get(q['type']+'_id')):q for q in out};frozen=[q for q in orig if q['type'] in ['pcb_board','pcb_hole'] or (q['type'] in ['pcb_trace','pcb_via'] and q.get('net_name','').startswith('DDR_'))];assert all(lookup.get((q['type'],q.get(q['type']+'_id')))==q for q in frozen)
a.output.mkdir(parents=True,exist_ok=False);b=json.dumps(out,separators=(',',':')).encode();(a.output/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));(a.output/'placed-pads.json').write_text(json.dumps(pads,indent=2)+'\n');spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d);patch=d.create(base,b);assert d.restore(base,patch)==b;(a.output/'candidate.delta.json.gz').write_bytes(gzip.compress(d.encode(patch),mtime=0));report=dict(inputSha256=sha(raw),candidateSha256=sha(b),changedPours=changed,eligibleMasks=len(masks),selectedRefs=a.only_refs,skippedNearDdrPads=skipped,requiredPadPourGapMm=.1,carveGapIncludingGuardMm=.101,minimumDdrProjectedGuardMm=.5,approvedDdrLedgerPassed=True,protectedDdrMechanicalRecordsUnchanged=len(frozen),fullDrcPassed=False,globalConnectivityPassed=False,dcRailRecheckPassed=False,manufacturingHold=True);(a.output/'surface-clearance-receipt.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='changedPours'},indent=2))
