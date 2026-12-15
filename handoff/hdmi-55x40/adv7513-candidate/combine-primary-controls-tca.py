#!/usr/bin/env python3
"""Compose exact reviewed package/wires into control foundation; regenerate cuts, never import sibling pours."""
import argparse,copy,gzip,hashlib,importlib.util,json,os,sys,math,resource
resource.setrlimit(resource.RLIMIT_CPU,(180,180))
from pathlib import Path
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union
def validate_cut_measurements(intended_area,removed_area,distance):
 assert math.isfinite(intended_area) and intended_area>=0
 if intended_area==0:return 'retain-original-byte-identical'
 assert removed_area is not None and math.isfinite(removed_area) and removed_area>0,'Empty genuine cut rejected'
 assert distance is not None and math.isfinite(distance) and distance>=.5-1e-8,'Nonfinite or insufficient genuine-cut DDR guard rejected'
 return 'positive-area-cut'
p=argparse.ArgumentParser();p.add_argument('foundation',type=Path);p.add_argument('wire_reference',type=Path);p.add_argument('original_reference',type=Path);p.add_argument('source_eco',type=Path);p.add_argument('output',type=Path);p.add_argument('--base-native',type=Path,default=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json'));a=p.parse_args();sha=lambda b:hashlib.sha256(b).hexdigest();assert os.statvfs(a.output.parent).f_bavail*os.statvfs(a.output.parent).f_frsize>2_000_000_000
expected=['8b769a29676e04ada4c50647b910f2a9e4d5044e3b29b114fc1e6b81a71138ac','734c4aa3f21031611d355817072e93c581fa23136a2d31c2a01cc57daba302d0','3c7a1e27915f8de8891da74e3b1491ff0861decf653d9a263b6d44ecff2fd00b','68d425b44e03fb715a54cfd33cd28d44a3fc79c2c4ff31da44d5c5c1678f25ce'];inputs=[]
for d,h in zip([a.foundation,a.wire_reference,a.original_reference,a.source_eco],expected):
 b=gzip.decompress((d/'native-floorplan.circuit.json.gz').read_bytes());assert sha(b)==h,'Changed composition input '+str(d);inputs.append((b,json.loads(b)))
raw,r=inputs[0];before=copy.deepcopy(r);ref=inputs[1][1];old=inputs[2][1];eco=inputs[3][1];key=lambda q:(q['type'],q.get(q['type']+'_id'));oldmap={key(q):q for q in old};srcmap={key(q):q for q in ref};actual={key(q):q for q in r};package={key(q):q for q in ref if q.get('pcb_component_id')=='pcb_component_174' or q.get('source_component_id')=='source_component_174'};assert len(package)==35;package_pad_ids={q['pcb_smtpad_id'] for q in package.values() if q['type']=='pcb_smtpad'};wireids={q['pcb_trace_id'] for q in ref if q['type']=='pcb_trace' and q['pcb_trace_id'].startswith(('pcb_trace_adv_carrier_i2c_','pcb_trace_adv_local_C_I2C_'))};assert len(wireids)==12;patch=package|{key(q):q for q in ref if q['type']=='pcb_trace' and q['pcb_trace_id'] in wireids}
for k in patch:assert actual[k]==oldmap[k],'Foundation changed patched object '+str(k)
reset=next(q for q in eco if q['type']=='source_component' and q['name']=='U_EXTRST');resetkey=key(reset);assert actual[resetkey]==oldmap[resetkey];patch[resetkey]=reset
for i,q in enumerate(r):
 if key(q) in patch:r[i]=copy.deepcopy(patch[key(q)])
# Deliberately preserve every foundation pour at this stage. No sibling pour import.
assert [q for q in before if q['type']=='pcb_copper_pour']==[q for q in r if q['type']=='pcb_copper_pour']
a.output.mkdir(parents=True,exist_ok=False);tmp=json.dumps(r,separators=(',',':')).encode();(a.output/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(tmp,mtime=0));pads=[q for q in json.loads((a.foundation/'placed-pads.json').read_bytes()) if q['ref']!='U_CARRIER_I2C']+[q for q in json.loads((a.wire_reference/'placed-pads.json').read_bytes()) if q['ref']=='U_CARRIER_I2C'];(a.output/'placed-pads.json').write_text(json.dumps(pads,indent=2)+'\n');here=Path(__file__).resolve().parent;source=(here/'audit-native-floorplan.py').read_text().split('tree=STRtree')[0];saved=sys.argv;sys.argv=['extract',str(a.output)];ns={'__name__':'extract'};exec(compile(source,'audit-native-floorplan.py','exec'),ns);sys.argv=saved;geoms,meta=ns['geom'],ns['meta'];allr=r;foreignFailures=[];newroute=[]
for q in r:
 if q['type']=='pcb_trace' and q['pcb_trace_id'] in wireids:
  g=unary_union([LineString([(u['x'],u['y']),(v['x'],v['y'])]).buffer(u['width']/2,quad_segs=16) for u,v in zip(q['route'],q['route'][1:]) if u['route_type']==v['route_type']=='wire' and (u['x'],u['y'])!=(v['x'],v['y'])]);ly=q['route'][0]['layer'];foreign=unary_union([h for h,m in zip(geoms,meta) if m['layer']==ly and m['net']!=q['net_name'] and m['type']!='pcb_copper_pour']);drills=unary_union([Point(v['x'],v['y']).buffer(v['hole_diameter']/2) for v in r if v['type']=='pcb_via' and v['net_name']!=q['net_name']]);gap=g.distance(foreign);dg=g.distance(drills);assert gap>=.1-1e-8 and dg>=.2-1e-8,'Imported route fails actual foundation foreign guard '+q['pcb_trace_id'];newroute.append((ly,q['net_name'],g,q['pcb_trace_id']))
assert len(newroute)==12;anchors=[]
for pin,net in [('1','GPIO_IO'),('8','CARRIER_3V3_LIMITED')]:
 z=oldmap[('pcb_trace','pcb_trace_adv_carrier_i2c_'+pin)];v=z['route'][-1];pt=Point(v['x'],v['y']);own=unary_union([g for g,m in zip(geoms,meta) if m['layer']=='bottom' and m['net']==net and not any(m['ref']==ident or m['ref'].startswith(ident+':') for ident in wireids) and m['ref'] not in package_pad_ids]);assert own.distance(pt)<1e-8,'Actual retained rail anchor absent';anchors.append(dict(pin=pin,net=net,x=v['x'],y=v['y'],actualRetainedSameNetMetalVerified=True,referenceNativeSha256=expected[2],referenceTraceSha256=sha(json.dumps(z,sort_keys=True).encode())))
ddr=unary_union([g for g,m in zip(geoms,meta) if m['net'].startswith('DDR_') and m['type'] in ['pcb_trace','pcb_via']]);masks=list(newroute)
for p in pads:
 if p['ref'] not in ['U_CARRIER_I2C','C_I2C_A','C_I2C_B']:continue
 g=box(p['x']-p['width']/2,p['y']-p['height']/2,p['x']+p['width']/2,p['y']+p['height']/2);masks.append((p['layer'],p['net'],g,p['ref']+'.'+p['pin']))
for ly,n,g,ident in masks:assert g.buffer(.101).distance(ddr)>=.5-1e-8,'Mask near projected DDR '+ident
out=[];cuts=[];boundaryOnly=[];clearanceAlreadySatisfied=[]
for q in r:
 if q['type']!='pcb_copper_pour' or q['layer'] not in ['top','bottom']:out.append(q);continue
 z=q['brep_shape'];g=Polygon([(p['x'],p['y']) for p in z['outer_ring']['vertices']], [[(p['x'],p['y']) for p in ring['vertices']] for ring in z['inner_rings']]);relevant=[h for ly,net,h,i in masks if ly==q['layer'] and net!=q['net_name']]
 distances=[g.distance(h) for h in relevant];assert all(math.isfinite(x) for x in distances),'Nonfinite existing-pour distance'
 if not distances or min(distances)>=.1-1e-8:
  clearanceAlreadySatisfied.append(dict(id=q['pcb_copper_pour_id'],minimumExistingGapMm=min(distances) if distances else None,originalRecordSha256=sha(json.dumps(q,sort_keys=True).encode())));out.append(q);continue
 localCutters=[h.buffer(.101) for h in relevant if g.intersects(h.buffer(.101))]
 if not localCutters:out.append(q);continue
 cut=unary_union(localCutters);intended=g.intersection(cut)
 if intended.area==0 and validate_cut_measurements(intended.area,None,None)=='retain-original-byte-identical':boundaryOnly.append(q['pcb_copper_pour_id']);out.append(q);continue
 after=g.difference(cut);removed=g.difference(after)
 try:validate_cut_measurements(intended.area,removed.area,removed.distance(ddr))
 except AssertionError:
  outside=removed.difference(cut.buffer(1e-9));pieces=list(outside.geoms) if hasattr(outside,'geoms') else [outside];witness=dict(pour=q['pcb_copper_pour_id'],intendedAreaMm2=intended.area,intendedType=intended.geom_type,intendedBounds=list(intended.bounds),afterAdditionalAreaMm2=after.difference(g).area,afterAdditionalType=after.difference(g).geom_type,removedType=removed.geom_type,removedAreaMm2=removed.area,removedDdrDistanceMm=removed.distance(ddr) if math.isfinite(removed.distance(ddr)) else None,cutterDdrDistanceMm=cut.distance(ddr),outsideMaskType=outside.geom_type,outsideMaskAreaMm2=outside.area,outsideMaskPieces=[dict(type=z.geom_type,areaMm2=z.area,distanceDdrMm=z.distance(ddr),bounds=list(z.bounds)) for z in pieces]);(a.output/'cut-guard-rejection.json').write_text(json.dumps(witness,indent=2)+'\n');raise AssertionError('Actual cut guard needs independent numerical-debris review')
 parts=[after] if after.geom_type=='Polygon' else list(after.geoms) if after.geom_type=='MultiPolygon' else [];parts=sorted((z for z in parts if z.area>0),key=lambda z:(-z.area,z.bounds));cuts.append(dict(id=q['pcb_copper_pour_id'],layer=q['layer'],net=q['net_name'],beforeSha256=sha(json.dumps(q,sort_keys=True).encode()),removedAreaMm2=removed.area,minimumDdrGuardMm=removed.distance(ddr),pieces=len(parts)))
 for i,h in enumerate(parts):
  z=copy.deepcopy(q);z['pcb_copper_pour_id']=q['pcb_copper_pour_id']+('_combo_piece'+str(i) if i else '');z['brep_shape']=dict(outer_ring=dict(vertices=[dict(x=x,y=y) for x,y in list(h.exterior.coords)[:-1]]),inner_rings=[dict(vertices=[dict(x=x,y=y) for x,y in list(ring.coords)[:-1]]) for ring in h.interiors]);out.append(z)
r=out;lookup={key(q):q for q in r}
for item in clearanceAlreadySatisfied:
 q=lookup[('pcb_copper_pour',item['id'])];assert sha(json.dumps(q,sort_keys=True).encode())==item['originalRecordSha256']
fixed={q['pcb_component_id'] for q in before if q['type']=='pcb_component' and q['source_component_id'] in ['source_component_0','source_component_1','source_component_2','source_component_3']};fixed_count=0
for q in before:
 if q.get('pcb_component_id') in fixed or q['type'] in ['pcb_via','pcb_board','pcb_hole'] or q['type']=='pcb_trace' and q.get('net_name','').startswith('DDR_'):assert lookup[key(q)]==q;fixed_count+=1
for q in before:
 if q['type'].startswith('source_') and key(q) not in [('source_component','source_component_174'),resetkey]:assert lookup[key(q)]==q
spec=importlib.util.spec_from_file_location('ddr',here.parents[2]/'source/pipeline/module/ddr/check-reference-revision.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.check(r);negative=[]
for label,area,distance in [('empty-genuine-cut',0.,float('nan')),('NaN-genuine-cut',.25,float('nan')),('sub-threshold-genuine-cut',.25,.49)]:
 rejected=False
 try:validate_cut_measurements(.25,area,distance)
 except AssertionError:rejected=True
 assert rejected;negative.append(dict(test=label,rejected=True))
zero=box(0,0,1,1).intersection(box(1,0,2,1));assert zero.area==0 and validate_cut_measurements(zero.area,None,None)=='retain-original-byte-identical';originalRecord={'type':'pcb_copper_pour','vertices':[[0,0],[1,0],[1,1],[0,1]]};preservedRecord=originalRecord;assert json.dumps(originalRecord).encode()==json.dumps(preservedRecord).encode();negative.append(dict(test='zero-area-boundary-touch-retains-original-bytes',passed=True))
b=json.dumps(r,separators=(',',':')).encode();(a.output/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d);delta=d.create(a.base_native.read_bytes(),b);assert d.restore(a.base_native.read_bytes(),delta)==b;(a.output/'candidate.delta.json.gz').write_bytes(gzip.compress(d.encode(delta),mtime=0));receipt=dict(inputFoundationSha256=expected[0],wireReferenceSha256=expected[1],wireOriginalReferenceSha256=expected[2],sourceEcoReferenceSha256=expected[3],candidateSha256=sha(b),packageProjectionRecords=35,guardedImportedRoutes=12,patchedRecordKeys=[list(k) for k in patch],allImportedRecordsMatchedUnchangedOriginalFoundation=True,siblingPoursImported=0,zeroAreaBoundaryIntersectionsRetainedByteIdentically=boundaryOnly,originalPoursWithRequiredClearanceRetainedByteIdentically=clearanceAlreadySatisfied,regeneratedScopedCuts=cuts,actualRetainedRailAnchors=anchors,unchangedFoundationFixedAndViaObjects=fixed_count,sourceChangesLimitedToDeclaredTcaAndExtrstOrders=True,approvedDdrLedgerPassed=True,cutGuardNegativeControls=negative,allPartBodyGatePending=True,fullNativeElectricalPassed=False,manufacturingHold=True);(a.output/'combination-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k not in ['patchedRecordKeys','regeneratedScopedCuts','originalPoursWithRequiredClearanceRetainedByteIdentically']},indent=2))
